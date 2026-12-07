"""How to Build a Bullet Train - vertical 3D explainer (1080x1920).   AUDIO=<dir> python3 train.py stills all 0.6 | render"""
import os, sys
os.environ.setdefault("ENGINE_SIZE", "1080x1920")
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, ROOT); sys.path.insert(0, HERE)
from engine import *
from engine import _bil
from world import sky, mountains, clouds, vignette, sun_rays
from cta import ICONS, like_sub, share_btn
from script import LINES
AUDIO = os.environ.get("AUDIO", "/tmp/claude-0/s/512809031977/scratchpad/train/audio")

PAD = {i: 0.45 for i in range(len(LINES))}
for nm in ("hook", "tunnel", "slab", "weld", "panto", "wheels", "beak", "bird", "quake", "outro", "cta"):
    PAD[[l[2] for l in LINES].index(nm)] = 0.8
PAD[len(LINES) - 1] = 2.5
META, TL, TOTAL, ORDER = setup(LINES, os.path.join(AUDIO, "lines.json"), PAD, start=0.4)
IDX = {n: k for k, n in enumerate(ORDER)}
cam = Cam(fov=60)
SUB_Y = VH - 560

# ------------------------------------------------------------------ world layout (track along +x)
TY = 9.0                     # viaduct deck top
RT = TY + 0.48               # rail top
TZ = -2.5                    # our track (train) ; other track at +2.5
PX = 262.0                   # tunnel portal
RX = -60.0                   # river crossing
WIRE_Y = TY + 5.4
CONC = (0.80, 0.80, 0.78); CONC_D = (0.66, 0.66, 0.65); SLAB = (0.72, 0.72, 0.72); STEEL = (0.55, 0.56, 0.6)
GRASS = [hx("#7cc46a"), hx("#93cf6b"), hx("#b9d873"), hx("#d9c879"), hx("#6fb865")]

def hfn(x, z):
    h = 1.2 * math.sin(x * 0.013 + 1) + 1.0 * math.sin(z * 0.017 + x * 0.004)
    h += 30 * clamp((abs(z) - 140) / 260) ** 1.5 * (0.6 + 0.4 * math.sin(x * 0.01 + z * 0.002))
    h -= 7.5 * math.exp(-((x - RX) / 30) ** 2)
    h += 85 * ease((x - 185) / 150) * math.exp(-(z / 320) ** 2) * (0.85 + 0.15 * math.sin(z * 0.03))
    if x <= PX + 0.01: h = min(h, TY - 0.6 + max(0.0, abs(z) - 9) * 0.95)
    return h
def ground_col(x, z, y, raw):
    if abs(x - RX) < 17: return hx("#d8c9a0")
    if raw - y > 0.6 and x > 150: return hx("#8fbf5f")               # cutting slopes
    if y > 62: return hx("#9a9c93")
    if y > 14: return lc(hx("#4f8f48"), hx("#3d7a3f"), clamp((y - 14) / 40))
    k = (int((x + 2000) // 70) * 7 + int((z + 2000) // 55) * 13) % 5
    return GRASS[k]
def _raw(x, z):
    h = 1.2 * math.sin(x * 0.013 + 1) + 1.0 * math.sin(z * 0.017 + x * 0.004)
    h += 30 * clamp((abs(z) - 140) / 260) ** 1.5 * (0.6 + 0.4 * math.sin(x * 0.01 + z * 0.002))
    h -= 7.5 * math.exp(-((x - RX) / 30) ** 2)
    return h + 85 * ease((x - 185) / 150) * math.exp(-(z / 320) ** 2) * (0.85 + 0.15 * math.sin(z * 0.03))

_TER = []
def terrain_faces():
    if _TER: return _TER
    xs = sorted(set([float(x) for x in range(-560, 600, 20)] + [PX, PX - 6, PX - 12, PX + 6]))
    zs = sorted(set([float(z) for z in range(-460, 461, 20)] + [float(z) for z in range(-40, 41, 4)]))
    H = [[hfn(x, z) for z in zs] for x in xs]
    for i in range(len(xs) - 1):
        for j in range(len(zs) - 1):
            a = V(xs[i], H[i][j], zs[j]); b = V(xs[i + 1], H[i + 1][j], zs[j]); cc = V(xs[i + 1], H[i + 1][j + 1], zs[j + 1]); d = V(xs[i], H[i][j + 1], zs[j + 1])
            mx, mz = (xs[i] + xs[i + 1]) / 2, (zs[j] + zs[j + 1]) / 2; my = (a[1] + b[1] + cc[1] + d[1]) / 4
            _TER.append(Face([a, d, cc, b], jitter(ground_col(mx, mz, my, _raw(mx, mz)), i * 131 + j, 0.015), outline=False))
    for z in range(-460, 460, 20):                                    # river
        _TER.append(Face([V(RX - 15, -3.2, z), V(RX - 15, -3.2, z + 20), V(RX + 15, -3.2, z + 20), V(RX + 15, -3.2, z)], jitter(hx("#4a9fd8"), z, 0.03), outline=False, bias=-0.5, spec=1.2))
    r = random.Random(11)                                              # billboard trees (data only)
    while len(TREES) < 420:
        x, z = r.uniform(-540, 560), r.uniform(-440, 440)
        if abs(z) < 32 or abs(x - RX) < 20: continue
        y = hfn(x, z)
        if y > 60: continue
        dense = y > 12 or abs(z) > 160
        if not dense and r.random() < 0.55: continue
        TREES.append((x, y, z, r.uniform(0.8, 1.4), r.randrange(4), "pine" if y > 12 or r.random() < 0.3 else "round"))
    r = random.Random(5)
    while len(HOUSES) < 26:
        x, z = r.uniform(-420, 140), r.choice([-1, 1]) * r.uniform(45, 200)
        if abs(x - RX) < 30: continue
        HOUSES.append((x, hfn(x, z), z, r.uniform(0, 3), r.randrange(3)))
    return _TER
TREES = []; HOUSES = []
LEAF = [hx("#3f8f3a"), hx("#4c9a3e"), hx("#2f7d3a"), hx("#5aa646")]
def trees(sc, cam):
    rt = cam.rt
    for x, y, z, s, k, kind in TREES:
        d = math.hypot(x - cam.p[0], z - cam.p[2])
        if d > 520: continue
        P = V(x, y, z); h = 8 * s; w = 2.8 * s; col = LEAF[k]; R = V(rt[0], 0, rt[2])
        F = [Face([P - R * 0.25, P + R * 0.25, P + R * 0.25 + V(0, h * 0.35, 0), P - R * 0.25 + V(0, h * 0.35, 0)], hx("#6d4c35"), emis=0.5, double=True, outline=False)]
        if kind == "pine": F.append(Face([P - R * w + V(0, h * 0.2, 0), P + R * w + V(0, h * 0.2, 0), P + V(0, h, 0)], col, emis=0.45, double=True))
        else: F.append(Face([P + R * (w * math.cos(a)) + V(0, h * 0.62 + h * 0.4 * math.sin(a), 0) for a in [TAU * q / 9 for q in range(9)]], col, emis=0.45, double=True))
        sc.ground(F)
def houses(sc):
    for x, y, z, yaw, k in HOUSES:
        wall = [hx("#f1e3c8"), hx("#e8d2b0"), hx("#f6efe3")][k]; roof = [hx("#c0392b"), hx("#5d6d7e"), hx("#a0522d")][k]
        F = box(x - 4, y - 1, z - 3, x + 4, y + 3.2, z + 3, wall) + gable(x - 4, x + 4, z - 3, z + 3, y + 3.2, y + 5.6, roof, wall=wall, over=0.4)
        for f in F: f.bias = 1
        sc.ground(F)

# ------------------------------------------------------------------ viaduct, track, catenary, portal
SEG = 25.0
def deck(sc, cam, x0=-560, x1=PX, ballast=0.0, slab_rise=1.0, roll=None, weld=None):
    near = 1 if cam.p[2] > 0 else -1
    G_ = []
    for xa in range(int(x0), int(x1), int(SEG)):
        xb = min(x1, xa + SEG)
        if abs((xa + xb) / 2 - cam.p[0]) > 700: continue
        gy = hfn(xa, 0)
        G_ += [Face(f.V, f.col, bias=30, tex=f.tex, outline=f.outline) for f in box(xa, TY - 1.4, -6.2, xb, TY, 6.2, CONC, sides="tbfk")]
        for zs_ in (-1, 1):
            b = 30 + (8 if zs_ == near else -2)
            G_ += [Face(f.V, CONC_D if f.n[1] < 0.5 else CONC, bias=b) for f in box(xa, TY, 6.2 * zs_ - 0.35, xb, TY + 1.1, 6.2 * zs_ + 0.35, CONC, sides="tfk")]
        if gy < TY - 2:
            G_ += [Face(f.V, CONC_D, bias=25) for f in box(xa - 1.1, gy - 1, -2.6, xa + 1.1, TY - 1.4, 2.6, CONC_D, sides="fklr")]
            G_ += [Face(f.V, CONC, bias=25.5) for f in box(xa - 1.6, TY - 2.4, -5.2, xa + 1.6, TY - 1.4, 5.2, CONC, sides="bfklr")]
        for zc in (TZ, -TZ):
            if zc == TZ and ballast > 0:          # loose stones + sleepers
                G_ += [Face(f.V, jitter((0.56, 0.53, 0.5), int(xa), 0.04), bias=31, tex={"t": None}.get("t")) for f in box(xa, TY, zc - 1.9, xb, TY + 0.38, zc + 1.9, (0.55, 0.52, 0.5), sides="tfk")]
                for q in range(int(SEG / 0.65)):
                    xs_ = xa + q * 0.65 + 0.1
                    if xs_ + 0.26 > xb: break
                    G_ += [Face(f.V, (0.62, 0.6, 0.58), bias=31.5) for f in box(xs_, TY + 0.38, zc - 1.25, xs_ + 0.26, TY + 0.46, zc + 1.25, (0.6, 0.58, 0.56), sides="t")]
            else:
                rise = TY - 0.32 * (1 - slab_rise) if zc == TZ else TY
                G_ += [Face(f.V, SLAB, bias=31, tex=f.tex) for f in box(xa, rise - 0.02, zc - 1.3, xb, rise + 0.3, zc + 1.3, SLAB, sides="tfk", tex={"t": grid_tex(5, 1, a=0.3, dense_cut=3)})]
            for rz in (zc - 0.72, zc + 0.72):
                ry = RT - 0.02
                if weld is not None and zc == TZ and xa <= weld[0] < xb:
                    gap = weld[1]
                    for (p0, p1) in ((xa, weld[0] - gap / 2), (weld[0] + gap / 2, xb)):
                        G_ += [Face(f.V, f.col, bias=33, spec=1.5, emis=f.emis) for f in rail_faces(p0, p1, rz)]
                    continue
                G_.append(Face([V(xa, ry, rz - 0.08), V(xa, ry, rz + 0.08), V(xb, ry, rz + 0.08), V(xb, ry, rz - 0.08)], STEEL, bias=33, spec=2.0))
                G_.append(Face([V(xa, ry, rz + near * 0.08), V(xb, ry, rz + near * 0.08), V(xb, ry - 0.18, rz + near * 0.08), V(xa, ry - 0.18, rz + near * 0.08)], (0.38, 0.32, 0.3), bias=32.8, double=True, outline=False))
    if roll: G_ = xform(G_, roll)
    sc.ground(G_)
def rail_faces(x0, x1, rz):
    """detailed rail (head, web, foot) for close-ups"""
    y = RT; F = []
    F += box(x0, y - 0.05, rz - 0.036, x1, y, rz + 0.036, STEEL, sides="tfklr")
    F += box(x0, y - 0.14, rz - 0.009, x1, y - 0.05, rz + 0.009, (0.42, 0.36, 0.33), sides="fklr")
    F += box(x0, y - 0.17, rz - 0.075, x1, y - 0.14, rz + 0.075, (0.42, 0.36, 0.33), sides="tfklr")
    return F
def masts(sc, cam, x0=-560, x1=PX, roll=None, zap=None, T=0.0, sides=(-1, 1)):
    F = []; L = []
    for xa in range(int(x0) + 10, int(x1), 50):
        if abs(xa - cam.p[0]) > 600: continue
        for zs_ in sides:
            zm = 6.6 * zs_
            F += box(xa - 0.18, TY, zm - 0.18, xa + 0.18, TY + 7.6, zm + 0.18, (0.62, 0.64, 0.66))
            zc = TZ if zs_ < 0 else -TZ
            L.append(([V(xa, TY + 7.0, zm), V(xa, TY + 7.0, zc)], (0.35, 0.37, 0.4), 0.09))
            L.append(([V(xa, TY + 6.0, zm), V(xa, WIRE_Y + 0.6, zc)], (0.35, 0.37, 0.4), 0.06))
    for zc in (TZ, -TZ):
        xa = int(x0) + 10
        while xa < x1:
            xb = min(x1, xa + 50)
            if abs((xa + xb) / 2 - cam.p[0]) < 650:
                L.append(([V(xa, WIRE_Y, zc), V(xb, WIRE_Y, zc)], (0.2, 0.18, 0.16), 0.035))
                L.append(([V(xa, WIRE_Y + 1.2, zc), V((xa + xb) / 2, WIRE_Y + 0.45, zc), V(xb, WIRE_Y + 1.2, zc)], (0.25, 0.23, 0.2), 0.03))
            xa = xb
    if roll:
        F = xform(F, roll); L = [([roll(p) for p in pts], col, w) for pts, col, w in L]
    sc.faces(F)
    for pts, col, w in L: sc.line3(pts, col, w, 1.0, bias=20)
    if zap:                                      # electricity pulses running along the contact wire
        a, dirn, gain = zap
        for k in range(14):
            u = ((T * 0.9 * dirn + k / 14) % 1)
            x = cam.p[0] - 160 + u * 320
            if x > PX: continue
            P = V(x, WIRE_Y, TZ)
            if roll: P = roll(P)
            sc.sprite(P, lambda c_, sx, sy, s, a=a: (glow(c_, sx, sy, max(8, 1.6 * s), (1.0, 0.9, 0.3), 0.9 * a), ell(c_, sx, sy, max(2, 0.18 * s), fill=WHITE, line=None, a=a)), bias=25)
def portal(sc):
    x = PX; F = []; y0, y1, oz, oh = TY - 1.4, TY + 13, 6.4, TY + 8.0
    col = (0.74, 0.73, 0.7)
    F.append(Face([V(x, y0, -16), V(x, y0, -oz), V(x, y1, -oz), V(x, y1, -16)], col))
    F.append(Face([V(x, y0, oz), V(x, y0, 16), V(x, y1, 16), V(x, y1, oz)], col))
    arch = [V(x, oh - 2.5 + 2.5 * math.sin(math.pi * q / 10), -oz + 2 * oz * q / 10) for q in range(11)]
    F.append(Face([V(x, y1, -oz)] + arch + [V(x, y1, oz)], col))
    F.append(Face([V(x + 0.6, y0, -oz), V(x + 0.6, y0, oz)] + arch[::-1], (0.06, 0.06, 0.08), outline=False))
    F += box(x - 0.6, y1, -17, x + 0.6, y1 + 1.0, 17, CONC_D)
    for f in F:
        f.double = True; f.bias = 34 if f.col != (0.06, 0.06, 0.08) else 33
    sc.ground(F)

# ------------------------------------------------------------------ the train
PROF = [(-1.52, 0.5), (-1.68, 1.05), (-1.72, 1.45), (-1.72, 2.2), (-1.68, 2.95), (-1.5, 3.45), (-1.05, 3.8), (-0.35, 3.95),
        (0.35, 3.95), (1.05, 3.8), (1.5, 3.45), (1.68, 2.95), (1.72, 2.2), (1.72, 1.45), (1.68, 1.05), (1.52, 0.5)]
BODY = hx("#f7f8fa"); STRIPE = hx("#1f7ae0"); SKIRT = hx("#8a929c"); GLASS = hx("#1c2a3d"); ROOF = hx("#e7e9ec"); UNDER = hx("#3b3f46")
SEGCOL = [SKIRT, STRIPE, BODY, GLASS, BODY, ROOF, ROOF, ROOF, ROOF, ROOF, BODY, GLASS, BODY, STRIPE, SKIRT]
CL, GAP, NC = 25.0, 0.9, 8
def win_tex(n):
    def fn(c, S, f, depth):
        size = max(abs(S[0][0] - S[2][0]), abs(S[0][1] - S[2][1]))
        if size < 25: return
        c.set_source_rgba(*BODY, 1.0); c.set_line_width(max(1.5, size / n * 0.28))
        for k in range(n + 1):
            p0 = _bil(S, -0.1, k / n); p1 = _bil(S, 1.1, k / n); c.move_to(*p0); c.line_to(*p1)
        c.stroke()
    return fn
def _ring(x, sw=1.0, sh=1.0, pivot=1.0, zc=TZ, yoff=RT):
    out = []
    for z, y in PROF:
        yy = pivot + (y - pivot) * (sh if y > pivot else max(sh, 0.6 + 0.4 * sh))
        out.append(V(x, yoff + yy, zc + z * sw))
    return out
def _skin(rings, F, kw, glass_u=None, us=None, tex_n=0, ax=None):
    for i in range(len(rings) - 1):
        A, B = rings[i], rings[i + 1]
        for j in range(len(PROF) - 1):
            col = SEGCOL[j]
            if glass_u and us and glass_u[0] <= us[i] <= glass_u[1] and 5 <= j <= 9: col = GLASS
            tex = win_tex(tex_n) if (tex_n and col is GLASS and SEGCOL[j] is GLASS) else None
            f = Face([A[j], A[j + 1], B[j + 1], B[j]], col, tex=tex, spec=0.9 if col is not GLASS else 2.0, **kw)
            ctr = V(*(sum(p[k] for p in f.V) / 4 for k in range(3))); axc = V(ctr[0], RT + 2.0, ax)
            if dot(f.n, ctr - axc) < 0: f.V = f.V[::-1]; f.n = -f.n
            F.append(f)
        f = Face([A[-1], A[0], B[0], B[-1]], UNDER, **kw); F.append(f)
def clipx(F, xmax):
    out = []
    for f in F:
        xs = [p[0] for p in f.V]
        if min(xs) >= xmax: continue
        if max(xs) <= xmax: out.append(f); continue
        P = []; n = len(f.V)
        for i in range(n):
            a, b = f.V[i], f.V[(i + 1) % n]
            if a[0] <= xmax: P.append(a)
            if (a[0] <= xmax) != (b[0] <= xmax):
                t = (xmax - a[0]) / (b[0] - a[0]); P.append(a + (b - a) * t)
        if len(P) >= 3:
            g = Face(P, f.col, f.emis, f.double, None, f.alpha, f.outline, f.bias, f.spec); out.append(g)
    return out
def train(sc, xf, nose=15.0, alpha=1.0, roll=None, panto=True, motors=0.0, brake=0.0, T=0.0, ncars=NC, zc=TZ, shadow=True, clip=PX):
    F = []; kw = dict(alpha=alpha); L = []; S = []
    cam_ = sc.cam
    for k in range(ncars):
        xe = xf - k * (CL + GAP); xs_ = xe - CL                      # car spans [xs_, xe]
        if xe < cam_.p[0] - 900 or xs_ > cam_.p[0] + 900: continue
        front = k == 0; rear = k == ncars - 1
        b0 = xs_ + (nose if rear else 0); b1 = xe - (nose if front else 0)
        nseg = 4; rings = [_ring(b0 + (b1 - b0) * q / nseg, zc=zc) for q in range(nseg + 1)]
        _skin(rings, F, kw, tex_n=3, ax=zc)
        for sgn, base in ((1, b1) if front else (0, 0), (-1, b0) if rear else (0, 0)):
            if not sgn: continue
            us = [0, 0.1, 0.2, 0.3, 0.42, 0.54, 0.66, 0.77, 0.87, 0.94, 0.985]
            R = [_ring(base + sgn * u * nose, sw=(1 - u ** 2.0) ** 0.55, sh=(1 - u) ** 1.35, pivot=1.05, zc=zc) for u in us]
            _skin(R, F, kw, glass_u=(0.17, 0.36) if sgn > 0 else (0.17, 0.36), us=us, ax=zc)
            F.append(Face(R[-1][::-1] if sgn > 0 else R[-1], BODY, **kw))
            hx_ = base + sgn * 0.78 * nose                                # headlights / tail lights
            for zz in (-0.42, 0.42):
                col = (1, 1, 0.85) if sgn > 0 else (1, 0.15, 0.1)
                if brake > 0 and sgn < 0: col = (1, 0.1, 0.05)
                S.append((V(hx_, RT + 1.05, zc + zz), col))
        if not front: F.append(Face(rings[-1][::-1] if True else rings[-1], BODY, double=True, **kw))
        if not rear: F.append(Face(rings[0], BODY, double=True, **kw))
        if k < ncars - 1:                                                # gangway bellows
            F += box(xs_ - GAP - 0.05, RT + 0.8, zc - 1.25, xs_ + 0.05, RT + 3.5, zc + 1.25, (0.25, 0.26, 0.3), sides="tfk", alpha=alpha)
        for bx in (xs_ + 3.2, xe - 3.2):
            if (front and bx > b1) or (rear and bx < b0 + 2): bx = (b1 - 3.5) if front and bx > b1 else bx
            F += box(bx - 1.6, RT + 0.05, zc - 1.3, bx + 1.6, RT + 0.55, zc + 1.3, (0.2, 0.21, 0.24), sides="tfklr", alpha=max(alpha, 0.8))
            if motors > 0:
                F += box(bx - 1.0, RT + 0.12, zc - 0.7, bx + 1.0, RT + 0.62, zc + 0.7, (1.0, 0.55, 0.15), emis=0.85 * motors, sides="tfklr")
                S.append((V(bx, RT + 0.4, zc), "motor"))
        if panto and k in (2, 5):
            px = xs_ + CL * 0.62; ry = RT + 3.95
            F += box(px - 0.9, ry, zc - 0.5, px + 0.9, ry + 0.18, zc + 0.5, (0.3, 0.3, 0.33), alpha=alpha)
            top = WIRE_Y - 0.04 - RT + RT
            L.append(([V(px - 0.7, ry + 0.2, zc), V(px + 0.9, ry + 0.75, zc), V(px - 0.1, top, zc)], (0.18, 0.18, 0.2), 0.09))
            L.append(([V(px - 0.1, top, zc - 0.85), V(px - 0.1, top, zc + 0.85)], (0.12, 0.12, 0.14), 0.12))
            S.append((V(px - 0.1, top, zc), "panto"))
    if clip is not None:
        F = clipx(F, clip); S = [s for s in S if s[0][0] < clip]; L = [l for l in L if l[0][-1][0] < clip]
    if roll:
        F = xform(F, roll); S = [(roll(p), c_) for p, c_ in S]; L = [([roll(p) for p in pts], col, w) for pts, col, w in L]
    sc.faces(F)
    if shadow and alpha > 0.9: sc.cast([f for f in F if f.col in (ROOF,)], TY)
    for pts, col, w in L: sc.line3(pts, col, w, 1.0, bias=4)
    return S

def lights(sc, S, T, spark=0.0, motors=0.0):
    for P, kind in S:
        if kind == "panto":
            if spark > 0:
                fl = 0.6 + 0.4 * math.sin(T * 47 + P[0])
                sc.sprite(P, lambda c_, sx, sy, s, fl=fl: (glow(c_, sx, sy, max(10, 1.4 * s), (0.6, 0.8, 1.0), 0.9 * spark * fl), ell(c_, sx, sy, max(2, 0.12 * s), fill=WHITE, line=None)), bias=8)
        elif kind == "motor":
            if motors > 0:
                sc.sprite(P, lambda c_, sx, sy, s: glow(c_, sx, sy, max(12, 3.0 * s), (1.0, 0.6, 0.2), 0.7 * motors), bias=6)
        else:
            sc.sprite(P, lambda c_, sx, sy, s, col=kind: (glow(c_, sx, sy, max(6, 0.9 * s), col, 0.8), ell(c_, sx, sy, max(1.5, 0.14 * s), fill=lc(col, WHITE, 0.6), line=None)), bias=3)

# ------------------------------------------------------------------ per-line staging
def lt_of(nm, i, lt):
    k = IDX[nm]
    return lt if i == k else (TL[k][1] - TL[k][0] if i > k else 0.0)
def ramp(i, lt, a, b): return clamp((lt - F_(i, a)) / max(0.01, F_(i, b) - F_(i, a)))
GOLDEN = ("outro", "cta", "sub")

def state(nm, i, lt):
    s = dict(xf=None, nose=15.0, alpha=1.0, ballast=0.0, slab=1.0, roll=0.0, motors=0.0, spark=0.0, zap=None, weld=None,
             shake=0.0, brake=0.0, dim=0.0)
    D = TL[i][1] - TL[i][0]
    if nm == "hook": s["xf"] = -330 + 88 * lt
    elif nm == "straight": s["xf"] = -470 + 62 * lt
    elif nm == "viaduct": s["xf"] = RX - 120 + 62 * lt
    elif nm == "tunnel": s["xf"] = PX - 150 + 58 * lt
    elif nm == "gravel": s["xf"] = -40 + 45 * lt; s["ballast"] = 1.0
    elif nm == "slab":
        u = ramp(i, lt, 0.15, 0.7); s["ballast"] = 1.0 if u < 0.5 else 0.0; s["slab"] = 0.0 if u < 0.5 else ease((u - 0.5) * 2)
        s["xf"] = None
    elif nm == "weld":
        u = ramp(i, lt, 0.15, 0.5); s["weld"] = (60.0, 0.12 * (1 - ease(u)), u); s["xf"] = 60 - 260 + 70 * max(0, lt - F_(i, 0.55)) * 1.0 if lt > F_(i, 0.55) else None
        if s["xf"] is not None: s["xf"] = 60 - 30 + 70 * (lt - F_(i, 0.55))
    elif nm == "bank":
        s["roll"] = 0.16 * ease(ramp(i, lt, 0.25, 0.6)); s["xf"] = 120 + 22 * lt
    elif nm == "wires": s["zap"] = (1.0, 1, 1); s["xf"] = None
    elif nm == "panto": s["xf"] = -200 + 70 * lt; s["spark"] = 1.0
    elif nm == "motors": s["xf"] = -260 + 50 * lt; s["alpha"] = 1 - 0.72 * ease(ramp(i, lt, 0.1, 0.3)); s["motors"] = ease(ramp(i, lt, 0.25, 0.45))
    elif nm == "wheels": s["xf"] = -80 + 30 * lt; s["dim"] = 0.75
    elif nm == "boom": s["xf"] = None; s["dim"] = 0.8
    elif nm == "beak": s["xf"] = 32 + 3 * lt; s["nose"] = lerp(5.0, 15.0, ease(ramp(i, lt, 0.05, 0.45)))
    elif nm == "bird": s["xf"] = None; s["dim"] = 0.82
    elif nm == "brake":
        v0 = 70; tt = min(lt, 7.0); s["xf"] = -250 + v0 * tt - 4.5 * tt * tt; s["brake"] = 1.0; s["zap"] = (1.0, -1, 1); s["spark"] = 1.0
    elif nm == "quake":
        tq = F_(i, 0.3); s["shake"] = clamp((lt - tq) / 0.3) * clamp(1 - (lt - tq - 2.6) / 1.2) if lt > tq else 0.0
        tt = lt; v0 = 60; ts = F_(i, 0.45)
        s["xf"] = -150 + (v0 * tt if tt < ts else v0 * ts + v0 * (tt - ts) - 6.0 * (tt - ts) ** 2 if tt - ts < v0 / 12 else v0 * ts + v0 * v0 / 24)
        s["brake"] = 1.0 if lt > ts else 0.0
    elif nm in GOLDEN: s["xf"] = -300 + 18 * (TL[i][0] - TL[IDX["outro"]][0] + lt)
    return s

def cams(nm, i, lt, s):
    xf = s["xf"] if s["xf"] is not None else 0.0
    D = TL[i][1] - TL[i][0]; u = clamp(lt / max(1.0, D))
    if nm == "hook": return (V(-36, TY + 2.2, TZ), 0.95 - 0.12 * u, 0.06, 30)
    if nm == "straight": return (V(-60 + 40 * u, TY, TZ), math.pi / 2, 0.30, 230)
    if nm == "viaduct": return (V(RX + 15, TY - 2, 0), 0.32 + 0.1 * u, 0.1, 150)
    if nm == "tunnel": return (V(PX - 30, TY + 8, 0), -0.75 + 0.15 * u, 0.12, 110)
    if nm == "gravel": return (V(38, TY + 1.0, TZ), 0.55, 0.16, 15)
    if nm == "slab": return (V(38, TY + 0.3, TZ), 0.55 - 0.2 * u, 0.38, 11)
    if nm == "weld":
        k = ease(ramp(i, lt, 0.5, 0.8))
        return (V(60, RT, TZ - 0.72), 0.35 + 0.25 * k, 0.28 + 0.05 * k, lerp(1.6, 16, k))
    if nm == "bank": return (V(xf - 6, TY + 2.4, TZ), math.pi / 2 - 0.12, 0.10, 34)
    if nm == "wires": return (V(70 + 10 * u, WIRE_Y - 0.5, TZ), 1.05, -0.2, 16)
    if nm == "panto": px = xf - 2 * (CL + GAP) - CL + CL * 0.62; return (V(px, TY + 5.2, TZ), 0.65 - 0.2 * u, 0.32, 13)
    if nm == "motors": return (V(xf - 1.5 * (CL + GAP), RT + 1.6, TZ), 0.18, 0.12, 52)
    if nm == "wheels": return (V(xf - 28, RT + 0.8, TZ), 0.4, 0.1, 9)
    if nm == "boom": return (V(PX - 60, TY + 10, 0), -0.4, 0.15, 120)
    if nm == "beak": return (V(xf - 6.5, RT + 1.8, TZ), 0.12 + 0.1 * u, 0.08, 15)
    if nm == "bird": return (V(30, TY + 4, 0), 0.4, 0.1, 60)
    if nm == "brake": return (V(xf - 40, RT + 3, TZ), 0.5, 0.25, 40)
    if nm == "quake": return (V(xf - 80, TY, 0), 0.45, 0.28, 160)
    if nm in GOLDEN: return (V(xf - 60, TY + 2, 0), 0.75 - 0.25 * u, 0.12 + 0.1 * u, 110)
    return (V(0, TY, 0), 0.5, 0.2, 80)

# ------------------------------------------------------------------ 2D overlays
def stepper(c, n, txt, lt):
    p = prog(lt, 0.05, 0.35)
    if p <= 0: return
    label(c, f"STEP {n}", VW / 2, 215, 44, col=WHITE, bg=RED, pop=p)
    title(c, txt, VW / 2, 330, 84 if len(txt) < 14 else 70, WHITE, pop=prog(lt, 0.2, 0.35))
def check(c, x, y, s, good, a=1.0):
    ell(c, x, y, s, fill=GREEN if good else RED, lw=max(3, s * 0.09), a=a)
    c.set_source_rgba(*WHITE, a); c.set_line_width(s * 0.22); c.set_line_cap(cairo.LINE_CAP_ROUND)
    if good: c.move_to(x - s * 0.45, y); c.line_to(x - s * 0.1, y + s * 0.38); c.line_to(x + s * 0.5, y - s * 0.38)
    else: c.move_to(x - s * 0.4, y - s * 0.4); c.line_to(x + s * 0.4, y + s * 0.4); c.move_to(x + s * 0.4, y - s * 0.4); c.line_to(x - s * 0.4, y + s * 0.4)
    c.stroke()
def bolt(c, x, y, s, a=1.0):
    poly(c, [(x + s * 0.15, y - s), (x - s * 0.45, y + s * 0.1), (x - s * 0.02, y + s * 0.1), (x - s * 0.2, y + s), (x + s * 0.45, y - s * 0.15), (x + s * 0.02, y - s * 0.15)], fill=GOLD, lw=max(3, s * 0.08), a=a)
def panel(c, x, y, w, h, a=1.0):
    rrect(c, x + 8, y + 12, w, h, 44, fill=(0, 0, 0), line=None, a=0.3 * a)
    rrect(c, x, y, w, h, 44, fill=CREAM, lw=8, a=a)
def pt(P):
    p = cam.proj(P); return (p[0], p[1]) if p else None
def speedo(c, lt, T):
    p = prog(lt, 0.3, 0.4)
    if p <= 0: return
    v = int(320 * ease(clamp((lt - 0.4) / 2.6)))
    c.save(); c.translate(VW / 2, 640); k = pop_k(p); c.scale(k, k)
    rrect(c, -300, -120, 600, 240, 60, fill=(0.06, 0.08, 0.14), line=GOLD, lw=8, a=0.9)
    text(c, f"{v}", -40, -10, 150, GOLD, font=FONT_T, bold=False, stroke=OUT, sw=10)
    text(c, "km/h", 190, 30, 58, WHITE, font=FONT_T, bold=False)
    c.restore()
def cyclist(c, x, y, s, ang, T):
    c.save(); c.translate(x, y); c.scale(s, s)
    ell(c, 0, 0, 170, fill=hx("#dff3ff"), lw=6)
    c.save(); c.rotate(ang)
    c.set_source_rgb(*OUT); c.set_line_width(10)
    c.move_to(-70, 70); c.line_to(70, 70); c.stroke()
    ell(c, 0, 70, 12, fill=OUT, line=None)
    rrect(c, -14, -90, 28, 150, 12, fill=hx("#e63946"), lw=4)
    ell(c, 0, -110, 30, fill=hx("#f1c27d"), lw=4); poly(c, [(-34, -118), (0, -150), (34, -118)], fill=hx("#ffd166"), lw=4)
    c.restore()
    c.set_source_rgba(*OUT, 0.5); c.set_line_width(5); c.set_dash([14, 10]); c.move_to(0, 70); c.line_to(0, -150); c.stroke(); c.set_dash([])
    c.restore()
def wheel_diagram(c, lt, i, T):
    a = prog(lt, 0.1, 0.4); panel(c, 90, 520, VW - 180, 820, a)
    if a < 1: return
    sh = 60 * ease(ramp(i, lt, 0.45, 0.6))
    cx, ya = VW / 2 + sh, 900
    text(c, "STRAIGHT" if sh < 30 else "ON A CURVE", VW / 2, 590, 60, OUT, font=FONT_T, bold=False)
    # rails
    for rx in (VW / 2 - 300, VW / 2 + 300): rrect(c, rx - 30, 1120, 60, 120, 6, fill=hx("#8d99ae"), lw=4); rrect(c, rx - 60, 1220, 120, 30, 6, fill=hx("#6c757d"), lw=4)
    # wheelset: axle + two cones (flange inside)
    rrect(c, cx - 330, ya - 18, 660, 36, 14, fill=hx("#6c757d"), lw=4)
    for sgn in (-1, 1):
        xi, xo = cx + sgn * 230, cx + sgn * 360            # inner (flange side) and outer edge
        Ri, Ro = 230, 200
        poly(c, [(xi, ya - Ri), (xo, ya - Ro), (xo, ya + Ro), (xi, ya + Ri)], fill=hx("#adb5bd"), lw=5)
        poly(c, [(xi - sgn * 18, ya - Ri - 26), (xi, ya - Ri - 26), (xi, ya + Ri + 26), (xi - sgn * 18, ya + Ri + 26)], fill=hx("#868e96"), lw=4)
        rx = VW / 2 + sgn * 300; u = (rx - xi) / (xo - xi); R = Ri + (Ro - Ri) * u
        big = (sgn == 1 and sh > 30); small = (sgn == -1 and sh > 30)
        col = GREEN if big else RED if small else GOLD
        c.set_source_rgba(*col, 1); c.set_line_width(10); c.move_to(rx, ya); c.line_to(rx, ya + R); c.stroke()
        ell(c, rx, ya + R, 16, fill=col, lw=4)
        if sh > 30: label(c, "BIG CIRCLE" if big else "SMALL CIRCLE", rx, ya - 300, 40, col=WHITE, bg=col, pop=prog(lt, F_(i, 0.6), 0.3))
    if sh > 30:
        p = prog(lt, F_(i, 0.72), 0.35)
        if p > 0: label(c, "THE TRAIN STEERS ITSELF!", VW / 2, 1290, 48, col=OUT, bg=GOLD, pop=p)
def boom_diagram(c, lt, i, T):
    a = prog(lt, 0.1, 0.4); panel(c, 60, 470, VW - 120, 900, a)
    if a < 1: return
    text(c, "OLD BLUNT NOSE", VW / 2, 545, 56, OUT, font=FONT_T, bold=False)
    ty = 1000
    poly(c, [(250, 1300), (540, 640), (830, 1300)], fill=hx("#8d6e63"), lw=6)
    poly(c, [(420, 1300), (600, 820), (760, 1300)], fill=hx("#6d9b5a"), line=None, a=0.4)
    rrect(c, 110, 1300, VW - 220, 20, 6, fill=hx("#6d9b5a"), lw=4)
    rrect(c, 330, ty - 60, 420, 120, 10, fill=(0.1, 0.1, 0.12), lw=4)
    u = ramp(i, lt, 0.2, 0.62); tx = lerp(-60, 420, ease(u))
    c.save(); c.rectangle(90, 400, VW - 180, 1100); c.clip()
    rrect(c, tx - 330, ty - 50, 330, 100, 16, fill=WHITE, lw=5); rrect(c, tx - 320, ty - 15, 310, 18, 4, fill=STRIPE, line=None)
    rrect(c, tx - 40, ty - 40, 34, 34, 6, fill=GLASS, line=None)
    c.restore()
    if tx > 330:                                             # pressure wave racing ahead
        w = clamp((lt - F_(i, 0.45)) / F_(i, 0.25))
        for k in range(4):
            xw = lerp(tx + 20 + k * 30, 780 + k * 30, w)
            c.set_source_rgba(*RED, 0.9 - k * 0.2); c.set_line_width(8); c.arc(xw, ty, 40 + k * 8, -0.9, 0.9); c.stroke()
        if w > 0.95:
            q = prog(lt, F_(i, 0.72), 0.3); k_ = pop_k(q)
            if k_ > 0:
                c.save(); c.translate(880, ty); c.scale(k_, k_)
                star = [((95 if j % 2 == 0 else 50) * math.cos(j * math.pi / 8), (95 if j % 2 == 0 else 50) * math.sin(j * math.pi / 8)) for j in range(16)]
                poly(c, star, fill=GOLD, lw=6); c.restore()
                title(c, "BOOM!", 860, ty - 170, 96, RED, pop=q)
    text(c, "air pushed like a piston", VW / 2, 1430 - 60, 40, (0.35, 0.35, 0.42))
def kingfisher(c, x, y, s, ang):
    c.save(); c.translate(x, y); c.rotate(ang); c.scale(s, s)
    ell(c, -30, 0, 70, 40, fill=hx("#1e88e5"), lw=5)
    ell(c, -20, 18, 50, 22, fill=hx("#ff8f00"), line=None)
    ell(c, 40, -8, 38, fill=hx("#1e88e5"), lw=5)
    poly(c, [(70, -18), (175, -4), (70, 8)], fill=OUT, lw=3)
    ell(c, 48, -16, 7, fill=WHITE, line=None); ell(c, 50, -16, 3.5, fill=OUT, line=None)
    poly(c, [(-60, -20), (-130, -40), (-120, 0)], fill=hx("#1565c0"), lw=4)
    poly(c, [(-20, -30), (-80, -90), (-10, -40)], fill=hx("#1565c0"), lw=4)
    c.restore()
def bird_diagram(c, lt, i, T):
    a = prog(lt, 0.1, 0.4); panel(c, 60, 450, VW - 120, 980, a)
    if a < 1: return
    title(c, "KINGFISHER", VW / 2, 535, 70, hx("#1e88e5"), pop=prog(lt, 0.15, 0.3))
    wy = 900
    rrect(c, 110, wy, VW - 220, 130, 10, fill=hx("#4cc9f0"), line=None, a=0.7)
    u = ramp(i, lt, 0.1, 0.4); bx = lerp(380, 560, u); by = lerp(620, wy + 40, ease(u))
    c.save(); c.rectangle(90, 400, VW - 180, wy - 400 + (40 if u < 1 else 0)); c.clip(); kingfisher(c, bx, by, 1.1, 1.1); c.restore()
    if u >= 1:
        for k in range(3):
            r_ = 30 + ((lt * 60 + k * 30) % 90); ell(c, 560, wy + 6, r_ * 1.6, r_ * 0.25, fill=None, line=WHITE, lw=3, a=1 - r_ / 120)
        label(c, "NO SPLASH!", 560, wy - 110, 40, col=WHITE, bg=GREEN, pop=prog(lt, F_(i, 0.3), 0.3))
    p = prog(lt, F_(i, 0.45), 0.4)
    if p > 0:
        c.save(); c.translate(VW / 2 - 40, 1230); k_ = pop_k(p); c.scale(k_, k_)
        poly(c, [(-380, 60), (-380, -60), (0, -60), (120, -30), (400, 40), (380, 60)], fill=WHITE, lw=6)
        rrect(c, -380, 10, 760, 16, 4, fill=STRIPE, line=None)
        poly(c, [(10, -50), (110, -28), (90, -12), (0, -30)], fill=GLASS, line=None)
        c.set_source_rgba(*hx("#1e88e5"), 0.9); c.set_line_width(6); c.set_dash([16, 10])
        c.move_to(0, -64); c.line_to(410, 40); c.stroke(); c.set_dash([]); c.restore()
        label(c, "QUIETER + FASTER", VW / 2, 1360, 44, col=OUT, bg=GOLD, pop=prog(lt, F_(i, 0.7), 0.3))
def seismo(c, lt, i, T, s):
    a = prog(lt, 0.0, 0.3)
    rrect(c, 90, 420, VW - 180, 260, 30, fill=(0.06, 0.08, 0.14), line=GOLD, lw=6, a=0.92 * a)
    text(c, "SENSOR", 140, 465, 34, GOLD, font=FONT_T, anchor="l", bold=False, a=a)
    c.set_source_rgba(*GREEN, a); c.set_line_width(4); c.move_to(110, 590)
    for k in range(200):
        x = 110 + k * (VW - 220) / 200; tt = lt - (200 - k) * 0.02
        amp = 6 + (110 * clamp((tt - F_(i, 0.3)) / 0.3) * clamp(1 - (tt - F_(i, 0.3) - 2.6) / 1.4) if tt > F_(i, 0.3) else 0)
        c.line_to(x, 590 + amp * math.sin(tt * 37 + k * 0.9) * (0.6 + 0.4 * math.sin(k * 0.37)))
    c.stroke()

def overlays(c, T, i, lt, nm, s):
    words = META[i]["words"]
    def at(k): return words[min(k, len(words) - 1)][1]
    if s["dim"] > 0: shade(c, (0.05, 0.07, 0.12), s["dim"] * prog(lt, 0.0, 0.4) if nm not in ("bird",) or True else 0)
    STEPS = {"straight": (1, "STRAIGHT TRACK"), "viaduct": (2, "VIADUCTS"), "tunnel": (3, "TUNNELS"), "gravel": (4, "NO LOOSE STONES"), "slab": (4, "CONCRETE SLAB"),
             "weld": (5, "WELDED RAILS"), "bank": (6, "TILTED CURVES"), "wires": (7, "POWER WIRES"), "panto": (8, "PANTOGRAPH"), "motors": (9, "MOTORS EVERYWHERE"),
             "wheels": (10, "CONE WHEELS"), "boom": (11, "THE NOSE"), "beak": (11, "THE NOSE"), "bird": (11, "THE NOSE"), "brake": (12, "SMART BRAKES"), "quake": (13, "QUAKE ALARM")}
    if nm in STEPS: stepper(c, STEPS[nm][0], STEPS[nm][1], lt if nm not in ("slab", "beak", "bird") else 1.0)
    if nm == "hook":
        p = prog(lt, at(9), 0.4)
        title(c, "HOW TO BUILD A", VW / 2, 230, 74, WHITE, pop=prog(lt, 0.0, 0.4) if lt < at(9) else 1)
        title(c, "BULLET TRAIN", VW / 2, 340, 118, GOLD, pop=prog(lt, 0.15, 0.4))
        speedo(c, lt, T)
    elif nm == "straight":
        pts = [pt(V(x, RT, TZ)) for x in range(-560, int(PX), 20)]; pts = [p for p in pts if p]
        if len(pts) > 2:
            g = prog(lt, at(6), 0.5); c.set_line_cap(cairo.LINE_CAP_ROUND)
            if g > 0:
                c.set_source_rgba(*GREEN, 0.85 * g); c.set_line_width(14); c.move_to(*pts[0])
                for p in pts[1:]: c.line_to(*p)
                c.stroke()
            r_ = prog(lt, at(10), 0.4)
            if r_ > 0:
                p0 = pts[len(pts) // 2]
                c.set_source_rgba(*RED, r_); c.set_line_width(12); c.set_dash([26, 18]); c.move_to(*p0)
                c.curve_to(p0[0] + 260, p0[1] - 60, p0[0] + 420, p0[1] + 160, p0[0] + 200, p0[1] + 380); c.stroke(); c.set_dash([])
                check(c, p0[0] + 260, p0[1] + 260, 60 * pop_k(r_), False)
        if lt > at(6): check(c, VW / 2, 1180, 70 * pop_k(prog(lt, at(6), 0.3)), True)
    elif nm == "viaduct":
        p = prog(lt, at(13), 0.4)
        if p > 0: label(c, "VIADUCT", VW / 2, 1240, 66, col=WHITE, bg=BLUE, pop=p)
    elif nm == "tunnel":
        q = pt(V(PX, TY + 10, 0))
        if q and lt > at(8): label(c, "TUNNEL", q[0], q[1] - 150, 66, col=WHITE, bg=BLUE, pop=prog(lt, at(8), 0.4))
    elif nm == "gravel":
        p = prog(lt, at(9), 0.35)
        if p > 0: check(c, VW / 2, 1150, 70 * pop_k(p), False); label(c, "FLYING STONES!", VW / 2, 1280, 52, col=WHITE, bg=RED, pop=p)
    elif nm == "slab":
        p = prog(lt, F_(i, 0.6), 0.35)
        if p > 0: check(c, VW / 2, 1150, 70 * pop_k(p), True); label(c, "SOLID CONCRETE", VW / 2, 1280, 52, col=WHITE, bg=GREEN, pop=p)
    elif nm == "weld":
        u = s["weld"][2]
        if 0.02 < u < 1:
            q = pt(V(60, RT, TZ - 0.72))
            if q:
                for k in range(16):
                    r = random.Random(int(T * 30) * 31 + k); ang = r.uniform(-3.0, -0.1); d = r.uniform(30, 200)
                    c.set_source_rgba(1, lerp(0.6, 1, r.random()), 0.3, 1); c.set_line_width(4)
                    c.move_to(q[0], q[1]); c.line_to(q[0] + d * math.cos(ang), q[1] + d * math.sin(ang)); c.stroke()
                glow(c, q[0], q[1], 180, (1.0, 0.85, 0.4), 0.95)
        p = prog(lt, at(9), 0.35)
        if p > 0: label(c, "NO GAPS", VW / 2, 1240, 60, col=WHITE, bg=GREEN, pop=p)
    elif nm == "bank":
        p = prog(lt, at(9), 0.4)
        if p > 0: cyclist(c, VW - 230, 600, 0.75 * pop_k(p), -s["roll"] * 2.6, T)
        p = prog(lt, F_(i, 0.4), 0.4)
        if p > 0: label(c, "TILT", 230, 600, 60, col=OUT, bg=GOLD, pop=p)
    elif nm == "wires":
        p = prog(lt, at(6), 0.35)
        if p > 0:
            c.save(); c.translate(VW / 2, 1180); k = pop_k(p); c.scale(k, k)
            rrect(c, -370, -90, 740, 180, 50, fill=(0.06, 0.08, 0.14), line=GOLD, lw=8, a=0.92)
            bolt(c, -280, 0, 70); text(c, "25,000 VOLTS", 50, 0, 80, GOLD, font=FONT_T, bold=False); c.restore()
    elif nm == "panto":
        p = prog(lt, at(5), 0.35)
        if p > 0: label(c, "PANTOGRAPH", VW / 2, 1220, 62, col=WHITE, bg=BLUE, pop=p); arrow2d(c, VW / 2, 1080, 90 * pop_k(p), GOLD, -math.pi / 2)
    elif nm == "motors":
        for k in range(3):
            p = prog(lt, F_(i, 0.35) + k * 0.25, 0.3)
            q = pt(V(s["xf"] - k * (CL + GAP) - 3.2, RT + 0.4, TZ))
            if q and p > 0: label(c, "MOTOR", q[0], q[1] + 120, 38, col=OUT, bg=GOLD, pop=p)
        p = prog(lt, at(13), 0.35)
        if p > 0:
            for k in range(3): arrow2d(c, VW / 2 - 200 + k * 200 + 40 * math.sin(T * 6 + k), 1250, 110 * pop_k(p), GREEN, 0)
    elif nm == "wheels": wheel_diagram(c, lt, i, T)
    elif nm == "boom": boom_diagram(c, lt, i, T)
    elif nm == "beak":
        p = prog(lt, 0.3, 0.3)
        if p > 0: title(c, "WHOA!", VW / 2, 1150, 110, GOLD, pop=p)
    elif nm == "bird": bird_diagram(c, lt, i, T)
    elif nm == "brake":
        p = prog(lt, at(6), 0.35)
        if p > 0: label(c, "POWER GOES BACK", VW / 2, 1200, 56, col=WHITE, bg=GREEN, pop=p); bolt(c, VW / 2, 1060, 60 * pop_k(p))
    elif nm == "quake":
        seismo(c, lt, i, T, s)
        if s["shake"] > 0.2 and int(T * 4) % 2 == 0: label(c, "EARTHQUAKE!", VW / 2, 800, 64, col=WHITE, bg=RED)
        p = prog(lt, F_(i, 0.5), 0.3)
        if p > 0: label(c, "ALL TRAINS STOP", VW / 2, 1240, 54, col=WHITE, bg=RED, pop=p)
    elif nm == "outro":
        title(c, "BULLET TRAIN", VW / 2, 250, 110, GOLD, pop=prog(lt, 0.0, 0.4))
        items = [("STRAIGHT TRACK", 0), ("SMOOTH RAILS", 2), ("ELECTRIC POWER", 4), ("A BIRD'S BEAK", 7)]
        for k, (t_, w) in enumerate(items):
            p = prog(lt, at(w), 0.3)
            if p <= 0: continue
            y = 440 + k * 110; check(c, 200, y, 36 * pop_k(p), True); text(c, t_, 260, y, 58, WHITE, font=FONT_T, anchor="l", bold=False, stroke=OUT, sw=9, a=p)
    elif nm == "cta": cta_vertical(c, T, lt, words)
    elif nm == "sub":
        title(c, "SEE YOU IN", VW / 2, 330, 90, WHITE, pop=prog(lt, 0.0, 0.4)); title(c, "THE NEXT BUILD!", VW / 2, 450, 96, GOLD, pop=prog(lt, 0.2, 0.4))
        like_sub(c, VW / 2, 860, prog(lt, at(0), 0.35), prog(lt, at(2), 0.35), T)
    if nm not in ("cta",): subtitles(c, T, i, lt, y=SUB_Y, size=54)

def cta_vertical(c, T, lt, words):
    def at(k): return words[min(k, len(words) - 1)][1]
    shade(c, (0.03, 0.04, 0.08), 0.5 * prog(lt, 0.0, 0.5))
    title(c, "WHAT'S NEXT?", VW / 2, 230, 110, GOLD, pop=prog(lt, 0.1, 0.45))
    for k, (nm, sub, w, y) in enumerate((("MARS BASE", "life on another planet", 7, 690), ("GIANT DAM", "power from water", 15, 1290))):
        p = prog(lt, at(w) - 0.25, 0.4)
        if p <= 0: continue
        kk = pop_k(p); c.save(); c.translate(VW / 2, y); c.scale(kk, kk); c.rotate(0.02 * math.sin(T * 2 + k))
        rrect(c, -420 + 8, -250 + 12, 840, 500, 40, fill=(0, 0, 0), line=None, a=0.3)
        rrect(c, -420, -250, 840, 500, 40, fill=CREAM, lw=8)
        ICONS[nm](c, -150, -10, 0.78, T)
        label(c, "AB"[k], -340, -175, 70, col=WHITE, bg=RED if k == 0 else BLUE)
        text(c, nm.split()[0], 230, -40, 76, OUT, font=FONT_T, bold=False); text(c, nm.split()[1], 230, 45, 76, OUT, font=FONT_T, bold=False)
        text(c, sub, 230, 125, 30, (0.35, 0.35, 0.42), font=FONT_S)
        c.restore()
    p = prog(lt, at(9), 0.3)
    if p > 0: title(c, "OR", VW / 2, 990, 100, WHITE, pop=p)
    p = prog(lt, at(18), 0.35)
    if p > 0: label(c, "TELL ME IN THE COMMENTS!", VW / 2, 1640, 50, col=WHITE, bg=RED, pop=p)

# ------------------------------------------------------------------ frame
def stones(sc, s, T, lt):
    if s["xf"] is None: return
    r = random.Random(3)
    for k in range(70):
        x0 = r.uniform(-20, 120); t0 = (x0 + 40) / 45.0 + r.uniform(0.05, 0.3)      # when the nose passes
        dt = lt - t0
        if dt < 0 or dt > 2.0: continue
        vx, vy, vz = r.uniform(4, 14), r.uniform(4, 9), r.uniform(-3, 6)
        P = V(x0 + vx * dt, TY + 0.4 + vy * dt - 4.9 * dt * dt, TZ + r.uniform(-1.6, 1.6) + vz * dt)
        if P[1] < TY: continue
        sz = r.uniform(0.06, 0.13)
        sc.sprite(P, lambda c_, sx, sy, sp, sz=sz: ell(c_, sx, sy, max(2, sz * sp), max(1.6, sz * sp * 0.8), fill=(0.5, 0.48, 0.45), lw=1.5), bias=10)

def frame(c, f):
    T = f / FPS; i = line_at(T); nm = ORDER[i]; lt = T - TL[i][0]
    s = state(nm, i, lt)
    t, yaw, pitch, dist = cams(nm, i, lt, s)
    if s["shake"] > 0:
        a = s["shake"] * 0.9; t = t + V(a * math.sin(T * 53), a * 0.6 * math.sin(T * 61 + 1), a * math.sin(T * 47 + 2))
    cam.orbit(t, yaw, pitch, dist)
    gold = 1.0 if nm in GOLDEN else 0.0
    top = lc((0.22, 0.45, 0.85), (0.25, 0.25, 0.5), gold); mid = lc((0.52, 0.72, 0.94), (0.9, 0.55, 0.42), gold); hor = lc((0.86, 0.91, 0.95), (1.0, 0.74, 0.48), gold)
    sun = lc((-0.5, 0.62, 0.6), (0.9, 0.22, 0.3), gold)
    sky(c, cam, top, mid, hor, sun_dir=sun, sun_col=lc((1, 0.95, 0.8), (1, 0.62, 0.32), gold))
    mountains(c, cam, hor); clouds(c, cam, T, a=0.85)
    sc = Scene(cam, light=sun, amb=0.5, fog=hor, fog_d=0.0011, sun=lc((1.0, 0.97, 0.9), (1.0, 0.72, 0.5), gold), shadow_a=0.28)
    sc.ground(terrain_faces()); trees(sc, cam); houses(sc); portal(sc)
    roll = None
    if s["roll"]:
        ra = s["roll"]; ca, sa = math.cos(ra), math.sin(ra)
        def roll(p, ca=ca, sa=sa):
            y, z = p[1] - TY, p[2] - TZ; return V(p[0], TY + y * ca - z * sa, TZ + y * sa + z * ca)
    deck(sc, cam, ballast=s["ballast"], slab_rise=s["slab"], roll=roll, weld=s["weld"][:2] if s["weld"] else None)
    masts(sc, cam, roll=roll, zap=s["zap"], T=T)
    S = []
    if s["xf"] is not None:
        S = train(sc, s["xf"], nose=s["nose"], alpha=s["alpha"], roll=roll, motors=s["motors"], brake=s["brake"], T=T)
        lights(sc, S, T, spark=s["spark"], motors=s["motors"])
    if nm == "gravel": stones(sc, s, T, lt)
    sc.render(c)
    if gold: sun_rays(c, cam, sun, 0.8, T)
    if nm in ("hook", "panto", "brake") and s["xf"] is not None:          # speed streaks
        r = random.Random(int(T * 12)); c.set_line_width(3)
        for k in range(26):
            y = r.uniform(300, VH - 300); x = r.uniform(0, VW); L = r.uniform(80, 260)
            c.move_to(x, y); c.line_to(x - L, y)
        c.set_source_rgba(1, 1, 1, 0.18); c.stroke()
    vignette(c, 0.3)
    overlays(c, T, i, lt, nm, s)

if __name__ == "__main__":
    main(frame)
