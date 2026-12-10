"""Shared 3D helpers for the vertical explainers: textures, prisms, flat sea, waves, rain, small vehicles."""
from engine import *
from engine import _bil

def f_ctr(f): return V(*(sum(p[k] for p in f.V) / len(f.V) for k in range(3)))
def fixo(F, C=None):
    C = C or V(*(sum(f_ctr(f)[k] for f in F) / len(F) for k in range(3)))
    for f in F:
        if dot(f.n, f_ctr(f) - C) < 0: f.V = f.V[::-1]; f.n = -f.n
    return F
def up(f):
    if f.n[1] < 0: f.V = f.V[::-1]; f.n = -f.n
    return f

# ------------------------------------------------------------------ textures
def _size(S): return max(abs(S[0][0] - S[2][0]), abs(S[0][1] - S[2][1]))
def stripe_tex(n, col, a=0.3, lw=0.06, vert=False):
    def fn(c, S, f, depth):
        size = _size(S)
        if size < 14: return
        c.set_source_rgba(*col, a); c.set_line_width(max(0.8, size / n * lw * 4))
        for j in range(1, n):
            if vert: c.move_to(*_bil(S, j / n, 0)); c.line_to(*_bil(S, j / n, 1))
            else: c.move_to(*_bil(S, 0, j / n)); c.line_to(*_bil(S, 1, j / n))
        c.stroke()
    return fn
def win_tex(nu, nv, col=(0.2, 0.35, 0.55), a=0.55, lit=0.0):
    def fn(c, S, f, depth):
        if _size(S) < 10: return
        c.set_source_rgba(*((1, 0.8, 0.45) if lit else col), a if not lit else 0.85)
        for j in range(nu):
            for k in range(nv):
                q = [_bil(S, (j + 0.2) / nu, (k + 0.25) / nv), _bil(S, (j + 0.8) / nu, (k + 0.25) / nv), _bil(S, (j + 0.8) / nu, (k + 0.7) / nv), _bil(S, (j + 0.2) / nu, (k + 0.7) / nv)]
                c.move_to(*q[0]); [c.line_to(*p) for p in q[1:]]; c.close_path()
        c.fill()
    return fn
def dots_tex(seed, n, col, a=0.5, rmax=90):
    def fn(c, S, f, depth):
        size = _size(S)
        if size < 12: return
        r = random.Random(seed); rad = min(4.0, max(0.8, size / rmax)); c.set_source_rgba(*col, a)
        for k in range(int(min(n, size * 0.6))):
            x, y = _bil(S, r.random(), r.random()); c.arc(x, y, rad * r.uniform(0.6, 1.3), 0, TAU); c.fill()
    return fn
def grid_lines(nu, nv, col=(0, 0, 0), a=0.25):
    def fn(c, S, f, depth):
        if _size(S) < 14: return
        c.set_source_rgba(*col, a); c.set_line_width(1.0)
        for j in range(1, nu): c.move_to(*_bil(S, j / nu, 0)); c.line_to(*_bil(S, j / nu, 1))
        for k in range(1, nv): c.move_to(*_bil(S, 0, k / nv)); c.line_to(*_bil(S, 1, k / nv))
        c.stroke()
    return fn

# ------------------------------------------------------------------ shapes
def prism(pts, y0, y1, col, top=True, bottom=False, sides=True, **kw):
    """vertical prism over a 2D polygon pts=[(x,z),...]"""
    F = []
    if top: F.append(up(Face([V(x, y1, z) for x, z in pts], col, **kw)))
    if bottom: F.append(Face([V(x, y0, z) for x, z in pts], col, **kw))
    if sides:
        n = len(pts)
        for i in range(n):
            (ax, az), (bx, bz) = pts[i], pts[(i + 1) % n]
            F.append(Face([V(ax, y0, az), V(bx, y0, bz), V(bx, y1, bz), V(ax, y1, az)], col, **kw))
    cx = sum(p[0] for p in pts) / len(pts); cz = sum(p[1] for p in pts) / len(pts)
    return fixo(F, V(cx, (y0 + y1) / 2, cz))
def hexpts(cx, cz, R, rot=0.0): return [(cx + R * math.cos(rot + TAU * k / 6), cz + R * math.sin(rot + TAU * k / 6)) for k in range(6)]
def grow(F, base_y, k):
    if k >= 1: return F
    return xform(F, lambda p: V(p[0], base_y + (p[1] - base_y) * max(0.02, k), p[2]))
def tube(sc, pts, col, w=1.0, a=1.0, bias=0.0):
    sc.line3(pts, lc(col, (0, 0, 0), 0.35), w * 1.25, a, bias); sc.line3(pts, col, w, a, bias - 0.01)
def flow_dots(sc, pts, T, col=(1, 1, 1), n=10, speed=0.3, r=0.5, bias=-1):
    L = [0.0]
    for a, b in zip(pts, pts[1:]): L.append(L[-1] + length(b - a))
    if L[-1] <= 0: return
    for q in range(n):
        d = ((T * speed + q / n) % 1) * L[-1]
        for k in range(len(L) - 1):
            if L[k + 1] >= d:
                u = (d - L[k]) / max(1e-6, L[k + 1] - L[k]); P = pts[k] + (pts[k + 1] - pts[k]) * u
                sc.sprite(P, lambda c_, sx, sy, sp: ell(c_, sx, sy, min(14, max(2, r * sp)), fill=col, line=None, a=0.9), bias=bias); break
def tree(x, y, z, s=1.0, k=0):
    leaf = [hx("#3f8f3a"), hx("#4c9a3e"), hx("#2f7d3a"), hx("#5aa646")][k % 4]
    return cyl(x, y, z, 0.25 * s, 2.0 * s, hx("#6d4c41"), n=6) + sphere(x, y + 2.6 * s, z, 1.5 * s, leaf, nu=8, nv=5)

# ------------------------------------------------------------------ sea
SEA = hx("#1f8fb8"); SEA_D = hx("#13668f"); BED = hx("#3b6f73")
def sea_faces(ext=720, cell=60, bed_y=-20.0, col=SEA, cold=SEA_D, alpha=0.82):
    G0, G1 = [], []
    n = int(ext / cell)
    for i in range(-n, n):
        for j in range(-n, n):
            x0, z0 = i * cell, j * cell
            G0.append(Face([V(x0, bed_y, z0), V(x0, bed_y, z0 + cell), V(x0 + cell, bed_y, z0 + cell), V(x0 + cell, bed_y, z0)], jitter(BED, i * 13 + j * 7, 0.05), outline=False))
            G1.append(Face([V(x0, 0, z0), V(x0, 0, z0 + cell), V(x0 + cell, 0, z0 + cell), V(x0 + cell, 0, z0)], jitter(col, i * 37 + j, 0.025), outline=False, alpha=alpha, bias=1000, spec=0.6))
    E = ext; F = 9000
    for (x0, x1, z0, z1) in ((-F, F, -F, -E), (-F, F, E, F), (-F, -E, -E, E), (E, F, -E, E)):
        G1.append(Face([V(x0, 0, z0), V(x0, 0, z1), V(x1, 0, z1), V(x1, 0, z0)], cold, outline=False, bias=1000, spec=0.4))
    return G0, G1
def waves(sc, T, cam, cx=0, cz=0, n=220, spread=500, storm=0.0, skip=None, a0=0.55):
    r = random.Random(5)
    for k in range(n + int(200 * storm)):
        x = cx + r.uniform(-spread, spread); z = cz + r.uniform(-spread, spread)
        if skip and skip(x, z): continue
        if math.hypot(x - cam.p[0], z - cam.p[2]) < 40: continue
        ph = (T * 0.25 + r.random()) % 1; a = math.sin(math.pi * ph) * (a0 + 0.4 * storm)
        L = r.uniform(4, 12) * (1 + storm)
        sc.line3([V(x - L, 0.15, z + ph * 6), V(x + L, 0.15, z + ph * 6 + 1.5)], (1, 1, 1), 0.6 + 0.5 * storm, a, bias=-2)
def wake(sc, P, d, T, n=8, w=1.0):
    side = V(-d[2], 0, d[0])
    for q in range(n):
        u = ((T * 0.8 + q / n) % 1)
        for sg in (-1, 1):
            Pp = P - d * (u * 40 * w) + side * (sg * (2 + 12 * u) * w)
            sc.sprite(V(Pp[0], 0.2, Pp[2]), lambda c_, sx, sy, sp, u=u: ell(c_, sx, sy, min(60, (1 + 2 * u) * sp), min(20, (0.5 + 0.8 * u) * sp), fill=WHITE, line=None, a=0.6 * (1 - u)), bias=-3)
def tug(sc, x, z, yaw, T, k=0, s=1.0, col=hx("#e63946")):
    F = []
    hull = [(-7, -2.6), (5, -2.6), (8.5, 0), (5, 2.6), (-7, 2.6)]
    F += prism([(a * s, b * s) for a, b in hull], -0.6, 1.6 * s, col)
    F += box(-5 * s, 1.6 * s, -1.8 * s, 1 * s, 2.0 * s, 1.8 * s, hx("#343a40"))
    F += box(-3 * s, 2.0 * s, -1.5 * s, 1.5 * s, 4.6 * s, 1.5 * s, WHITE, tex={"f": win_tex(3, 1), "k": win_tex(3, 1), "r": win_tex(2, 1)})
    F += cyl(-3.8 * s, 2.0 * s, 0, 0.6 * s, 4.2 * s, hx("#ffc300"), n=8)
    bob = 0.25 * math.sin(T * 1.8 + k)
    F = xform(F, lambda p: V(p[0], p[1] + bob, p[2]))
    sc.faces(rot_faces([Face([V(p[0] + x, p[1], p[2] + z) for p in f.V], f.col, f.emis, f.double, f.tex, f.alpha, f.outline, f.bias, f.spec) for f in F], V(x, 0, z), yaw))
    for q in range(4):
        u = (T * 0.5 + q / 4) % 1; Pp = rotY(V(x - 3.8 * s, 6.6 * s + 4 * u, z), V(x, 0, z), yaw)
        sc.sprite(Pp, lambda c_, sx, sy, sp, u=u: ell(c_, sx, sy, min(50, (0.8 + 1.5 * u) * sp), fill=(0.8, 0.8, 0.84), line=None, a=0.6 * (1 - u)), bias=-1)

# ------------------------------------------------------------------ 2D
def rain(c, T, a=0.6, n=260, slant=0.25):
    r = random.Random(3); c.set_line_width(2.2); c.set_source_rgba(0.85, 0.9, 1.0, a)
    for k in range(n):
        x = (r.uniform(0, VW + 400) - T * 900 * slant + r.random() * 9) % (VW + 400) - 200
        y = (r.uniform(0, VH) + T * 1800 * (0.8 + 0.4 * r.random())) % (VH + 80) - 40
        c.move_to(x, y); c.line_to(x - 30 * slant, y + 34)
    c.stroke()
def sparkle(c, x, y, s, a=0.95):
    if s <= 1: return
    c.set_source_rgba(1, 1, 1, a)
    c.move_to(x, y - s); c.line_to(x + s * 0.18, y - s * 0.18); c.line_to(x + s, y); c.line_to(x + s * 0.18, y + s * 0.18); c.line_to(x, y + s)
    c.line_to(x - s * 0.18, y + s * 0.18); c.line_to(x - s, y); c.line_to(x - s * 0.18, y - s * 0.18); c.close_path(); c.fill()
def fish2d(c, x, y, s, col, sgn=1, a=1.0):
    c.save(); c.translate(x, y); c.scale(sgn, 1)
    ell(c, 0, 0, s, s * 0.5, fill=col, lw=2, a=a); poly(c, [(-s * 0.8, 0), (-s * 1.5, -s * 0.5), (-s * 1.5, s * 0.5)], fill=col, lw=2, a=a)
    ell(c, s * 0.5, -s * 0.1, s * 0.12, fill=OUT, line=None, a=a); c.restore()
