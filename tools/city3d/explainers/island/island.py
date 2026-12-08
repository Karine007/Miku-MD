"""How to Build an Island in the Sea - vertical 3D explainer (1080x1920).   AUDIO=<dir> python3 island.py stills all 0.6 | render"""
import os, sys
os.environ.setdefault("ENGINE_SIZE", "1080x1920")
HERE = os.path.dirname(os.path.abspath(__file__)); EXPL = os.path.dirname(HERE); ROOT = os.path.dirname(EXPL)
sys.path.insert(0, ROOT); sys.path.insert(0, EXPL); sys.path.insert(0, HERE)
from engine import *
from engine import _bil
from world import sky, mountains, clouds, vignette, sun_rays
from cta import like_sub
from common2d import stepper, check, bolt, panel, cta_vertical, widx, wat, sea_chart
from script import LINES
AUDIO = os.environ.get("AUDIO", "/tmp/claude-0/s/512809031977/scratchpad/island/audio")

NAMES = [l[2] for l in LINES]
PAD = {i: 0.45 for i in range(len(LINES))}
for nm in ("hook", "layers", "soft", "build", "wow", "outro", "cta"): PAD[NAMES.index(nm)] = 0.8
PAD[len(LINES) - 1] = 2.5
META, TL, TOTAL, ORDER = setup(LINES, os.path.join(AUDIO, "lines.json"), PAD, start=0.4)
IDX = {n: k for k, n in enumerate(ORDER)}
cam = Cam(fov=60)
SUB_Y = VH - 560

# ------------------------------------------------------------------ palette
SEA = hx("#1f8fb8"); SEA_D = hx("#13668f"); SHALLOW = hx("#5cc8d6"); BED = hx("#3b6f73"); SAND = hx("#e9cf94"); SAND_W = hx("#c9a86a")
ROCK = (0.55, 0.55, 0.56); CONC = (0.82, 0.81, 0.78); ASPH = (0.3, 0.31, 0.34); STEEL = (0.86, 0.87, 0.9)
HULL = hx("#c0392b"); DECK = hx("#f1f3f5"); YEL = hx("#ffc300")

# ------------------------------------------------------------------ island shape (super-ellipse)
A0, B0, NS = 250.0, 135.0, 64
def se(A, B, t):
    c_, s_ = math.cos(t), math.sin(t)
    return (A * math.copysign(abs(c_) ** 0.62, c_), B * math.copysign(abs(s_) ** 0.62, s_))
def P(t, d, y, k=1.0):
    x, z = se(A0 * k + d, B0 * k + d, t); return V(x, y, z)
TS = [TAU * k / NS for k in range(NS + 1)]
RINGS = [0.0, 0.3, 0.55, 0.78, 1.0]
WALL_TOP = 6.0; BED_Y = -14.0

def orient(f, up=True, ref=None):
    ctr = V(*(sum(p[k] for p in f.V) / len(f.V) for k in range(3)))
    if ref is not None:
        if dot(f.n, ref - ctr) < 0: f.V = f.V[::-1]; f.n = -f.n
    elif (f.n[1] < 0) if up else (f.n[1] > 0): f.V = f.V[::-1]; f.n = -f.n
    return f

# ------------------------------------------------------------------ textures
def dots_tex(seed, n, col, a=0.5, rmax=60):
    def fn(c, S, f, depth):
        size = max(abs(S[0][0] - S[2][0]), abs(S[0][1] - S[2][1]))
        if size < 12: return
        r = random.Random(seed); rad = min(4.0, max(0.8, size / rmax))
        c.set_source_rgba(*col, a)
        for k in range(int(min(n, size * 0.8))):
            x, y = _bil(S, r.random(), r.random()); c.arc(x, y, rad * r.uniform(0.6, 1.3), 0, TAU); c.fill()
    return fn
def stripe_tex(n, col, a=0.3, lw=0.06):
    def fn(c, S, f, depth):
        size = max(abs(S[0][0] - S[2][0]), abs(S[0][1] - S[2][1]))
        if size < 14: return
        c.set_source_rgba(*col, a); c.set_line_width(max(0.8, size / n * lw * 4))
        for j in range(1, n):
            c.move_to(*_bil(S, 0, j / n)); c.line_to(*_bil(S, 1, j / n))
        c.stroke()
    return fn
def win_tex(nu, nv, col=(0.2, 0.35, 0.55), a=0.55, lit=0.0):
    def fn(c, S, f, depth):
        size = max(abs(S[0][0] - S[2][0]), abs(S[0][1] - S[2][1]))
        if size < 10: return
        r = random.Random(nu * 31 + nv)
        for j in range(nu):
            for k in range(nv):
                q = [_bil(S, (j + 0.2) / nu, (k + 0.25) / nv), _bil(S, (j + 0.8) / nu, (k + 0.25) / nv), _bil(S, (j + 0.8) / nu, (k + 0.7) / nv), _bil(S, (j + 0.2) / nu, (k + 0.7) / nv)]
                on = lit > 0 and r.random() < 0.6
                c.set_source_rgba(*((1, 0.85, 0.5) if on else col), a if not on else 0.5 + 0.4 * lit)
                c.move_to(*q[0]); [c.line_to(*p) for p in q[1:]]; c.close_path(); c.fill()
    return fn

# ------------------------------------------------------------------ sea, seabed, coast (static, cached)
_G = {}
def sea_static():
    if _G: return _G
    G0, G1 = [], []
    for i in range(-12, 12):
        for j in range(-12, 12):
            x0, z0 = i * 60.0, j * 60.0
            G0.append(Face([V(x0, BED_Y, z0), V(x0, BED_Y, z0 + 60), V(x0 + 60, BED_Y, z0 + 60), V(x0 + 60, BED_Y, z0)], jitter(BED, i * 13 + j * 7, 0.05), outline=False, bias=0))
            G1.append(Face([V(x0, 0, z0), V(x0, 0, z0 + 60), V(x0 + 60, 0, z0 + 60), V(x0 + 60, 0, z0)], jitter(SEA, i * 37 + j, 0.025), outline=False, alpha=0.82, bias=1000, spec=0.6))
    for (x0, x1, z0, z1) in ((-4000, 4000, -4000, -720), (-4000, 4000, 720, 4000), (-4000, -720, -720, 720), (720, 4000, -720, 720)):
        G1.append(Face([V(x0, 0, z0), V(x0, 0, z1), V(x1, 0, z1), V(x1, 0, z0)], SEA_D, outline=False, bias=1000, spec=0.4))
    # far mainland coast with a city skyline (north, -z)
    G2 = [Face([V(-3000, 0.5, -1500), V(-3000, 0.5, -1300), V(3000, 0.5, -1300), V(3000, 0.5, -1500)], hx("#d9c9a0"), outline=False, bias=1500)]
    G2.append(Face([V(-3000, 1.0, -2500), V(-3000, 1.0, -1500), V(3000, 1.0, -1500), V(3000, 1.0, -2500)], hx("#7aa86a"), outline=False, bias=1500))
    r = random.Random(3); B = []
    for k in range(70):
        x = r.uniform(-1600, 1600); w = r.uniform(30, 70); h = r.uniform(30, 160) * (1.6 if abs(x) < 500 else 1)
        B += box(x - w / 2, 0, -1700 - r.uniform(0, 300), x + w / 2, h, -1650 - r.uniform(0, 200), [hx("#d6dde6"), hx("#c9b8a6"), hx("#a9b8c9")][k % 3], sides="tfklr")
    for f in B: f.bias = 1502
    _G.update(bed=G0, sea=G1, coast=G2 + B); return _G
def waves(sc, T, storm=0.0):
    r = random.Random(5); cx, cz = cam.rt[0] if False else 0, 0
    tx, tz = TGT[0], TGT[2]
    for k in range(220 + int(200 * storm)):
        x = tx + r.uniform(-420, 420); z = tz + r.uniform(-500, 300)
        if abs(se_inside(x, z)) < 1.08: continue
        if math.hypot(x - cam.p[0], z - cam.p[2]) < 90: continue
        ph = (T * 0.25 + r.random()) % 1; a = math.sin(math.pi * ph) * (0.55 + 0.4 * storm)
        L = r.uniform(4, 12) * (1 + storm)
        sc.line3([V(x - L, 0.15, z + ph * 6), V(x + L, 0.15, z + ph * 6 + 1.5)], (1, 1, 1), 0.6 + 0.5 * storm, a, bias=-2)
def se_inside(x, z, k=1.0):
    return (abs(x) / (A0 * k)) ** (1 / 0.62) + (abs(z) / (B0 * k)) ** (1 / 0.62)

# ------------------------------------------------------------------ state per line
BUILD = ["spot", "wall", "dredge", "rainbow", "fountain", "layers", "soft", "drains", "vibro", "press", "armor", "test", "build", "wow", "sink"]
def state(nm, i, lt):
    D = TL[i][1] - TL[i][0]; u = clamp(lt / max(0.5, D * 0.85))
    s = dict(wall=1, sand=5.0, sandk=1.0, drains=0, vibro=0, press=0, armor=1, roads=1, pipes=1, bldg=1, runway=1, dredgers=0, rainbow=0,
             survey=0, gold=0, storm=0, plane=0, cpt=0, raise_=0, compact=1, soft=0, mainbridge=1, cranes=0)
    if nm in BUILD:
        k = BUILD.index(nm)
        def done(n): return BUILD.index(n) < k
        s.update(wall=0, sand=BED_Y + 2, armor=0, roads=0, pipes=0, bldg=0, runway=0, compact=0, mainbridge=0)
        if done("spot"): s["wall"] = 1
        if nm == "spot": s["survey"] = 1
        if nm == "wall": s["wall"] = u; s["cranes"] = 1
        if nm == "dredge": s["dredgers"] = 1
        if nm in ("rainbow", "fountain"): s["dredgers"] = 1; s["rainbow"] = 1; s["sand"] = lerp(BED_Y + 2, -6, u) if nm == "rainbow" else lerp(-6, -2.5, u)
        if nm == "layers": s["dredgers"] = 1; s["rainbow"] = 1; s["sand"] = lerp(-2.5, 4.5, ease(u))
        if done("layers"): s["sand"] = 4.5
        if nm == "soft": s["soft"] = 1
        if nm == "drains": s["drains"] = u
        if done("drains"): s["drains"] = 1
        if nm == "vibro": s["vibro"] = 1; s["compact"] = u
        if done("vibro"): s["compact"] = 1
        if nm == "press": s["press"] = u
        if done("press"): s["press"] = 0
        if nm == "armor": s["armor"] = u
        if done("armor"): s["armor"] = 1
        if nm == "test": s["cpt"] = 1
        if nm == "build":
            s["roads"] = clamp(u * 3); s["pipes"] = clamp(u * 3 - 0.6); s["runway"] = clamp(u * 3 - 1); s["bldg"] = clamp(u * 2.2 - 1.2); s["mainbridge"] = clamp(u * 2 - 0.3)
            s["drains"] = 0
        if done("build"): s.update(roads=1, pipes=1, runway=1, bldg=1, mainbridge=1, drains=0)
        if nm in ("wow",): s["plane"] = 1
        if nm == "sink": s["raise_"] = u
        if nm in ("drains", "vibro", "press", "test"): s["drains"] = s["drains"] if nm == "drains" else 1
    if nm == "hook": s["plane"] = 1
    if nm in ("outro", "cta", "sub"): s["gold"] = 1; s["plane"] = 1
    if nm == "armor": s["storm"] = 1
    return s

# ------------------------------------------------------------------ geometry
def seawall(sc, s):
    n = int(NS * 2 * s["wall"])
    if n <= 0: return
    F = []
    for k in range(n):
        t0, t1 = TAU * k / (NS * 2), TAU * (k + 1) / (NS * 2)
        r = random.Random(k)
        top = WALL_TOP + s["raise_"] * 2.5
        A = [P(t0, -6, BED_Y), P(t1, -6, BED_Y), P(t1, 18, BED_Y), P(t0, 18, BED_Y)]
        B = [P(t0, 2 + r.uniform(-0.6, 0.6), top + r.uniform(-0.5, 0.4)), P(t1, 2, top), P(t1, 9, top + r.uniform(-0.4, 0.4)), P(t0, 9 + r.uniform(-0.5, 0.5), top)]
        col = jitter(ROCK, k * 3, 0.06)
        q = hexa(A, B, col)
        for f in q: f.tex = dots_tex(k, 60, (0.3, 0.3, 0.32), 0.45, 90)
        F += [orient(f, ref=f_ctr(f) + f.n) for f in q]
        if s["raise_"] > 0 and k % 2 == 0:
            F += box_on(P(t0, 5.5, top), P(t1, 5.5, top), 1.8, 2.5 * s["raise_"] + 0.01, CONC)
    sc.faces(F)
def f_ctr(f): return V(*(sum(p[k] for p in f.V) / len(f.V) for k in range(3)))
def box_on(a, b, w, h, col):
    d = norm(b - a); n = V(-d[2], 0, d[0]) * (w / 2)
    A = [a - n, b - n, b + n, a + n]; B = [p + V(0, h, 0) for p in A]
    F = hexa(A, B, col); _fixo(F); return F
def _fixo(F):
    C = V(*(sum(f_ctr(f)[k] for f in F) / len(F) for k in range(3)))
    for f in F:
        if dot(f.n, f_ctr(f) - C) < 0: f.V = f.V[::-1]; f.n = -f.n
def sand(sc, s, T):
    h = s["sand"]
    if h <= BED_Y + 0.5: return
    under = h < 0
    k_ = 0.985
    for k in range(NS):
        t0, t1 = TS[k], TS[k + 1]
        for j in range(len(RINGS) - 1):
            r0, r1 = RINGS[j], RINGS[j + 1]
            def Q(t, rr): x, z = se(A0 * k_ * rr + 0.01, B0 * k_ * rr + 0.01, t); return V(x, h, z)
            pts = [Q(t0, r0), Q(t1, r0), Q(t1, r1), Q(t0, r1)] if r0 > 0 else [V(0, h, 0), Q(t1, r1), Q(t0, r1)]
            if under:
                col = lc(SAND_W, SHALLOW, 0.4 + 0.6 * clamp(-h / 10)); f = orient(Face(pts, jitter(col, k * 5 + j, 0.03), outline=False, bias=500))
                sc.ground([f]); continue
            col = lc(SAND_W, SAND, clamp((h - 0) / 3))
            if s["compact"] < 1 and s["vibro"]:
                done = (k + j * 7) % NS < NS * s["compact"]
                col = lc(col, hx("#c8ad74"), 0.6) if done else col
            if s["soft"]: col = lc(col, hx("#b8955a"), 0.35 + 0.15 * math.sin(T * 6 + k))
            tex = dots_tex(k * 9 + j, 50, (0.6, 0.48, 0.3), 0.35, 120) if not s["drains"] else dots_tex(k * 9 + j, 26, (0.5, 0.25, 0.6), 0.9, 70)
            if s["roads"] >= 1: tex = None
            sc.ground([orient(Face(pts, jitter(col, k * 5 + j, 0.012), outline=False, bias=2000, tex=tex))])
def armor(sc, s, T):
    n = int(NS * 3 * s["armor"])
    if n <= 0: return
    F = []
    for k in range(n):
        t = TAU * (k + 0.5) / (NS * 3); Pp = P(t, 16 + (k % 2) * 3, 2.2 + (k % 3) * 0.5)
        if dot(Pp - cam.p, Pp - cam.p) > 700 ** 2: continue
        F += tetrapod(Pp, k, 2.6)
    sc.faces(F)
def tetrapod(C, k, s):
    F = []; r = random.Random(k); yaw = r.uniform(0, TAU)
    dirs = [V(0, 1, 0), V(0.94, -0.33, 0), V(-0.47, -0.33, 0.82), V(-0.47, -0.33, -0.82)]
    for d in dirs:
        d = rotY(d, V(0, 0, 0), yaw) if True else d
        tip = C + d * (s * 1.4); side = norm(cross(d, V(0.3, 0.2, 1))) * (s * 0.42); side2 = norm(cross(d, side)) * (s * 0.42)
        base = [C + side, C + side2, C - side, C - side2]
        for q in range(4): F.append(Face([base[q], base[(q + 1) % 4], tip * 0.85 + C * 0.15], jitter(CONC, k, 0.04)))
    _fixo(F); return F
def ship(sc, x, z, yaw, T, kind="dredger", k=0, arm=False):
    C = V(x, 0, z); L, W = 34, 8.5
    F = hexa([V(x - L, -2, z - W * 0.8), V(x + L * 0.75, -2, z - W * 0.8), V(x + L * 0.75, -2, z + W * 0.8), V(x - L, -2, z + W * 0.8)],
             [V(x - L - 1, 3.2, z - W), V(x + L * 0.8, 3.2, z - W), V(x + L * 0.8, 3.2, z + W), V(x - L - 1, 3.2, z + W)], HULL)
    F += [Face([V(x + L * 0.8, 3.2, z - W), V(x + L * 1.15, 3.6, z), V(x + L * 0.8, 3.2, z + W)], DECK), Face([V(x + L * 0.75, -2, z - W * 0.8), V(x + L * 0.8, 3.2, z - W), V(x + L * 1.15, 3.6, z), V(x + L * 0.95, -1.8, z)], HULL),
          Face([V(x + L * 0.75, -2, z + W * 0.8), V(x + L * 0.95, -1.8, z), V(x + L * 1.15, 3.6, z), V(x + L * 0.8, 3.2, z + W)], HULL)]
    F += box(x - L + 1, 3.2, z - W + 1, x + L * 0.75, 3.4, z + W - 1, hx("#6c5a3e") if kind == "dredger" else DECK, sides="t")
    F += box(x - L, 3.2, z - W * 0.7, x - L + 10, 13, z + W * 0.7, DECK, tex={"f": win_tex(4, 2), "k": win_tex(4, 2), "r": win_tex(3, 2)})
    F += box(x - L + 1, 13, z - W * 0.8, x - L + 9, 15, z + W * 0.8, hx("#dee2e6"))
    F += cyl(x - L + 4, 15, z, 1.2, 5, hx("#e63946"), n=8)
    if kind == "dredger":
        for q in range(3): F += box(x - 18 + q * 16, 3.4, z - W + 1.5, x - 6 + q * 16, 4.4, z + W - 1.5, SAND_W, sides="t")
        F += cyl(x + L * 0.82, 3.4, z, 2.2, 4, hx("#495057"), n=8)
    F = rot_faces(F, C, yaw); bob = 0.25 * math.sin(T * 1.3 + k)
    F = xform(F, lambda p: V(p[0], p[1] + bob, p[2]))
    sc.faces(F)
    if arm:                                              # drag arm down to the seabed + mud plume
        a = rotY(V(x + 10, 3, z + W), C, yaw); b = rotY(V(x - 25, BED_Y + 1, z + W + 6), C, yaw)
        sc.line3([a, b], hx("#495057"), 0.9, 1.0)
        for q in range(14):
            rr = random.Random(q); ph = (T * 0.3 + rr.random()) % 1
            Pp = rotY(V(x - 30 - ph * 40, 0.2, z + W + 6 + rr.uniform(-8, 8)), C, yaw)
            sc.sprite(Pp, lambda c_, sx, sy, sp, ph=ph: ell(c_, sx, sy, max(3, (2.5 + ph * 4) * sp), max(2, (1.1 + ph * 1.5) * sp), fill=hx("#8a7a55"), line=None, a=0.55 * (1 - ph)), bias=-1)
    # wake
    for q in range(10):
        ph = (T * 0.8 + q / 10) % 1; Pp = rotY(V(x - L - ph * 60, 0.2, z), C, yaw)
        sc.sprite(Pp, lambda c_, sx, sy, sp, ph=ph: ell(c_, sx, sy, max(2, (3 + ph * 9) * sp), max(1, (0.8 + ph * 2) * sp), fill=WHITE, line=None, a=0.5 * (1 - ph)), bias=-1)
DREDGERS = [(-150, -230, 0.35), (170, -240, 2.6), (40, 230, -1.9)]
def dredgers(sc, s, T, nm):
    if not s["dredgers"]: return
    D_ = TL[IDX.get(nm, 0)][1] - TL[IDX.get(nm, 0)][0]
    if nm == "dredge":
        lt = T - TL[IDX["dredge"]][0]; u = clamp(lt / D_)
        ship(sc, -60 + 140 * u, -380, 0.0, T, k=0, arm=u < 0.45)
        ship(sc, 260, -300 + 30 * u, 2.5, T, k=1, arm=True)
        ship(sc, -320, 120, -0.6, T, k=2)
        return
    for k, (x, z, yaw) in enumerate(DREDGERS):
        ship(sc, x, z, yaw, T, k=k)
        if s["rainbow"]:
            bow = rotY(V(x + 34 * 1.15, 6, z), V(x, 0, z), yaw); tgt = V(x * 0.25, s["sand"] + 1, z * 0.2)
            arc = [bow * (1 - w / 24) + tgt * (w / 24) + V(0, 70 * 4 * (w / 24) * (1 - w / 24), 0) for w in range(25)]
            sc.line3(arc, hx("#c9a46a"), 2.2, 0.55, bias=-1); sc.line3(arc, hx("#e6cf9c"), 0.9, 0.8, bias=-1.5)
            r = random.Random(k)
            for q in range(110):
                ph = (T * 0.7 + r.random()) % 1; Pp = bow * (1 - ph) + tgt * ph + V(r.uniform(-2, 2), 70 * 4 * ph * (1 - ph) + r.uniform(-1, 1), r.uniform(-2, 2))
                col = lc(hx("#b08850"), hx("#d9bd85"), r.random())
                sc.sprite(Pp, lambda c_, sx, sy, sp, col=col: ell(c_, sx, sy, min(16, max(2.5, 1.1 * sp)), fill=col, line=None, a=0.85), bias=-1)
            for q in range(8):                            # splash cloud where it lands
                ph = (T * 0.9 + q / 8) % 1
                sc.sprite(tgt + V(r.uniform(-6, 6), 2 + ph * 6, r.uniform(-6, 6)), lambda c_, sx, sy, sp, ph=ph: ell(c_, sx, sy, min(60, max(4, (3 + ph * 6) * sp)), fill=hx("#e8d3a8"), line=None, a=0.5 * (1 - ph)), bias=-2)
def survey(sc, s, T):
    if not s["survey"]: return
    x, z = -40 + 30 * math.sin(T * 0.1), -60
    F = hexa([V(x - 8, -0.8, z - 3), V(x + 8, -0.8, z - 3), V(x + 8, -0.8, z + 3), V(x - 8, -0.8, z + 3)], [V(x - 9, 1.5, z - 3.5), V(x + 10, 1.5, z - 3.5), V(x + 10, 1.5, z + 3.5), V(x - 9, 1.5, z + 3.5)], hx("#f8f9fa"))
    F += box(x - 6, 1.5, z - 2.5, x, 4.5, z + 2.5, hx("#ffb703"), tex={"r": win_tex(2, 1)})
    sc.faces(F)
    for q in range(4):                                    # sonar rings travelling down
        ph = (T * 0.6 + q / 4) % 1
        sc.line3([V(x + (6 + 30 * ph) * math.cos(a), lerp(-0.5, BED_Y, ph), z + (6 + 30 * ph) * math.sin(a)) for a in [TAU * w / 16 for w in range(17)]], hx("#90e0ef"), 0.3, 0.8 * (1 - ph))
    for q in range(6):                                    # survey buoys
        bx, bz = -180 + q * 70, 60 * math.sin(q)
        sc.faces(cyl(bx, -0.5, bz, 1.4, 3 + 0.3 * math.sin(T * 2 + q), hx("#ffb703"), n=8))
def drains_rig(sc, s, T):
    if s["drains"] <= 0 or s["drains"] >= 1 and s["vibro"]: return
    for k in range(3):
        u = (s["drains"] + k * 0.3) % 1; x = -200 + 400 * u; z = -60 + k * 55; h = s["sand"]
        sc.faces(box(x - 4, h, z - 3, x + 4, h + 3, z + 3, YEL))
        sc.faces(box(x - 0.6, h + 3, z - 0.6, x + 0.6, h + 34, z + 0.6, hx("#e85d04"), sides="fklr", tex={q: stripe_tex(10, (0.3, 0.1, 0), 0.4) for q in "fk"}))
        sc.line3([V(x, h + 34, z), V(x, h + 0.2 + 3 * math.sin(T * 6 + k), z)], hx("#7b2cbf"), 0.35, 1.0)
        sc.line3([V(x, h + 34, z), V(x + 3, h + 3, z)], (0.3, 0.3, 0.3), 0.15, 1.0)
def vibro(sc, s, T):
    if not s["vibro"]: return
    h = s["sand"]
    for k in range(2):
        x = -120 + 240 * k + 40 * math.sin(T * 0.2 + k); z = 20 - 40 * k
        crane_simple(sc, x - 25, z - 18, h, x, z, T, k)
        sh = 0.4 * math.sin(T * 40 + k)
        sc.faces(cyl(x + sh, h - 2, z, 1.0, 16, STEEL, n=8))
        for q in range(3):
            ph = (T * 1.5 + q / 3) % 1
            sc.line3([V(x + (2 + 20 * ph) * math.cos(a), h + 0.2, z + (2 + 20 * ph) * math.sin(a)) for a in [TAU * w / 18 for w in range(19)]], (0.5, 0.38, 0.2), 0.3, 0.8 * (1 - ph))
def crane_simple(sc, bx, bz, h, hx_, hz_, T, k):
    sc.faces(box(bx - 5, h, bz - 4, bx + 5, h + 4, bz + 4, YEL, tex={"f": win_tex(2, 1)}))
    top = V(bx + (hx_ - bx) * 0.9, h + 40, bz + (hz_ - bz) * 0.9)
    sc.line3([V(bx, h + 4, bz), top], YEL, 1.0, 1.0); sc.line3([top, V(hx_, h + 14, hz_)], (0.25, 0.25, 0.28), 0.12, 1.0)
def press(sc, s, T):
    p = s["press"]
    if p <= 0: return
    h = s["sand"]
    for k in range(4):
        cx = -165 + k * 110; hh = 12 * clamp(p * 1.4 - k * 0.12)
        if hh <= 0.05: continue
        A = [V(cx - 48, h, -70), V(cx + 48, h, -70), V(cx + 48, h, 70), V(cx - 48, h, 70)]
        B = [V(cx - 36, h + hh, -58), V(cx + 36, h + hh, -58), V(cx + 36, h + hh, 58), V(cx - 36, h + hh, 58)]
        F = hexa(A, B, jitter(SAND, k, 0.04)); _fixo(F)
        for f in F: f.tex = dots_tex(k * 7 + int(f.n[0] * 9), 40, (0.6, 0.48, 0.3), 0.35, 120)
        sc.faces(F)
    for k in range(3):                                    # trucks dumping
        u = (T * 0.08 + k / 3) % 1; x = -220 + 440 * u; z = 95
        truck(sc, x, h, z, 0.0, k)
def truck(sc, x, y, z, yaw, k, col=YEL):
    F = box(x - 5, y + 1, z - 2.2, x + 3, y + 4.4, z + 2.2, col) + box(x + 3, y + 1, z - 2.2, x + 6, y + 4, z + 2.2, hx("#f1f3f5"), tex={"r": win_tex(1, 1)})
    F += box(x - 4.8, y + 4.4, z - 2, x + 2.8, y + 5.4, z + 2, SAND, sides="t")
    for wx in (-3.5, 0, 4.5): F += cyl(wx + x, y + 1, z - 2.3, 1.0, 4.6, (0.12, 0.12, 0.14), n=8, axis="z")
    sc.faces(rot_faces(F, V(x, y, z), yaw))
def cpt(sc, s, T):
    if not s["cpt"]: return
    h = s["sand"]
    for k, (x, z) in enumerate(((-60, -20), (110, 40))):
        F = box(x - 6, h + 1, z - 3, x + 6, h + 7, z + 3, hx("#f8f9fa"), tex={"f": stripe_tex(2, RED, 0.9), "k": stripe_tex(2, RED, 0.9)})
        F += box(x - 6, h, z - 3, x + 6, h + 1, z + 3, (0.2, 0.2, 0.22))
        sc.faces(F)
        sc.line3([V(x + 7, h + 9, z), V(x + 7, h - 1.5 * (1 + math.sin(T * 0.6 + k)), z)], STEEL, 0.35, 1.0)
def city(sc, s, T, night=0.0):
    h = s["sand"]; r = s["roads"]; F = []; G_ = []
    if r > 0:                                            # ring road + spine road
        n = int(NS * r)
        for k in range(n):
            t0, t1 = TS[k], TS[k + 1]
            G_.append(orient(Face([P(t0, -16, h + 0.06), P(t1, -16, h + 0.06), P(t1, -6, h + 0.06), P(t0, -6, h + 0.06)], ASPH, outline=False, bias=2002)))
        G_.append(Face([V(-210, h + 0.07, -4), V(-210, h + 0.07, 4), V(-210 + 420 * r, h + 0.07, 4), V(-210 + 420 * r, h + 0.07, -4)], ASPH, outline=False, bias=2002, tex=stripe_tex(2, (1, 1, 1), 0.7)))
    if s["runway"] > 0:                                  # runway on the north half
        L = 390 * s["runway"]
        G_.append(Face([V(-195, h + 0.08, -70), V(-195, h + 0.08, -40), V(-195 + L, h + 0.08, -40), V(-195 + L, h + 0.08, -70)], (0.26, 0.27, 0.3), outline=False, bias=2003, tex=stripe_tex(2, (1, 1, 1), 0.85)))
        for q in range(int(26 * s["runway"])):
            x = -185 + q * 15
            G_.append(Face([V(x, h + 0.1, -55.6), V(x, h + 0.1, -54.4), V(x + 8, h + 0.1, -54.4), V(x + 8, h + 0.1, -55.6)], WHITE, outline=False, bias=2004))
        G_.append(Face([V(-150, h + 0.07, -40), V(-150, h + 0.07, -22), V(150 * s["runway"], h + 0.07, -22), V(150 * s["runway"], h + 0.07, -40)], (0.4, 0.41, 0.44), outline=False, bias=2003))
    sc.ground(G_)
    if s["pipes"] > 0 and s["bldg"] < 1:                   # pipes (blue) and power cables (yellow) in trenches
        p = s["pipes"]
        for z, col in ((10, hx("#4361ee")), (16, hx("#ffb703")), (-12, hx("#4361ee"))):
            sc.line3([V(-200, h + 0.4, z), V(-200 + 400 * p, h + 0.4, z)], col, 1.1, 1.0, bias=-1)
        for x, col in ((-80, hx("#ffb703")), (60, hx("#4361ee"))):
            sc.line3([V(x, h + 0.4, -20), V(x, h + 0.4, -20 + 120 * p)], col, 1.1, 1.0, bias=-1)
    b = s["bldg"]
    if b > 0:
        # terminal: long building with a wavy roof
        tl = 220 * b
        F += box(-110, h, -20, -110 + tl, h + 9, 0, hx("#dfe7ef"), tex={"k": win_tex(18, 2, lit=night), "f": win_tex(18, 2, lit=night)})
        for q in range(int(12 * b)):
            x0 = -110 + q * tl / 12; x1 = x0 + tl / 12
            F.append(orient(Face([V(x0, h + 9 + 2 * math.sin(q * 0.9), -22), V(x1, h + 9 + 2 * math.sin((q + 1) * 0.9), -22), V(x1, h + 9 + 2 * math.sin((q + 1) * 0.9), 2), V(x0, h + 9 + 2 * math.sin(q * 0.9), 2)], hx("#b8c4d0"), spec=0.6)))
        rnd = random.Random(11)
        for q in range(26):                               # hotels, offices, warehouses south
            x = -185 + (q % 13) * 30 + rnd.uniform(-3, 3); z = 40 + (q // 13) * 38; hh = rnd.uniform(8, 36) * ease(clamp(b * 1.3 - (q % 13) * 0.03))
            if hh < 0.3: continue
            w = rnd.uniform(14, 22); col = [hx("#e9ecef"), hx("#ced4da"), hx("#a9c4d9"), hx("#f1e3c8")][q % 4]
            F += box(x - w / 2, h, z - 9, x + w / 2, h + hh, z + 9, col, sides="tfklr", tex={k_: win_tex(int(w / 4), max(1, int(hh / 4)), lit=night) for k_ in "fklr"})
        F += cyl(150, h, 30, 3, 40 * b, hx("#f8f9fa"), n=10) + box(144, h + 40 * b, 24, 156, h + 40 * b + 7, 36, hx("#90e0ef"), tex={"f": win_tex(3, 1, lit=night)})  # control tower
        for q in range(5):                                # parked planes at the terminal
            if q / 5 < b: plane(sc, -95 + q * 45, h + 3, -28, math.pi / 2, 0.8)
    if F: sc.faces(F)
    if s["mainbridge"] > 0:                              # bridge to the mainland
        L = 1150 * s["mainbridge"]; z0 = -B0 - 10
        sc.faces(box(-8, 9, z0 - L, 8, 10.5, z0, CONC, sides="tfklr", tex={"t": stripe_tex(3, (1, 1, 1), 0.6)}))
        for q in range(int(L / 40)):
            z = z0 - 20 - q * 40; sc.faces(box(-5, -2, z - 1.5, 5, 9, z + 1.5, CONC_D, sides="fklr"))
        for q in range(4):
            u = (T * 0.05 + q / 4) % 1; z = z0 - L * u
            sc.faces(box(-6 + (q % 2) * 6, 10.5, z - 2.2, -2 + (q % 2) * 6, 12, z + 2.2, [RED, WHITE, BLUE, GOLD][q], sides="tfklr"))
CONC_D = (0.66, 0.66, 0.66)
def plane(sc, x, y, z, yaw, s=1.0, pitch=0.0):
    C = V(x, y, z); F = cyl(x - 18 * s, y, z, 2.1 * s, 36 * s, hx("#f8f9fa"), n=10, axis="x")
    F += cone(x + 18 * s, y - 2.0 * s, z, 2.1 * s, 0.01, hx("#f8f9fa"), n=8) if False else []
    F.append(Face([V(x - 2 * s, y - 0.5 * s, z - 2 * s), V(x + 6 * s, y - 0.5 * s, z - 2 * s), V(x - 4 * s, y - 0.5 * s, z - 20 * s), V(x - 8 * s, y - 0.5 * s, z - 20 * s)], hx("#dee2e6"), double=True))
    F.append(Face([V(x - 2 * s, y - 0.5 * s, z + 2 * s), V(x + 6 * s, y - 0.5 * s, z + 2 * s), V(x - 4 * s, y - 0.5 * s, z + 20 * s), V(x - 8 * s, y - 0.5 * s, z + 20 * s)], hx("#dee2e6"), double=True))
    F.append(Face([V(x - 18 * s, y + 1 * s, z), V(x - 12 * s, y + 1 * s, z), V(x - 17 * s, y + 9 * s, z), V(x - 20 * s, y + 9 * s, z)], hx("#1d3557"), double=True))
    F.append(Face([V(x - 18 * s, y, z - 7 * s), V(x - 13 * s, y, z), V(x - 18 * s, y, z + 7 * s)], hx("#dee2e6"), double=True))
    for sg in (-1, 1): F += cyl(x - 1 * s, y - 2 * s, z + sg * 8 * s, 1.0 * s, 5 * s, hx("#adb5bd"), n=8, axis="x")
    F.append(Face([V(x + 18 * s, y - 2.1 * s, z - 2.1 * s), V(x + 22 * s, y - 0.4 * s, z), V(x + 18 * s, y - 2.1 * s, z + 2.1 * s)], hx("#f8f9fa"), double=True))
    if pitch: F = xform(F, lambda p: V(p[0], p[1] + (p[0] - x) * math.sin(pitch), p[2]))
    sc.faces(rot_faces(F, C, yaw))
def flying_plane(sc, T, t0, h):
    u = ((T - t0) * 0.06) % 1; x = lerp(-700, 600, u); y = max(h + 3, lerp(160, h + 3, clamp((x + 700) / 520)))
    plane(sc, x, y, -55, 0.0, 1.0, pitch=0.04 if y > h + 4 else 0)

# ------------------------------------------------------------------ cameras
TGT = V(0, 0, 0)
def cams(nm, i, lt, s):
    D = TL[i][1] - TL[i][0]; u = clamp(lt / max(1.0, D))
    C = {
        "hook": (V(0, 5, -20), -0.5 + 0.35 * u, 0.42 + 0.05 * u, 560 - 60 * u),
        "spot": (V(-40 + 30 * math.sin(TL[i][0] * 0.1 + lt * 0.1), -45, -60), 0.6 + 0.2 * u, 0.3, 170),
        "wall": (V(0, 0, 0), 0.7 + 0.35 * u, 0.75, 640),
        "dredge": (V(20 + 100 * u, 0, -360), 1.2 + 0.2 * u, 0.3, 190),
        "rainbow": (V(-110, 20, -170), 0.2 + 0.25 * u, 0.2, 200),
        "fountain": (V(-120, 30, -190), 0.5 + 0.1 * u, 0.08, 130),
        "layers": (V(0, 0, 0), 1.8 + 0.4 * u, 0.6, 600),
        "soft": (V(0, 5, 20), 0.9 + 0.1 * u, 0.5, 330),
        "drains": (V(-60, 5, 0), 0.4 + 0.25 * u, 0.36, 230),
        "vibro": (V(-110, 10, 20), 0.9 + 0.3 * u, 0.25, 130),
        "press": (V(-30, 5, 0), 2.0 + 0.3 * u, 0.42, 330),
        "armor": (V(60, 3, B0 + 10), 1.35 + 0.25 * u, 0.36, 170),
        "test": (V(-60, 5, -20), 0.3 + 0.3 * u, 0.25, 90),
        "build": (V(0, 0, -10), 1.2 + 0.6 * u, 0.62 - 0.1 * u, 560),
        "wow": (V(-20, 8, -50), 0.1 + 0.2 * u, 0.33, 330),
        "sink": (V(150, 4, B0), 1.1 + 0.2 * u, 0.3, 140),
    }
    if nm in C: return C[nm]
    tt = TL[i][0] - TL[IDX["outro"]][0] + lt
    return (V(0, 10, -20), 0.9 + 0.02 * tt, 0.4 + 0.003 * tt, 560)

# ------------------------------------------------------------------ 2D overlays
def pt(Pp):
    p = cam.proj(Pp); return (clamp(p[0], 260, VW - 260), clamp(p[1], 560, 1220)) if p else None
def seabed_inset(c, lt, i, words, T):
    a = prog(lt, F_(i, 0.25), 0.4)
    if a <= 0: return
    x0, y0, w, h = 110, 900, VW - 220, 340
    panel(c, x0, y0, w, h, a)
    rrect(c, x0 + 20, y0 + 20, w - 40, h * 0.62, 26, fill=hx("#4cc9f0"), line=None, a=a)
    c.set_source_rgba(*hx("#7a6a4a"), a); c.move_to(x0 + 20, y0 + h - 20)
    for q in range(21): c.line_to(x0 + 20 + q * (w - 40) / 20, y0 + h * 0.66 + 14 * math.sin(q * 0.8))
    c.line_to(x0 + w - 20, y0 + h - 20); c.close_path(); c.fill()
    for k, (key, txt, x, y) in enumerate((("waves", "WAVES", 230, 960), ("currents", "CURRENTS", 520, 1060), ("mud", "MUD", 820, 1180))):
        p = prog(lt, wat(words, key) - 0.1, 0.35)
        if p <= 0: continue
        if k == 0:
            c.set_source_rgba(1, 1, 1, a); c.set_line_width(6)
            for q in range(3): c.move_to(x - 90 + q * 60, y + 30); c.curve_to(x - 70 + q * 60 + 10 * math.sin(T * 3), y + 5, x - 50 + q * 60, y + 5, x - 30 + q * 60, y + 30)
            c.stroke()
        if k == 1:
            for q in range(3): arrow2d(c, x - 80 + ((T * 120 + q * 80) % 240), y + 40, 40, WHITE, 0, a=a)
        label(c, txt, x, y - 10 if k < 2 else y - 70, 40, col=WHITE, bg=BLUE if k < 2 else hx("#6d4c41"), pop=p)
def jelly_inset(c, lt, i, T):
    a = prog(lt, F_(i, 0.45), 0.4)
    if a <= 0: return
    x0, y0, w, h = 140, 900, VW - 280, 340
    panel(c, x0, y0, w, h, a)
    rrect(c, x0 + 20, y0 + 170, w - 40, 150, 20, fill=hx("#d9b778"), line=None, a=a)
    sink = 60 * clamp((lt - F_(i, 0.55)) / F_(i, 0.3)); wob = 6 * math.sin(T * 8)
    rrect(c, VW / 2 - 70 + wob, y0 + 70 + sink, 140, 110, 6, fill=hx("#e9ecef"), lw=5, a=a)
    poly(c, [(VW / 2 - 85 + wob, y0 + 75 + sink), (VW / 2 + wob, y0 + 20 + sink), (VW / 2 + 85 + wob, y0 + 75 + sink)], fill=RED, lw=5, a=a)
    for q in range(3): arrow2d(c, VW / 2 + (q - 1) * 180, y0 + 120 + 10 * math.sin(T * 4 + q), 50, RED, math.pi / 2, a=a * 0.9)
    if sink > 20: check(c, x0 + w - 80, y0 + 70, 40, False, a)
def drain_inset(c, lt, i, T):
    a = prog(lt, F_(i, 0.3), 0.4)
    if a <= 0: return
    x0, y0, w, h = 120, 900, VW - 240, 340
    panel(c, x0, y0, w, h, a)
    rrect(c, x0 + 20, y0 + 50, w - 40, h - 70, 20, fill=hx("#d9b778"), line=None, a=a)
    for q in range(6):
        x = x0 + 110 + q * 140
        rrect(c, x - 8, y0 + 30, 16, h - 60, 4, fill=hx("#7b2cbf"), lw=3, a=a)
        for d in range(4):
            ph = (T * 0.5 + d / 4 + q * 0.13) % 1; yy = y0 + h - 40 - ph * (h - 90)
            ell(c, x + 30 * math.sin(d * 2 + q) * (1 - ph), yy, 9, 12, fill=hx("#4cc9f0"), line=OUT, lw=2, a=a * (1 - ph * 0.3))
        arrow2d(c, x, y0 + 5, 30, hx("#4cc9f0"), -math.pi / 2, a=a)
    label(c, "WATER OUT", VW / 2, y0 - 40, 42, col=WHITE, bg=BLUE, pop=a)
def grains_inset(c, lt, i, T):
    a = prog(lt, F_(i, 0.3), 0.4)
    if a <= 0: return
    x0, y0, w, h = 110, 920, VW - 220, 320
    panel(c, x0, y0, w, h, a)
    pk = clamp((lt - F_(i, 0.45)) / F_(i, 0.3)); r = random.Random(2)
    for side in (0, 1):
        cx = x0 + w * (0.27 + 0.46 * side)
        for q in range(26):
            gx, gy = (q % 6) - 2.5, (q // 6) - 2
            loose = (r.uniform(-14, 14), r.uniform(-14, 14))
            sp = 46 if side == 0 else lerp(46, 34, pk)
            jit = (1 if side == 0 else 1 - pk)
            x = cx + gx * sp + loose[0] * jit + (4 * math.sin(T * 30 + q) * pk if side else 0); y = y0 + 150 + gy * sp + loose[1] * jit
            ell(c, x, y, 16, fill=hx("#e2c27d"), lw=3, a=a)
        text(c, "LOOSE" if side == 0 else "PACKED", cx, y0 + h - 30, 36, OUT, font=FONT_T, bold=False, a=a)
    arrow2d(c, VW / 2, y0 + 150, 60, GREEN, 0, a=a)
def cpt_inset(c, lt, i):
    a = prog(lt, F_(i, 0.25), 0.4)
    if a <= 0: return
    x0, y0, w, h = 160, 920, VW - 320, 300
    panel(c, x0, y0, w, h, a)
    v = ease(clamp((lt - F_(i, 0.3)) / F_(i, 0.45)))
    text(c, "GROUND STRENGTH", VW / 2, y0 + 55, 40, OUT, font=FONT_T, bold=False, a=a)
    rrect(c, x0 + 60, y0 + 120, w - 120, 60, 30, fill=(0.85, 0.85, 0.88), lw=4, a=a)
    rrect(c, x0 + 60, y0 + 120, max(60, (w - 120) * v), 60, 30, fill=lc(RED, GREEN, v), lw=4, a=a)
    if v > 0.95: check(c, VW / 2, y0 + 240, 40, True, a)
def overlays(c, T, i, lt, nm, s):
    words = META[i]["words"]
    def at(k): return words[min(k, len(words) - 1)][1]
    STEPS = {"spot": (1, "THE RIGHT SPOT"), "wall": (2, "THE SEA WALL"), "dredge": (3, "DREDGERS"), "rainbow": (4, "RAINBOWING"), "fountain": (4, "RAINBOWING"),
             "layers": (5, "LAYER BY LAYER"), "drains": (6, "DRAINS"), "vibro": (7, "SHAKE IT!"), "press": (8, "A GIANT WEIGHT"), "armor": (9, "ARMOR BLOCKS"),
             "test": (10, "TEST THE GROUND"), "build": (11, "BUILD THE CITY"), "wow": (11, "BUILD THE CITY"), "sink": (12, "KEEP MEASURING")}
    if nm in STEPS: stepper(c, STEPS[nm][0], STEPS[nm][1], lt if nm not in ("fountain", "wow") else 1.0)
    if nm == "hook":
        title(c, "HOW TO BUILD AN", VW / 2, 230, 74, WHITE, pop=prog(lt, 0.0, 0.4))
        title(c, "ISLAND", VW / 2, 350, 150, GOLD, pop=prog(lt, 0.15, 0.4))
        title(c, "IN THE SEA", VW / 2, 465, 64, WHITE, pop=prog(lt, 0.3, 0.4))
        p = prog(lt, wat(words, "forty"), 0.35)
        if p > 0: label(c, "40 YEARS AGO: OPEN SEA", VW / 2, 1150, 52, col=WHITE, bg=BLUE, pop=p)
        p = prog(lt, wat(words, "sand"), 0.35)
        if p > 0: label(c, "MADE OF SAND!", VW / 2, 1240, 60, col=OUT, bg=GOLD, pop=p)
    elif nm == "spot": seabed_inset(c, lt, i, words, T)
    elif nm == "wall":
        p = prog(lt, wat(words, "ring"), 0.35)
        if p > 0: label(c, "RING OF ROCKS", VW / 2, 1220, 56, col=OUT, bg=GOLD, pop=p)
    elif nm == "dredge":
        q = pt(V(-60 + 140 * clamp(lt / F_(i, 1)), 12, -380)); p = prog(lt, wat(words, "suck"), 0.35)
        if q and p > 0: label(c, "SUCKS UP SAND", q[0], q[1] - 140, 50, col=WHITE, bg=BLUE, pop=p)
    elif nm == "rainbow":
        p = prog(lt, wat(words, "rainbowing") - 0.2, 0.35)
        if p > 0: label(c, "\"RAINBOWING\"", VW / 2, 1220, 62, col=OUT, bg=GOLD, pop=p)
    elif nm == "fountain":
        p = prog(lt, 0.2, 0.3)
        if p > 0: title(c, "SAND FOUNTAIN!", VW / 2, 1180, 92, GOLD, pop=p)
    elif nm == "layers":
        hh = s["sand"]; p = prog(lt, 0.3, 0.3)
        if p > 0:
            c.save(); c.translate(VW / 2, 1170); k_ = pop_k(p); c.scale(k_, k_)
            rrect(c, -330, -90, 660, 180, 50, fill=(0.06, 0.08, 0.14), line=GOLD, lw=8, a=0.92)
            txt = f"{hh:+.1f} m"; text(c, txt, 0, -15, 92, GOLD if hh > 0 else WHITE, font=FONT_T, bold=False, stroke=OUT, sw=8)
            text(c, "ABOVE THE SEA" if hh > 0 else "BELOW THE SEA", 0, 55, 34, WHITE, font=FONT_T, bold=False); c.restore()
    elif nm == "soft":
        jelly_inset(c, lt, i, T)
        p = prog(lt, wat(words, "jelly"), 0.35)
        if p > 0: label(c, "SOFT AS JELLY!", VW / 2, 820, 60, col=WHITE, bg=RED, pop=p)
    elif nm == "drains": drain_inset(c, lt, i, T)
    elif nm == "vibro": grains_inset(c, lt, i, T)
    elif nm == "press":
        p = prog(lt, wat(words, "weight"), 0.35)
        if p > 0:
            for k in (-1, 0, 1): arrow2d(c, VW / 2 + k * 220, 1060 + 15 * math.sin(T * 4 + k), 110 * pop_k(p), RED, math.pi / 2)
            label(c, "PRESSED FOR MONTHS", VW / 2, 1230, 50, col=WHITE, bg=BLUE, pop=p)
    elif nm == "armor":
        p = prog(lt, wat(words, "legs"), 0.35)
        if p > 0: label(c, "BLOCKS WITH LEGS", VW / 2, 1230, 54, col=OUT, bg=GOLD, pop=p)
    elif nm == "test": cpt_inset(c, lt, i)
    elif nm == "build":
        for k, (key, txt, col) in enumerate((("roads", "ROADS", (0.3, 0.3, 0.35)), ("pipes", "PIPES", hx("#4361ee")), ("power", "POWER", hx("#e85d04")), ("buildings", "BUILDINGS", GREEN))):
            p = prog(lt, wat(words, key), 0.3)
            if p > 0: label(c, txt, 210 + (k % 2) * 660, 1110 + (k // 2) * 105, 44, col=WHITE, bg=col, pop=p)
    elif nm == "wow":
        p = prog(lt, 0.2, 0.3)
        if p > 0: title(c, "A NEW ISLAND!", VW / 2, 1180, 96, GOLD, pop=p)
    elif nm == "sink":
        a = prog(lt, F_(i, 0.1), 0.4)
        if a > 0:
            pts = [(u / 20, 0.1 + 0.7 * (1 - math.exp(-u / 8))) for u in range(21)]
            sea_chart(c, 120, 900, VW - 240, 330, lt, i, pts, a, "GROUND LEVEL", RED)
        p = prog(lt, wat(words, "raise"), 0.35)
        if p > 0: label(c, "RAISE THE EDGES", VW / 2, 820, 54, col=OUT, bg=GOLD, pop=p)
    elif nm == "outro":
        title(c, "ISLAND IN THE SEA", VW / 2, 250, 90, GOLD, pop=prog(lt, 0.0, 0.4))
        items = [("A ROCK WALL", "rock"), ("MILLIONS OF TONS OF SAND", "millions"), ("DRAINS", "drains"), ("A GOOD SHAKE", "shake")]
        for k, (t_, key) in enumerate(items):
            p = prog(lt, wat(words, key), 0.3)
            if p <= 0: continue
            y = 430 + k * 105; check(c, 150, y, 34 * pop_k(p), True); text(c, t_, 205, y, 50 if len(t_) > 18 else 56, WHITE, font=FONT_T, anchor="l", bold=False, stroke=OUT, sw=9, a=p)
    elif nm == "cta":
        cta_vertical(c, T, lt, words, "FLOATING CITY", "QUAKE TOWER", "a city that floats on water", "survives earthquakes",
                     widx(words, "a,", 0) if False else widx(words, "city") - 2, widx(words, "tower") - 2, widx(words, "or"), widx(words, "tell"))
    elif nm == "sub":
        title(c, "SEE YOU IN", VW / 2, 330, 90, WHITE, pop=prog(lt, 0.0, 0.4)); title(c, "THE NEXT BUILD!", VW / 2, 450, 96, GOLD, pop=prog(lt, 0.2, 0.4))
        like_sub(c, VW / 2, 860, prog(lt, at(0), 0.35), prog(lt, at(2), 0.35), T)
    if nm != "cta": subtitles(c, T, i, lt, y=SUB_Y, size=54)

# ------------------------------------------------------------------ frame
def frame(c, f):
    global TGT
    T = f / FPS; i = line_at(T); nm = ORDER[i]; lt = T - TL[i][0]
    s = state(nm, i, lt)
    t, yaw, pitch_, dist = cams(nm, i, lt, s); TGT = t
    cam.orbit(t, yaw, pitch_, dist)
    gold, storm = s["gold"], s["storm"]
    top = lc(lc((0.2, 0.45, 0.85), (0.25, 0.25, 0.5), gold), (0.4, 0.45, 0.55), storm)
    mid = lc(lc((0.5, 0.72, 0.95), (0.92, 0.55, 0.42), gold), (0.58, 0.62, 0.68), storm)
    hor = lc(lc((0.85, 0.92, 0.97), (1.0, 0.74, 0.5), gold), (0.74, 0.77, 0.8), storm)
    sun = lc((-0.5, 0.6, 0.62), (-0.75, 0.42, 0.5), gold)
    sky(c, cam, top, mid, hor, sun_dir=sun if not storm else None, sun_col=lc((1, 0.95, 0.8), (1, 0.62, 0.32), gold))
    mountains(c, cam, hor); clouds(c, cam, T, a=0.85, dark=0.5 * storm)
    sc = Scene(cam, light=sun, amb=0.5 + 0.1 * storm, fog=lc(hor, (0.75, 0.8, 0.9), 0.4 * gold), fog_d=0.0005 - 0.00025 * gold, sun=lc(lc((1.0, 0.97, 0.9), (1.0, 0.75, 0.55), gold), (0.78, 0.8, 0.86), storm), shadow_a=0.22 * (1 - storm))
    G = sea_static()
    sc.ground(G["bed"]); sc.ground(G["coast"])
    sea = G["sea"]
    if gold:
        sea = [Face(q.V, lc(q.col, (0.3, 0.42, 0.78), 0.55), outline=False, alpha=0.9, bias=q.bias, spec=1.4) for q in sea]
    sc.ground(sea)
    sand(sc, s, T); seawall(sc, s); armor(sc, s, T)
    if s["wall"] < 1 and s["cranes"]:                     # rock barges + crane dropping boulders at the wall head
        t_ = TAU * s["wall"]; Pp = P(t_, 30, 0)
        ship(sc, Pp[0], Pp[2], -t_ + 0.4, T, kind="barge", k=4)
        for q in range(5):
            ph = (T * 0.9 + q / 5) % 1; B = P(t_, 6, lerp(14, 0, ph * ph))
            sc.sprite(B, lambda c_, sx, sy, sp: ell(c_, sx, sy, max(3, 1.6 * sp), max(2, 1.2 * sp), fill=(0.5, 0.5, 0.52), lw=1), bias=-1)
    waves(sc, T, storm)
    survey(sc, s, T); dredgers(sc, s, T, nm); drains_rig(sc, s, T); vibro(sc, s, T); press(sc, s, T); cpt(sc, s, T)
    if s["roads"] > 0 or s["bldg"] > 0: city(sc, s, T, night=gold * 0.6)
    if s["plane"] and s["runway"] >= 1: flying_plane(sc, T, 0.0, s["sand"])
    if storm:                                            # waves crashing onto the armor
        r = random.Random(9)
        for q in range(26):
            t_ = r.uniform(0.9, 2.3); ph = (T * 0.7 + r.random()) % 1; Pp = P(t_, 22 - ph * 6, 1 + 8 * math.sin(math.pi * ph))
            sc.sprite(Pp, lambda c_, sx, sy, sp, ph=ph: ell(c_, sx, sy, max(4, (2 + 4 * ph) * sp), fill=WHITE, line=None, a=0.75 * (1 - ph)) if sp < 12 else None, bias=-3)
    sc.render(c)
    if gold: sun_rays(c, cam, sun, 0.7, T)
    if storm:
        r = random.Random(7); c.set_line_width(2)
        for k in range(200):
            x = (r.uniform(0, VW + 200) - T * 300) % (VW + 200) - 100; y = (r.uniform(0, VH) + T * 1400 * r.uniform(0.8, 1.2)) % (VH + 100) - 50
            c.move_to(x, y); c.line_to(x - 12, y + 36)
        c.set_source_rgba(0.85, 0.88, 0.95, 0.4); c.stroke()
    vignette(c, 0.3)
    overlays(c, T, i, lt, nm, s)

if __name__ == "__main__":
    main(frame)
