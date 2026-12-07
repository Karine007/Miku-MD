"""Tiny flat-shaded 3D engine on top of cairo (painter's algorithm), plus 2D overlay helpers,
a voice-driven timeline, subtitles and a parallel ffmpeg renderer.  1920x1080 @ 30 fps."""
import math, random, os, sys, json, subprocess
import cairo

VW, VH = (int(v_) for v_ in os.environ.get("ENGINE_SIZE", "1920x1080").split("x")); FPS = 30
TAU = 2 * math.pi

# ------------------------------------------------------------------ math
class V(tuple):
    __slots__ = ()
    def __new__(cls, x, y=0.0, z=0.0): return tuple.__new__(cls, (float(x), float(y), float(z)))
    def __add__(a, b): return V(a[0] + b[0], a[1] + b[1], a[2] + b[2])
    def __sub__(a, b): return V(a[0] - b[0], a[1] - b[1], a[2] - b[2])
    def __mul__(a, k): return V(a[0] * k, a[1] * k, a[2] * k)
    __rmul__ = __mul__
    def __truediv__(a, k): return V(a[0] / k, a[1] / k, a[2] / k)
    def __neg__(a): return V(-a[0], -a[1], -a[2])
def v(x, y=0.0, z=0.0): return V(x, y, z)
def dot(a, b): return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
def cross(a, b): return V(a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
def length(a): return math.sqrt(dot(a, a))
def norm(a):
    l = length(a); return V(a[0] / l, a[1] / l, a[2] / l) if l > 1e-9 else V(0, 1, 0)
def clamp(x, a=0.0, b=1.0): return a if x < a else b if x > b else x
def lerp(a, b, t): return a + (b - a) * t
def lc(a, b, t): return tuple(x + (y - x) * t for x, y in zip(a, b))
def ease(t): t = clamp(t); return t * t * (3 - 2 * t)
def ease_out(t): t = clamp(t); return 1 - (1 - t) ** 3
def jitter(col, k, amt=0.05):
    r = random.Random(k * 7919 + 13).uniform(-amt, amt); return tuple(clamp(c + r) for c in col)
def hx(s):
    s = s.lstrip("#"); return tuple(int(s[i:i + 2], 16) / 255 for i in (0, 2, 4))
def rotY(P, C, a):
    s, c_ = math.sin(a), math.cos(a); x, z = P[0] - C[0], P[2] - C[2]
    return V(C[0] + x * c_ + z * s, P[1], C[2] - x * s + z * c_)

# ------------------------------------------------------------------ camera
class Cam:
    def __init__(self, W=VW, H=VH, fov=42):
        self.W, self.H = W, H; self.f = (H / 2) / math.tan(math.radians(fov) / 2); self.orbit(V(0, 0, 0), 0, 0.3, 50)
    def orbit(self, t, yaw, pitch, dist):
        cp = math.cos(pitch)
        self.p = V(t[0] + dist * math.sin(yaw) * cp, t[1] + dist * math.sin(pitch), t[2] + dist * math.cos(yaw) * cp)
        self.look(t)
    def look(self, t):
        fw = norm(t - self.p); rt = norm(cross(fw, V(0, 1, 0))); up = cross(rt, fw)
        self.fw, self.rt, self.up = fw, rt, up
    def to_cam(self, P):
        d0, d1, d2 = P[0] - self.p[0], P[1] - self.p[1], P[2] - self.p[2]
        r, u, f = self.rt, self.up, self.fw
        return (d0 * r[0] + d1 * r[1] + d2 * r[2], d0 * u[0] + d1 * u[1] + d2 * u[2], d0 * f[0] + d1 * f[1] + d2 * f[2])
    def proj_c(self, pc): return (self.W / 2 + self.f * pc[0] / pc[2], self.H / 2 - self.f * pc[1] / pc[2])
    def proj(self, P):
        pc = self.to_cam(P)
        if pc[2] < 0.3: return None
        sx, sy = self.proj_c(pc); return (sx, sy, self.f / pc[2])

# ------------------------------------------------------------------ faces
class Face:
    __slots__ = ("V", "col", "emis", "double", "tex", "alpha", "outline", "bias", "spec", "n")
    def __init__(self, V_, col, emis=0.0, double=False, tex=None, alpha=1.0, outline=True, bias=0.0, spec=0.0):
        self.V = V_; self.col = col; self.emis = emis; self.double = double; self.tex = tex; self.alpha = alpha
        self.outline = outline; self.bias = bias; self.spec = spec
        nx = ny = nz = 0.0; n_ = len(V_)
        for i in range(n_):
            a, b = V_[i], V_[(i + 1) % n_]
            nx += (a[1] - b[1]) * (a[2] + b[2]); ny += (a[2] - b[2]) * (a[0] + b[0]); nz += (a[0] - b[0]) * (a[1] + b[1])
        self.n = norm(V(nx, ny, nz))

def _quad(a, b, c, d, col, **kw): return Face([a, b, c, d], col, **kw)

def box(x0, y0, z0, x1, y1, z1, col, sides="tbfklr", tex=None, **kw):
    """sides: t top, b bottom, f front(+z), k back(-z), l left(-x), r right(+x); tex: dict side->fn"""
    F = []; tex = tex or {}
    P = lambda x, y, z: V(x, y, z)
    if "t" in sides: F.append(Face([P(x0, y1, z0), P(x0, y1, z1), P(x1, y1, z1), P(x1, y1, z0)], col, tex=tex.get("t"), **kw))
    if "b" in sides: F.append(Face([P(x0, y0, z0), P(x1, y0, z0), P(x1, y0, z1), P(x0, y0, z1)], col, tex=tex.get("b"), **kw))
    if "f" in sides: F.append(Face([P(x0, y0, z1), P(x1, y0, z1), P(x1, y1, z1), P(x0, y1, z1)], col, tex=tex.get("f"), **kw))
    if "k" in sides: F.append(Face([P(x1, y0, z0), P(x0, y0, z0), P(x0, y1, z0), P(x1, y1, z0)], col, tex=tex.get("k"), **kw))
    if "l" in sides: F.append(Face([P(x0, y0, z0), P(x0, y0, z1), P(x0, y1, z1), P(x0, y1, z0)], col, tex=tex.get("l"), **kw))
    if "r" in sides: F.append(Face([P(x1, y0, z1), P(x1, y0, z0), P(x1, y1, z0), P(x1, y1, z1)], col, tex=tex.get("r"), **kw))
    return F

def hexa(A, B, col, **kw):
    """A = 4 bottom pts (ccw seen from above), B = 4 top pts"""
    F = [Face([B[0], B[3], B[2], B[1]], col, **kw), Face([A[0], A[1], A[2], A[3]], col, **kw)]
    for i in range(4):
        j = (i + 1) % 4; F.append(Face([A[i], A[j], B[j], B[i]], col, **kw))
    return F

def cyl(cx, cy, cz, r, h, col, n=12, axis="y", r2=None, caps=True, **kw):
    r2 = r if r2 is None else r2; F = []
    def P(a, rr, hh):
        c_, s = math.cos(a) * rr, math.sin(a) * rr
        if axis == "y": return V(cx + c_, cy + hh, cz + s)
        if axis == "x": return V(cx + hh, cy + c_, cz + s)
        return V(cx + c_, cy + s, cz + hh)
    for i in range(n):
        a0, a1 = TAU * i / n, TAU * (i + 1) / n
        F.append(Face([P(a0, r, 0), P(a0, r2, h), P(a1, r2, h), P(a1, r, 0)], col, **kw))
    if caps:
        top = [P(TAU * i / n, r2, h) for i in range(n)]; bot = [P(TAU * i / n, r, 0) for i in range(n)]
        if r2 > 0: F.append(Face(top[::-1] if axis != "y" else top[::-1], col, **kw))
        F.append(Face(bot, col, **kw))
    for f in F:   # make sure normals point outward
        c = sum((sum(p[k] for p in f.V) / len(f.V) for k in range(1)), 0)
    _fix_out(F, V(cx, cy, cz) + (V(0, h / 2, 0) if axis == "y" else V(h / 2, 0, 0) if axis == "x" else V(0, 0, h / 2)))
    return F

def _fix_out(F, C):
    for f in F:
        ctr = V(*(sum(p[k] for p in f.V) / len(f.V) for k in range(3)))
        if dot(f.n, ctr - C) < 0: f.V = f.V[::-1]; f.n = -f.n

def cone(cx, cy, cz, r, h, col, n=10, **kw):
    F = []; top = V(cx, cy + h, cz)
    for i in range(n):
        a0, a1 = TAU * i / n, TAU * (i + 1) / n
        F.append(Face([V(cx + r * math.cos(a0), cy, cz + r * math.sin(a0)), top, V(cx + r * math.cos(a1), cy, cz + r * math.sin(a1))], col, **kw))
    _fix_out(F, V(cx, cy + h * 0.3, cz)); return F

def sphere(cx, cy, cz, r, col, nu=10, nv=6, sy=1.0, **kw):
    F = []
    for j in range(nv):
        t0, t1 = math.pi * j / nv - math.pi / 2, math.pi * (j + 1) / nv - math.pi / 2
        for i in range(nu):
            a0, a1 = TAU * i / nu, TAU * (i + 1) / nu
            def P(a, t): return V(cx + r * math.cos(t) * math.cos(a), cy + r * sy * math.sin(t), cz + r * math.cos(t) * math.sin(a))
            pts = [P(a0, t0), P(a1, t0), P(a1, t1), P(a0, t1)]
            if j == 0: pts = [pts[0], pts[2], pts[3]]
            elif j == nv - 1: pts = [pts[0], pts[1], pts[2]]
            F.append(Face(pts, col, **kw))
    _fix_out(F, V(cx, cy, cz)); return F

def gable(x0, x1, z0, z1, y0, ridge, col, wall=None, tex=None, over=0.5, axis="x", **kw):
    """gable roof over rectangle; ridge runs along `axis`; returns roof faces + 2 gable triangles"""
    F = []
    if axis == "x":
        zm = (z0 + z1) / 2; a, b = x0 - over, x1 + over
        F.append(Face([V(a, y0, z0 - over), V(b, y0, z0 - over), V(b, ridge, zm), V(a, ridge, zm)], col, tex=tex, double=True, **kw))
        F.append(Face([V(b, y0, z1 + over), V(a, y0, z1 + over), V(a, ridge, zm), V(b, ridge, zm)], col, tex=tex, double=True, **kw))
        if wall: F += [Face([V(x0, y0, z0), V(x0, y0, z1), V(x0, ridge - 0.05, zm)], wall, double=True), Face([V(x1, y0, z1), V(x1, y0, z0), V(x1, ridge - 0.05, zm)], wall, double=True)]
    else:
        xm = (x0 + x1) / 2; a, b = z0 - over, z1 + over
        F.append(Face([V(x0 - over, y0, b), V(x0 - over, y0, a), V(xm, ridge, a), V(xm, ridge, b)], col, tex=tex, double=True, **kw))
        F.append(Face([V(x1 + over, y0, a), V(x1 + over, y0, b), V(xm, ridge, b), V(xm, ridge, a)], col, tex=tex, double=True, **kw))
        if wall: F += [Face([V(x0, y0, z0), V(x1, y0, z0), V(xm, ridge - 0.05, z0)], wall, double=True), Face([V(x1, y0, z1), V(x0, y0, z1), V(xm, ridge - 0.05, z1)], wall, double=True)]
    return F

def xform(F, fn):
    out = []
    for f in F:
        g = Face([fn(p) for p in f.V], f.col, f.emis, f.double, f.tex, f.alpha, f.outline, f.bias, f.spec); out.append(g)
    return out
def rot_faces(F, C, yaw): return xform(F, lambda p: rotY(p, C, yaw))

# ------------------------------------------------------------------ textures (drawn in screen space inside the projected quad)
def _bil(S, u, w):
    a, b, c, d = S
    x = (1 - u) * (1 - w) * a[0] + u * (1 - w) * b[0] + u * w * c[0] + (1 - u) * w * d[0]
    y = (1 - u) * (1 - w) * a[1] + u * (1 - w) * b[1] + u * w * c[1] + (1 - u) * w * d[1]
    return x, y
def grid_tex(nu, nv, col=(0, 0, 0), a=0.22, stagger=False, lw=1.2, vlines=True, dense_cut=6.0):
    """returns fn(c, S, face, depth) drawing courses (v) and joints (u) - bricks/tiles/planks/paving"""
    def fn(c, S, f, depth):
        size = max(abs(S[0][0] - S[2][0]), abs(S[0][1] - S[2][1]))
        if size / max(nu, nv) < dense_cut: return
        c.set_source_rgba(*col, a); c.set_line_width(lw)
        for j in range(1, nv):
            w = j / nv; c.move_to(*_bil(S, 0, w)); c.line_to(*_bil(S, 1, w))
        if vlines:
            for j in range(nv):
                off = 0.5 / nu if (stagger and j % 2) else 0.0
                for i in range(nu + 1):
                    u = i / nu + off
                    if u <= 0.001 or u >= 0.999: continue
                    c.move_to(*_bil(S, u, j / nv)); c.line_to(*_bil(S, u, (j + 1) / nv))
        c.stroke()
    return fn

# ------------------------------------------------------------------ scene
class Scene:
    def __init__(self, cam, light=(-0.45, 0.8, 0.5), amb=0.45, fog=(0.8, 0.86, 0.92), fog_d=0.0012, outline_a=0.16,
                 sun=(1.0, 0.97, 0.9), shadow_a=0.28, sky=(0.75, 0.85, 1.0)):
        self.cam = cam; self.L = norm(V(*light)); self.amb = amb; self.fogc = fog; self.fog_d = fog_d; self.outline_a = outline_a
        self.sun = sun; self.shadow_a = shadow_a; self.sky = sky
        self.items = []; self.ground_items = []; self.casters = []
    def ground(self, fs): self.ground_items.extend(fs)
    def cast(self, fs, gy=0.0):
        for f in fs: self.casters.append((f, gy))
    def face(self, f): self.items.append((0, f))
    def faces(self, fs):
        for f in fs: self.items.append((0, f))
    def sprite(self, P, fn, bias=0.0): self.items.append((1, (P, fn, bias)))
    def line3(self, pts, col, w, a=1.0, bias=0.0): self.items.append((2, (pts, col, w, a, bias)))
    # ------------------------------------------------------------
    def clip_near(self, PC, zn=0.3):
        out = []; n = len(PC)
        for i in range(n):
            a, b = PC[i], PC[(i + 1) % n]
            if a[2] >= zn: out.append(a)
            if (a[2] >= zn) != (b[2] >= zn):
                t = (zn - a[2]) / (b[2] - a[2]); out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, zn))
        return out
    def shade(self, f, depth, ctr):
        n = f.n
        if f.double and dot(n, self.cam.p - ctr) < 0: n = -n
        lam = max(0.0, dot(n, self.L))
        sky = 0.5 + 0.5 * n[1]
        k = self.amb * (0.75 + 0.35 * sky) + (1 - self.amb) * lam
        col = [f.col[i] * k * (self.sun[i] * 0.7 + 0.3) for i in range(3)]
        if f.spec > 0 and lam > 0:
            vdir = norm(self.cam.p - ctr); h = norm(self.L + vdir); s = max(0.0, dot(n, h)) ** 24 * 0.5 * f.spec
            col = [c + s for c in col]
        if f.emis > 0: col = [c * (1 - f.emis) + f.col[i] * f.emis for i, c in enumerate(col)]
        fg = 1 - math.exp(-max(0.0, depth) * self.fog_d)
        return tuple(clamp(col[i] * (1 - fg) + self.fogc[i] * fg) for i in range(3))
    def _path(self, c, PC):
        S = [self.cam.proj_c(p) for p in PC]; c.move_to(*S[0])
        for p in S[1:]: c.line_to(*p)
        c.close_path(); return S
    def _prep(self, f):
        cam = self.cam; V_ = f.V; n_ = len(V_)
        ctr = V(sum(p[0] for p in V_) / n_, sum(p[1] for p in V_) / n_, sum(p[2] for p in V_) / n_)
        if not f.double and dot(f.n, cam.p - ctr) < 0: return None
        PC = [cam.to_cam(p) for p in V_]
        zs = [p[2] for p in PC]
        if max(zs) < 0.3: return None
        if min(zs) < 0.3:
            PC = self.clip_near(PC)
            if len(PC) < 3: return None
        # cheap frustum reject
        xs = [cam.f * p[0] / p[2] for p in PC]; ys = [cam.f * p[1] / p[2] for p in PC]
        if min(xs) > cam.W / 2 + 50 or max(xs) < -cam.W / 2 - 50 or min(ys) > cam.H / 2 + 50 or max(ys) < -cam.H / 2 - 50: return None
        return PC, ctr, sum(p[2] for p in PC) / len(PC)
    def _draw_face(self, c, f, PC, ctr, depth):
        col = self.shade(f, depth, ctr); c.new_path(); S = self._path(c, PC)
        c.set_source_rgba(*col, f.alpha)
        if f.outline and self.outline_a > 0:
            c.fill_preserve(); c.set_source_rgba(col[0] * 0.35, col[1] * 0.35, col[2] * 0.4, self.outline_a * f.alpha); c.set_line_width(1.1); c.stroke()
        else:
            c.fill_preserve(); c.set_line_width(0.7); c.stroke()
        if f.tex is not None and len(PC) == 4 and depth < 160:
            c.save(); c.new_path(); self._path(c, PC); c.clip(); f.tex(c, S, f, depth); c.restore()
    def render(self, c):
        cam = self.cam
        dr = []
        for f in self.ground_items:
            r = self._prep(f)
            if r: dr.append((r[2] - f.bias, f, r[0], r[1]))
        dr.sort(key=lambda d: -d[0])
        for d, f, PC, ctr in dr: self._draw_face(c, f, PC, ctr, d + f.bias)
        # projected shadows
        if self.casters and self.shadow_a > 0 and self.L[1] > 0.08:
            c.push_group(); c.set_source_rgba(0.05, 0.07, 0.12, 1)
            for f, gy in self.casters:
                P = [V(p[0] - self.L[0] * (p[1] - gy) / self.L[1], gy + 0.02, p[2] - self.L[2] * (p[1] - gy) / self.L[1]) for p in f.V]
                PC = [cam.to_cam(p) for p in P]
                if max(p[2] for p in PC) < 0.3: continue
                if min(p[2] for p in PC) < 0.3:
                    PC = self.clip_near(PC)
                    if len(PC) < 3: continue
                c.new_path(); self._path(c, PC); c.fill()
            c.pop_group_to_source(); c.paint_with_alpha(self.shadow_a)
        draws = []
        for kind, it in self.items:
            if kind == 0:
                r = self._prep(it)
                if r: draws.append((r[2] - it.bias, 0, it, r))
            elif kind == 1:
                P, fn, bias = it; pc = cam.to_cam(P)
                if pc[2] > 0.3: draws.append((pc[2] - bias, 1, it, pc))
            else:
                pts, col, w, a, bias = it; PC = [cam.to_cam(p) for p in pts]
                if all(p[2] < 0.3 for p in PC): continue
                draws.append((sum(p[2] for p in PC) / len(PC) - bias, 2, it, PC))
        draws.sort(key=lambda d: -d[0])
        for d, kind, it, r in draws:
            if kind == 0: self._draw_face(c, it, r[0], r[1], r[2])
            elif kind == 1:
                P, fn, bias = it; sx, sy = cam.proj_c(r); fn(c, sx, sy, cam.f / r[2])
            else:
                pts, col, w, a, bias = it; PC = r
                fg = 1 - math.exp(-max(0.0, d) * self.fog_d); cc = lc(col, self.fogc, fg)
                c.set_source_rgba(*cc, a); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
                for i in range(len(PC) - 1):
                    p0, p1 = PC[i], PC[i + 1]
                    if p0[2] < 0.3 and p1[2] < 0.3: continue
                    if p0[2] < 0.3 or p1[2] < 0.3:
                        q = self.clip_near([p0, p1]);
                        if len(q) < 2: continue
                        p0, p1 = q[0], q[-1]
                    zz = (p0[2] + p1[2]) / 2; c.set_line_width(max(0.8, w * cam.f / zz))
                    c.move_to(*cam.proj_c(p0)); c.line_to(*cam.proj_c(p1)); c.stroke()
        self.items = []; self.ground_items = []; self.casters = []

# ------------------------------------------------------------------ 2D helpers
WHITE = (1, 1, 1); BLACK = (0, 0, 0); GOLD = hx("#ffd166"); RED = hx("#e63946"); OUT = hx("#1d1d2c"); CREAM = hx("#fff3d6")
GREEN = hx("#3fb37f"); BLUE = hx("#118ab2")
FONT_T = "Luckiest Guy"; FONT_S = "Fredoka"
def ell(c, x, y, rx, ry=None, fill=WHITE, line=OUT, lw=3, a=1.0):
    ry = rx if ry is None else ry
    if rx <= 0 or ry <= 0: return
    c.save(); c.translate(x, y); c.scale(rx, ry); c.arc(0, 0, 1, 0, TAU); c.restore()
    if fill is not None: c.set_source_rgba(*fill, a); c.fill_preserve() if line else c.fill()
    if line is not None: c.set_source_rgba(*line, a); c.set_line_width(lw); c.stroke()
    c.new_path()
def poly(c, pts, fill=WHITE, line=OUT, lw=3, a=1.0, close=True):
    c.new_path(); c.move_to(*pts[0])
    for p in pts[1:]: c.line_to(*p)
    if close: c.close_path()
    if fill is not None: c.set_source_rgba(*fill, a); c.fill_preserve() if line else c.fill()
    if line is not None: c.set_source_rgba(*line, a); c.set_line_width(lw); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke()
    c.new_path()
def rrect(c, x, y, w, h, r, fill=WHITE, line=OUT, lw=3, a=1.0):
    if w <= 0 or h <= 0: return
    r = min(r, w / 2, h / 2); c.new_path()
    c.arc(x + w - r, y + r, r, -math.pi / 2, 0); c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi); c.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); c.close_path()
    if fill is not None: c.set_source_rgba(*fill, a); c.fill_preserve() if line else c.fill()
    if line is not None: c.set_source_rgba(*line, a); c.set_line_width(lw); c.stroke()
    c.new_path()
def glow(c, x, y, r, col, a=0.6):
    g = cairo.RadialGradient(x, y, 0, x, y, r); g.add_color_stop_rgba(0, *col, a); g.add_color_stop_rgba(1, *col, 0)
    c.set_source(g); c.arc(x, y, r, 0, TAU); c.fill()
def shade(c, col, a): c.set_source_rgba(*col, a); c.paint()
def text_w(c, s, size, font=FONT_T, bold=False):
    c.select_font_face(font, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL); c.set_font_size(size)
    return c.text_extents(s).x_advance
def text(c, s, x, y, size, col=WHITE, font=FONT_S, anchor="c", a=1.0, stroke=None, sw=0, bold=True):
    if a <= 0: return
    c.select_font_face(font, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL); c.set_font_size(size)
    e = c.text_extents(s); w = e.x_advance
    xx = x - w / 2 if anchor == "c" else x - w if anchor == "r" else x
    yy = y + size * 0.36
    c.new_path(); c.move_to(xx, yy); c.text_path(s)
    if stroke is not None and sw > 0:
        c.set_source_rgba(*stroke, a); c.set_line_width(sw); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke_preserve()
    c.set_source_rgba(*col, a); c.fill(); c.new_path()
    return w
def pop_k(p):
    if p <= 0: return 0.0
    if p >= 1: return 1.0
    return 1 + 0.25 * math.sin(p * math.pi) * (1 - p) * 2 if p > 0.5 else ease_out(p * 2) * 1.08
def label(c, s, x, y, size, col=OUT, bg=GOLD, pop=1.0, font=FONT_T):
    k = pop_k(pop)
    if k <= 0: return
    c.save(); c.translate(x, y); c.scale(k, k)
    w = text_w(c, s, size, font) + size * 0.9; h = size * 1.35
    rrect(c, -w / 2 + 4, -h / 2 + 7, w, h, h / 2, fill=(0, 0, 0), line=None, a=0.25)
    rrect(c, -w / 2, -h / 2, w, h, h / 2, fill=bg, line=OUT, lw=max(3, size * 0.08))
    text(c, s, 0, 2, size, col, font=font, bold=False)
    c.restore()
def title(c, s, x, y, size, col=GOLD, pop=1.0):
    k = pop_k(pop)
    if k <= 0: return
    c.save(); c.translate(x, y); c.scale(k, k)
    text(c, s, 4, 8, size, (0, 0, 0), font=FONT_T, a=0.35, bold=False)
    text(c, s, 0, 0, size, col, font=FONT_T, stroke=OUT, sw=size * 0.16, bold=False)
    c.restore()
def arrow2d(c, x, y, size, col, ang, a=1.0):
    c.save(); c.translate(x, y); c.rotate(ang); s = size
    poly(c, [(-s * 0.6, -s * 0.22), (s * 0.1, -s * 0.22), (s * 0.1, -s * 0.5), (s * 0.7, 0), (s * 0.1, s * 0.5), (s * 0.1, s * 0.22), (-s * 0.6, s * 0.22)], fill=col, lw=3, a=a)
    c.restore()

# ------------------------------------------------------------------ timeline (voice driven)
G = {}
def setup(LINES, lines_json, PAD, start=0.6):
    J = json.load(open(lines_json)); META = []; TL = []; t = start; ORDER = []
    for i, (vo, txt, nm) in enumerate(LINES):
        d = J[str(i)]; dur = d["dur"]; words = [(w, s, e) for w, s, e in d["words"]]
        META.append({"words": words, "dur": dur, "voice": vo, "text": txt}); ORDER.append(nm)
        t0 = t; t1 = t + dur + PAD.get(i, 0.45); TL.append((t0, t1)); t = t1
    G.update(META=META, TL=TL, TOTAL=t, ORDER=ORDER); return META, TL, t, ORDER
def line_at(T):
    TL = G["TL"]
    for i, (a, b) in enumerate(TL):
        if T < b: return i
    return len(TL) - 1
def W_(i, k):
    w = G["META"][i]["words"]; return w[min(k, len(w) - 1)][1]
def F_(i, fr): return (G["TL"][i][1] - G["TL"][i][0]) * fr
def prog(lt, t0, d=0.4): return clamp((lt - t0) / d)

def ease_cam(i, lt, cur, prev, dur=1.6):
    """blend from previous line's final camera to this line's camera over `dur` s"""
    if prev is None or lt >= dur: return cur
    u = ease(lt / dur)
    t = lc(prev[0], cur[0], u); dy = cur[1] - prev[1]
    while dy > math.pi: dy -= TAU
    while dy < -math.pi: dy += TAU
    return (V(*t), prev[1] + dy * u, lerp(prev[2], cur[2], u), math.exp(lerp(math.log(prev[3]), math.log(cur[3]), u)))

def subtitles(c, T, i, lt, y=None, size=46):
    y = VH - 110 if y is None else y
    M = G["META"][i]; words = M["words"]
    if not words or lt > M["dur"] + 0.25: return
    # group into chunks of <= 6 words / 38 chars
    chunks = []; cur = []
    for k, (w, s, e) in enumerate(words):
        cur.append(k)
        if len(cur) >= 6 or sum(len(words[j][0]) + 1 for j in cur) > 36 or w[-1] in ".!?": chunks.append(cur); cur = []
    if cur: chunks.append(cur)
    ch = chunks[0]
    for cc in chunks:
        if words[cc[0]][1] <= lt + 0.05: ch = cc
    ws = [words[k][0] for k in ch]; widths = [text_w(c, w + " ", size, FONT_S, True) for w in ws]; W = sum(widths) - text_w(c, " ", size, FONT_S, True)
    rrect(c, VW / 2 - W / 2 - 28, y - size * 0.92, W + 56, size * 1.84, 26, fill=(0.05, 0.07, 0.12), line=None, a=0.72)
    x = VW / 2 - W / 2
    for k, w, wd in zip(ch, ws, widths):
        spoken = words[k][1] <= lt
        col = GOLD if (spoken and lt < words[k][2] + 0.15) else WHITE
        text(c, w, x, y, size, col, font=FONT_S, anchor="l", stroke=OUT, sw=size * 0.13)
        x += wd

# ------------------------------------------------------------------ render driver
_FRAME = [None]
def _render(args):
    a, b, j = args
    os.makedirs("clips", exist_ok=True); out = f"clips/part{j:02d}.mp4"
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{VW}x{VH}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, VW, VH)
    for f in range(a, b):
        c = cairo.Context(surf); _FRAME[0](c, f); surf.flush(); p.stdin.write(bytes(surf.get_data()))
    p.stdin.close(); p.wait(); return out
def main(frame, parts=24, procs=4):
    _FRAME[0] = frame; os.makedirs("stills", exist_ok=True)
    N = int(math.ceil(G["TOTAL"] * FPS))
    if len(sys.argv) < 2: return
    if sys.argv[1] == "stills":
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, VW, VH)
        fr = float(sys.argv[3]) if len(sys.argv) > 3 else 0.6; TL = G["TL"]
        if sys.argv[2] == "t":
            for T in [float(x) for x in sys.argv[3].split(",")]:
                c = cairo.Context(surf); frame(c, int(T * FPS)); surf.write_to_png(f"stills/t{T:.1f}.png")
            print("ok"); return
        ids = [int(x) for x in sys.argv[2].split(",")] if sys.argv[2] != "all" else list(range(len(TL)))
        for i in ids:
            T = TL[i][0] + (TL[i][1] - TL[i][0]) * fr; c = cairo.Context(surf); frame(c, int(T * FPS)); surf.write_to_png(f"stills/s{i:02d}.png")
        from PIL import Image
        per = 10
        for part in range((len(ids) + per - 1) // per):
            sub = ids[part * per:(part + 1) * per]
            sh = Image.new("RGB", (min(5, len(sub)) * 384, ((len(sub) + 4) // 5) * 216))
            for j, i in enumerate(sub): sh.paste(Image.open(f"stills/s{i:02d}.png").convert("RGB").resize((384, 216)), ((j % 5) * 384, (j // 5) * 216))
            sh.save(f"sheet{part}.jpg", quality=85)
        print("ok", round(G["TOTAL"], 1))
    elif sys.argv[1] == "render":
        from multiprocessing import Pool
        step = int(math.ceil(N / parts)); jobs = [(j * step, min(N, (j + 1) * step), j) for j in range(parts) if j * step < N]
        if len(sys.argv) > 2: jobs = [jobs[int(x)] for x in sys.argv[2].split(",")]
        with Pool(procs) as pool:
            for o in pool.imap_unordered(_render, jobs): print(o, flush=True)
        print("done", round(G["TOTAL"], 2))
