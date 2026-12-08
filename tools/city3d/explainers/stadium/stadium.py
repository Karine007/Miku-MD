"""How to Build a Stadium with a Roof That Opens - vertical 3D explainer (1080x1920).   AUDIO=<dir> python3 stadium.py stills all 0.6 | render"""
import os, sys
os.environ.setdefault("ENGINE_SIZE", "1080x1920")
HERE = os.path.dirname(os.path.abspath(__file__)); EXPL = os.path.dirname(HERE); ROOT = os.path.dirname(EXPL)
sys.path.insert(0, ROOT); sys.path.insert(0, EXPL); sys.path.insert(0, HERE)
from engine import *
from engine import _bil
from world import sky, mountains, clouds, vignette, sun_rays
from cta import like_sub
from common2d import stepper, check, bolt, panel, cta_vertical
from script import LINES
AUDIO = os.environ.get("AUDIO", "/tmp/claude-0/s/512809031977/scratchpad/stadium/audio")

PAD = {i: 0.45 for i in range(len(LINES))}
for nm in ("hook", "pitch", "seats", "lift", "door", "wind", "outro", "cta"): PAD[[l[2] for l in LINES].index(nm)] = 0.8
PAD[len(LINES) - 1] = 2.5
META, TL, TOTAL, ORDER = setup(LINES, os.path.join(AUDIO, "lines.json"), PAD, start=0.4)
IDX = {n: k for k, n in enumerate(ORDER)}
cam = Cam(fov=60)
SUB_Y = VH - 560
def ramp(i, lt, a, b): return clamp((lt - F_(i, a)) / max(0.01, F_(i, b) - F_(i, a)))

# ------------------------------------------------------------------ palette
CONC = (0.80, 0.79, 0.76); CONC_D = (0.62, 0.62, 0.62); STEEL = (0.86, 0.87, 0.9); STEEL_D = (0.45, 0.47, 0.52)
SEAT = hx("#1f5fbf"); SEAT2 = hx("#e9edf3"); GRASS1 = hx("#4caf50"); GRASS2 = hx("#3f9a45"); PLAZA = (0.84, 0.83, 0.8)
ASPH = (0.33, 0.34, 0.37); MEMB = (0.96, 0.97, 0.98); GLASS = hx("#7fb3d5")

# ------------------------------------------------------------------ stadium shape (super-ellipse rings around the pitch)
A0, B0, NS = 62.0, 44.0, 64
def se(A, B, t):
    c_, s_ = math.cos(t), math.sin(t)
    return (A * math.copysign(abs(c_) ** 0.5, c_), B * math.copysign(abs(s_) ** 0.5, s_))
def P(t, d, y):
    x, z = se(A0 + d, B0 + d, t); return V(x, y, z)
TS = [TAU * k / NS for k in range(NS + 1)]
TIER1 = [(0, 1.4), (8, 5.0), (16, 8.6), (23, 12.0)]
TIER2 = [(26, 15.5), (34, 22.0), (42, 28.5), (50, 35.0)]
FAC_D, FAC_H = 54.0, 39.0
ROOF_IN, ROOF_OUT = 22.0, 57.0
TRUSS_Z, TRUSS_Y0, TRUSS_Y1, TRUSS_X = 80.0, 44.0, 50.0, 232.0
PAN_X, PAN_Z, PAN_SHIFT = 96.0, 80.0, 104.0
def pan_top(z): return 54 + 6 * math.cos(math.pi * z / (2 * PAN_Z))
CTR_UP = V(0, 60, 0)

def orient(f, inward=True, ref=None):
    ctr = V(*(sum(p[k] for p in f.V) / len(f.V) for k in range(3)))
    tgt = ref if ref is not None else (V(0, ctr[1] + 30, 0) if inward else V(0, ctr[1], 0))
    d = dot(f.n, tgt - ctr)
    if (d < 0) if inward else (d > 0): f.V = f.V[::-1]; f.n = -f.n
    return f
def seat_tex(rows):
    def fn(c, S, f, depth):
        size = max(abs(S[0][0] - S[2][0]), abs(S[0][1] - S[2][1]))
        if size < 14: return
        c.set_source_rgba(0, 0, 0.1, 0.28); c.set_line_width(max(0.8, size / rows * 0.12))
        for j in range(1, rows):
            p0 = _bil(S, 0, j / rows); p1 = _bil(S, 1, j / rows); c.move_to(*p0); c.line_to(*p1)
        c.stroke()
    return fn
def crowd_tex(seed, rows):
    def fn(c, S, f, depth):
        size = max(abs(S[0][0] - S[2][0]), abs(S[0][1] - S[2][1]))
        if size < 10: return
        r = random.Random(seed); n = int(min(160, size * 0.9)); rad = max(1.0, size / 70)
        cols = [(0.95, 0.95, 0.95), (0.9, 0.2, 0.2), (0.15, 0.3, 0.8), (1.0, 0.8, 0.2), (0.15, 0.15, 0.2), (0.95, 0.55, 0.3)]
        for k in range(n):
            u, w = r.random(), (r.randrange(rows) + 0.5) / rows
            x, y = _bil(S, u, w); c.set_source_rgba(*cols[r.randrange(6)], 0.95); c.arc(x, y - rad, rad, 0, TAU); c.fill()
    return fn
def ad_tex(T):
    def fn(c, S, f, depth):
        size = max(abs(S[0][0] - S[2][0]), abs(S[0][1] - S[2][1]))
        if size < 20: return
        k = int(T * 0.8 + S[0][0] * 0.01) % 3
        c.set_source_rgba(*[(1, 0.85, 0.2), (1, 1, 1), (0.3, 0.9, 1)][k], 0.85); c.set_line_width(max(1, size * 0.03))
        for j in range(3):
            p0 = _bil(S, 0.15 + j * 0.25, 0.5); p1 = _bil(S, 0.25 + j * 0.25, 0.5); c.move_to(*p0); c.line_to(*p1)
        c.stroke()
    return fn
def fin_tex(n):
    def fn(c, S, f, depth):
        size = max(abs(S[0][0] - S[2][0]), abs(S[0][1] - S[2][1]))
        if size < 18: return
        c.set_source_rgba(1, 1, 1, 0.7); c.set_line_width(max(1, size / n * 0.18))
        for j in range(n + 1):
            p0 = _bil(S, j / n, 0); p1 = _bil(S, j / n, 1); c.move_to(*p0); c.line_to(*p1)
        c.stroke()
    return fn
def tri_tex(n, col=(0.35, 0.37, 0.42), a=0.85):
    def fn(c, S, f, depth):
        size = max(abs(S[0][0] - S[2][0]), abs(S[0][1] - S[2][1]))
        if size < 16: return
        c.set_source_rgba(*col, a); c.set_line_width(max(0.8, size / n * 0.06))
        for j in range(n):
            a0, a1 = j / n, (j + 1) / n
            p = [_bil(S, a0, 0), _bil(S, (a0 + a1) / 2, 1), _bil(S, a1, 0)]
            c.move_to(*p[0]); c.line_to(*p[1]); c.line_to(*p[2])
        c.move_to(*_bil(S, 0, 1)); c.line_to(*_bil(S, 1, 1)); c.stroke()
    return fn
def lattice_tex(nu, nv, a=0.55):
    def fn(c, S, f, depth):
        size = max(abs(S[0][0] - S[2][0]), abs(S[0][1] - S[2][1]))
        if size < 14: return
        c.set_source_rgba(0.45, 0.5, 0.58, a); c.set_line_width(max(0.7, size / max(nu, nv) * 0.05))
        for j in range(nu):
            for k in range(nv):
                q = [_bil(S, j / nu, k / nv), _bil(S, (j + 1) / nu, k / nv), _bil(S, (j + 1) / nu, (k + 1) / nv), _bil(S, j / nu, (k + 1) / nv)]
                c.move_to(*q[0]); c.line_to(*q[1]); c.line_to(*q[2]); c.line_to(*q[3]); c.close_path(); c.move_to(*q[0]); c.line_to(*q[2])
        c.stroke()
    return fn

# ------------------------------------------------------------------ surroundings (static, cached)
_G = []
TREES = []; BLOCKS = []; CARS = []
def ground_static():
    if _G: return _G
    for i in range(-10, 10):
        for j in range(-10, 10):
            x0, z0 = i * 70.0, j * 70.0
            _G.append(Face([V(x0, 0, z0), V(x0, 0, z0 + 70), V(x0 + 70, 0, z0 + 70), V(x0 + 70, 0, z0)], jitter(hx("#86c46d"), i * 37 + j, 0.025), outline=False))
    for k in range(NS):                                  # plaza ring around the stadium
        t0, t1 = TS[k], TS[k + 1]
        _G.append(Face([P(t0, 52, 0.03), P(t1, 52, 0.03), P(t1, 88, 0.03), P(t0, 88, 0.03)], PLAZA, outline=False, bias=1, tex=grid_tex(4, 2, a=0.12, dense_cut=6)))
    for (x0, x1, z0, z1) in ((-240, 240, 150, 250), (-240, 240, -250, -150)):   # parking lots
        _G.append(Face([V(x0, 0.04, z0), V(x0, 0.04, z1), V(x1, 0.04, z1), V(x1, 0.04, z0)], ASPH, outline=False, bias=1.5, tex=grid_tex(16, 4, col=(1, 1, 1), a=0.5, lw=1.2, dense_cut=3)))
    for (x0, x1, z0, z1) in ((-700, 700, -300, -282), (300, 318, -700, 700), (-700, 700, 272, 286), (-10, 10, 88, 272), (-10, 10, -282, -88)):   # highway, rail, roads
        col = (0.28, 0.29, 0.32) if x1 - x0 > 30 or z1 - z0 < 30 else (0.36, 0.37, 0.4)
        if x0 == 300: col = (0.5, 0.45, 0.4)
        _G.append(Face([V(x0, 0.06, z0), V(x0, 0.06, z1), V(x1, 0.06, z1), V(x1, 0.06, z0)], col, outline=False, bias=2))
    r = random.Random(7)
    while len(TREES) < 260:
        x, z = r.uniform(-650, 650), r.uniform(-650, 650)
        if abs(x) < 250 and abs(z) < 260: continue
        if -305 < z < -277 or 296 < x < 322 or 268 < z < 290: continue
        TREES.append((x, z, r.uniform(0.8, 1.4), r.randrange(4)))
    for _ in range(46):
        x, z = r.choice([r.uniform(-650, -380), r.uniform(380, 650)]), r.uniform(-650, 650)
        if 296 < x < 330: continue
        BLOCKS.append((x, z, r.uniform(18, 30), r.uniform(18, 30), r.uniform(20, 110), r.randrange(4)))
    for k in range(150):
        lot = k % 2; row = (k // 2) % 6; col_ = (k // 12)
        x = -225 + col_ * 36 + r.uniform(-1, 1); z = (160 + row * 15) * (1 if lot else -1)
        CARS.append((x + r.choice([0, 9, 18]), z, [hx("#e63946"), hx("#f1faee"), hx("#1d3557"), hx("#457b9d"), hx("#2a9d8f"), hx("#adb5bd")][r.randrange(6)]))
    return _G
LEAF = [hx("#3f8f3a"), hx("#4c9a3e"), hx("#2f7d3a"), hx("#5aa646")]
def surroundings(sc, T, night=0.0):
    sc.ground(ground_static())
    rt = cam.rt; R = V(rt[0], 0, rt[2])
    for x, z, s, k in TREES:
        if math.hypot(x - cam.p[0], z - cam.p[2]) > 900: continue
        Pp = V(x, 0, z); h = 9 * s; w = 3 * s
        sc.ground([Face([Pp + R * (w * math.cos(a)) + V(0, h * 0.6 + h * 0.4 * math.sin(a), 0) for a in [TAU * q / 9 for q in range(9)]], LEAF[k], emis=0.45, double=True)])
    F = []
    for x, z, w, d, h, k in BLOCKS:
        col = [hx("#d6dde6"), hx("#c9b8a6"), hx("#a9b8c9"), hx("#e8e2d6")][k]
        F += box(x - w / 2, 0, z - d / 2, x + w / 2, h, z + d / 2, col, sides="tfklr", tex={s: grid_tex(int(w / 4), int(h / 4), col=(0.2, 0.3, 0.45), a=0.35, dense_cut=3) for s in "fklr"})
    for f in F: f.bias = 3
    sc.ground(F)
    for x, z, col in CARS:
        sc.ground([Face(f.V, col, bias=4) for f in box(x - 2.2, 0.05, z - 1, x + 2.2, 1.4, z + 1, col, sides="tfk")])
    for k in range(18):                                  # highway traffic
        u = ((T * 0.03 + k / 18) % 1); x = -700 + 1400 * u if k % 2 else 700 - 1400 * u; z = -295 if k % 2 else -287
        col = [hx("#e63946"), hx("#f1faee"), hx("#1d3557"), hx("#ffb703")][k % 4]
        sc.ground([Face(f.V, col, bias=5) for f in box(x - 2.4, 0.06, z - 1, x + 2.4, 1.5, z + 1, col, sides="tfklr")])
    xt = -700 + ((T * 25) % 1400)                         # commuter train on the rail line
    for car in range(5):
        zc = 700 - ((T * 25 + car * 22) % 1400)
        sc.ground([Face(f.V, f.col, bias=5) for f in box(305, 0.1, zc - 10, 313, 4, zc + 10, (0.92, 0.92, 0.95), sides="tfklr")])

# ------------------------------------------------------------------ build state per line
ORDER_B = ["site", "piles", "pitch", "bowl", "precast", "seats", "ring", "trusses", "panels", "lift"]
def state(nm, i, lt):
    D = TL[i][1] - TL[i][0]; u = clamp(lt / max(0.5, D * 0.85))
    s = dict(site=1, piles=1, pitch=1, t1=1, t2=1, fac=1, seats=1, ring=1, roof=1, truss=1, skel=1, memb=1, opn=0.0, crowd=0.0,
             cranes=0, load=None, rain=0, film=0, wind=0, gold=0, wheels=0)
    if nm in ORDER_B:
        k = ORDER_B.index(nm)
        for key in ("piles", "pitch", "t1", "t2", "fac", "seats", "ring", "roof", "truss", "skel", "memb"): s[key] = 0
        s["cranes"] = 1 if k >= 3 else 0
        done = ORDER_B[:k]
        if "piles" in done: s["piles"] = 1
        if "pitch" in done: s["pitch"] = 1
        if "bowl" in done: s["t1"] = 1; s["t2"] = 0.4
        if "precast" in done: s["t2"] = 1; s["fac"] = 1
        if "seats" in done: s["seats"] = 1
        if "ring" in done: s["ring"] = 1; s["roof"] = 1
        if "trusses" in done: s["truss"] = 1
        if "panels" in done: s["skel"] = 1; s["memb"] = 0.35
        if nm == "site": s["site"] = u
        if nm == "piles": s["piles"] = u
        if nm == "pitch": s["pitch"] = u
        if nm == "bowl": s["t1"] = clamp(u * 1.6); s["t2"] = 0.4 * clamp(u * 1.6 - 0.9) / 0.7 if u > 0.56 else 0
        if nm == "precast": s["t2"] = lerp(0.4, 1, u); s["fac"] = u; s["load"] = ("piece", u)
        if nm == "seats": s["seats"] = u
        if nm == "ring": s["ring"] = clamp(u * 1.5); s["roof"] = clamp(u * 1.5 - 0.5)
        if nm == "trusses": s["truss"] = u
        if nm == "panels": s["skel"] = u; s["memb"] = 0
        if nm == "lift": s["memb"] = lerp(0.35, 1, u); s["load"] = ("panel", u)
        if k < 1: s["piles"] = 0
    if nm == "hook": s["opn"] = ease(clamp((lt - 0.8) / (D - 1.5))); s["crowd"] = 1
    if nm in ("wheels",): s["wheels"] = 1; s["opn"] = 0.15 * ease(u)
    if nm == "motors": s["opn"] = ease(u) * 0.75
    if nm == "door": s["opn"] = 0.75 + 0.25 * ease(u)
    if nm == "sync": s["opn"] = 1 - ease(u)
    if nm == "rain": s["rain"] = 1
    if nm == "film": s["film"] = 1
    if nm == "wind": s["wind"] = 1
    if nm in ("outro", "cta", "sub"):
        s["gold"] = 1; s["crowd"] = 1; tt = TL[i][0] - TL[IDX["outro"]][0] + lt; s["opn"] = ease(clamp((tt - 0.5) / 9))
    return s

# ------------------------------------------------------------------ geometry
def bowl(sc, s, T):
    F = []
    for tier, prof, frac in ((1, TIER1, s["t1"]), (2, TIER2, s["t2"])):
        nseg = int(round(NS * frac))
        for k in range(nseg):
            t0, t1 = TS[k], TS[k + 1]
            seated = k < NS * s["seats"]
            for j in range(len(prof) - 1):
                (d0, y0), (d1, y1) = prof[j], prof[j + 1]
                aisle = k % 8 == 0
                col = (SEAT2 if (k // 8) % 4 == 1 and tier == 2 else SEAT) if seated else CONC
                if aisle and seated: col = (0.75, 0.75, 0.78)
                tex = crowd_tex(k * 13 + j + tier * 1000, 5) if (s["crowd"] and seated and not aisle) else (seat_tex(5) if seated else grid_tex(1, 5, a=0.18, vlines=False, dense_cut=8))
                F.append(orient(Face([P(t0, d0, y0), P(t1, d0, y0), P(t1, d1, y1), P(t0, d1, y1)], jitter(col, k * 7 + j, 0.02), tex=tex)))
            d0, y0 = prof[0]; yb = 0 if tier == 1 else 12.0
            F.append(orient(Face([P(t0, d0, yb), P(t1, d0, yb), P(t1, d0, y0), P(t0, d0, y0)], (0.12, 0.13, 0.16) if (tier == 1 and seated) else CONC_D,
                                 emis=0.5 if (tier == 1 and seated) else 0, tex=ad_tex(T) if (tier == 1 and seated) else None), ref=V(0, y0, 0)))
            if tier == 1:
                F.append(orient(Face([P(t0, 23, 12.0), P(t1, 23, 12.0), P(t1, 26, 12.0), P(t0, 26, 12.0)], CONC)))
            else:
                F.append(orient(Face([P(t0, 50, 35.0), P(t1, 50, 35.0), P(t1, 50, FAC_H), P(t0, 50, FAC_H)], CONC_D), ref=V(0, 37, 0)))
    nf = int(round(NS * s["fac"]))
    for k in range(nf):
        t0, t1 = TS[k], TS[k + 1]
        F.append(orient(Face([P(t0, FAC_D, 0), P(t1, FAC_D, 0), P(t1, FAC_D, FAC_H), P(t0, FAC_D, FAC_H)], jitter(GLASS, k, 0.03), tex=fin_tex(3), spec=0.6), inward=False))
        F.append(orient(Face([P(t0, 50, FAC_H), P(t1, 50, FAC_H), P(t1, FAC_D, FAC_H), P(t0, FAC_D, FAC_H)], CONC)))
    sc.faces(F)
def roof_fixed(sc, s, night=0.0):
    F = []
    nr = int(round(NS * s["ring"]))
    for k in range(nr):
        t0, t1 = TS[k], TS[k + 1]
        F.append(orient(Face([P(t0, FAC_D - 1, FAC_H), P(t1, FAC_D - 1, FAC_H), P(t1, FAC_D + 3, FAC_H), P(t0, FAC_D + 3, FAC_H)], STEEL_D)))
        F.append(orient(Face([P(t0, FAC_D + 3, FAC_H - 3), P(t1, FAC_D + 3, FAC_H - 3), P(t1, FAC_D + 3, FAC_H + 2.5), P(t0, FAC_D + 3, FAC_H + 2.5)], STEEL, tex=tri_tex(3)), inward=False))
    nf = int(round(NS * s["roof"]))
    for k in range(nf):
        t0, t1 = TS[k], TS[k + 1]
        yi, yo = 44.0, FAC_H + 2.5
        F.append(orient(Face([P(t0, ROOF_IN, yi), P(t1, ROOF_IN, yi), P(t1, ROOF_OUT, yo), P(t0, ROOF_OUT, yo)], MEMB, tex=lattice_tex(2, 3, 0.25), spec=0.5)))
        F.append(orient(Face([P(t0, ROOF_IN, yi - 2.5), P(t1, ROOF_IN, yi - 2.5), P(t1, ROOF_OUT, yo - 2.5), P(t0, ROOF_OUT, yo - 2.5)], (0.55, 0.58, 0.63), tex=lattice_tex(2, 3, 0.6)), inward=False, ref=V(0, 120, 0)))
        F.append(orient(Face([P(t0, ROOF_IN, yi - 2.5), P(t1, ROOF_IN, yi - 2.5), P(t1, ROOF_IN, yi), P(t0, ROOF_IN, yi)], STEEL_D), ref=V(0, 43, 0)))
    sc.faces(F)
    if night > 0 and nf:
        for k in range(0, NS, 4):
            Pp = P(TS[k], ROOF_IN + 1, 41.0)
            sc.sprite(Pp, lambda c_, sx, sy, sp: (glow(c_, sx, sy, max(14, 4 * sp), (1.0, 0.95, 0.8), 0.8 * night), ell(c_, sx, sy, max(2, 0.5 * sp), fill=WHITE, line=None)), bias=4)
def trusses(sc, s):
    F = []; L = []
    for zs in (-1, 1):
        zc = zs * TRUSS_Z; ext = TRUSS_X * s["truss"]
        if ext < 2: continue
        F += box(-ext, TRUSS_Y0, zc - 2.5, ext, TRUSS_Y1, zc + 2.5, STEEL, sides="tbfk", tex={"f": tri_tex(int(ext / 6)), "k": tri_tex(int(ext / 6))})
        L.append(([V(-ext, TRUSS_Y1 + 0.2, zc - 1.2), V(ext, TRUSS_Y1 + 0.2, zc - 1.2)], (0.25, 0.25, 0.3), 0.25))
        L.append(([V(-ext, TRUSS_Y1 + 0.2, zc + 1.2), V(ext, TRUSS_Y1 + 0.2, zc + 1.2)], (0.25, 0.25, 0.3), 0.25))
        for cx in (120, 165, 210):
            if cx > ext: continue
            for sx in (-1, 1):
                F += box(sx * cx - 1.8, 0, zc - 1.8, sx * cx + 1.8, TRUSS_Y0, zc + 1.8, STEEL, tex={q: tri_tex(8, a=0.6) for q in "fklr"})
    sc.faces(F)
    for pts, col, w in L: sc.line3(pts, col, w, 1.0, bias=1)
def panels(sc, s, T):
    o = s["opn"]; F = []; skel = s["skel"]; memb = s["memb"]
    if skel <= 0: return
    nx, nz = 6, 8
    film = s["film"]
    for sgn in (-1, 1):
        x_in = sgn * PAN_SHIFT * o; x_out = sgn * (PAN_X + PAN_SHIFT * o)
        xs = [x_in + (x_out - x_in) * q / nx for q in range(nx + 1)]; zs = [-PAN_Z + 2 * PAN_Z * q / nz for q in range(nz + 1)]
        order = sorted([(a, b) for a in range(nx) for b in range(nz)], key=lambda ab: abs(ab[1] - nz / 2 + 0.5) + ab[0] * 0.7)
        nm_ = int(round(len(order) * memb)); covered = set(order[:nm_])
        nk = int(round(len(order) * skel)); shown = set(order[:nk])
        for a in range(nx):
            for b in range(nz):
                if (a, b) not in shown: continue
                x0, x1, z0, z1 = xs[a], xs[a + 1], zs[b], zs[b + 1]
                q = [V(x0, pan_top(z0), z0), V(x1, pan_top(z0), z0), V(x1, pan_top(z1), z1), V(x0, pan_top(z1), z1)]
                if (a, b) in covered:
                    F.append(orient(Face(q, MEMB if not film else hx("#dff1ff"), alpha=0.5 if film else 1.0, tex=lattice_tex(2, 2, 0.35 if not film else 0.6), spec=1.0), ref=V((x0 + x1) / 2, 200, 0)))
                else:
                    F.append(orient(Face(q, (0.7, 0.74, 0.8), alpha=0.35, tex=lattice_tex(2, 2, 0.9), outline=True), ref=V((x0 + x1) / 2, 200, 0)))
                qb = [p - V(0, 3, 0) for p in q]
                F.append(orient(Face(qb, (0.5, 0.53, 0.58) if not film else (0.85, 0.92, 1.0), alpha=(1.0 if not film else 0.35) if (a, b) in covered else 0.35, tex=lattice_tex(2, 2, 0.7), emis=0.5 if film else 0), ref=V((x0 + x1) / 2, -200, 0)))
        for zz in (-PAN_Z, PAN_Z):                    # side fascia over the rails
            for a in range(nx):
                x0, x1 = xs[a], xs[a + 1]
                F.append(Face([V(x0, pan_top(zz) - 3, zz), V(x1, pan_top(zz) - 3, zz), V(x1, pan_top(zz), zz), V(x0, pan_top(zz), zz)], STEEL, tex=tri_tex(3), double=True))
        for xx, edge in ((x_in, True), (x_out, False)):
            for b in range(nz):
                z0, z1 = zs[b], zs[b + 1]
                F.append(Face([V(xx, pan_top(z0) - 3, z0), V(xx, pan_top(z1) - 3, z1), V(xx, pan_top(z1), z1), V(xx, pan_top(z0), z0)], STEEL if not edge else (0.92, 0.3, 0.25), tex=tri_tex(2), double=True))
        if s["wheels"] or s.get("bogies"):
            for zz in (-PAN_Z, PAN_Z):
                for q in range(9):
                    bx = x_in + (x_out - x_in) * (q + 0.5) / 9
                    F += box(bx - 1.6, TRUSS_Y1 + 0.2, zz - 1.4, bx + 1.6, TRUSS_Y1 + 1.4, zz + 1.4, (0.95, 0.75, 0.15))
                    for wx in (bx - 1.0, bx + 1.0):
                        for wz in (zz - 1.2, zz + 1.2):
                            F += cyl(wx, TRUSS_Y1 + 0.75, wz - 0.18, 0.55, 0.36, (0.3, 0.3, 0.33), n=12, axis="z")
                            ang = -T * 3.0 * sgn
                            sc.line3([V(wx + 0.5 * math.cos(ang), TRUSS_Y1 + 0.75 + 0.5 * math.sin(ang), wz + 0.2 * (1 if wz > zz else -1)),
                                      V(wx - 0.5 * math.cos(ang), TRUSS_Y1 + 0.75 - 0.5 * math.sin(ang), wz + 0.2 * (1 if wz > zz else -1))], (0.9, 0.9, 0.9), 0.08, 1.0, bias=0.5)
    sc.faces(F)
def pitch(sc, s):
    p = s["pitch"]; G_ = []
    stage = 4 if p >= 1 else int(p * 4)
    cols = [(0.55, 0.42, 0.3), (0.62, 0.62, 0.62), (0.62, 0.62, 0.62), (0.86, 0.78, 0.58)]
    X, Z = 58.0, 40.0
    if stage < 4:
        G_.append(Face([V(-X, 0.08, -Z), V(-X, 0.08, Z), V(X, 0.08, Z), V(X, 0.08, -Z)], cols[stage], outline=False, bias=2, tex=grid_tex(6, 4, a=0.15, dense_cut=6)))
        sc.ground(G_)
        if stage >= 2:
            for q in range(-12, 13):
                z = q * 3.2; col = (0.9, 0.25, 0.2) if q % 2 else (0.2, 0.5, 0.95)
                if stage == 3 and q % 3: continue
                sc.line3([V(-X + 2, 0.15, z), V(X - 2, 0.15, z)], col, 0.25, 1.0, bias=-10)
        return
    for q in range(16):
        x0 = -X + q * (2 * X / 16); x1 = x0 + 2 * X / 16
        G_.append(Face([V(x0, 0.08, -Z), V(x0, 0.08, Z), V(x1, 0.08, Z), V(x1, 0.08, -Z)], GRASS1 if q % 2 else GRASS2, outline=False, bias=2))
    def strip(a, b, w=0.22):
        d = norm(b - a); n = V(-d[2], 0, d[0]) * w
        G_.append(Face([a - n, b - n, b + n, a + n], WHITE, outline=False, bias=3, double=True))
    x, z = 52.5, 34.0
    for a, b in (((-x, -z), (x, -z)), ((x, -z), (x, z)), ((x, z), (-x, z)), ((-x, z), (-x, -z)), ((0, -z), (0, z)),
                 ((-x, -20), (-x + 16.5, -20)), ((-x + 16.5, -20), (-x + 16.5, 20)), ((-x + 16.5, 20), (-x, 20)),
                 ((x, -20), (x - 16.5, -20)), ((x - 16.5, -20), (x - 16.5, 20)), ((x - 16.5, 20), (x, 20))):
        strip(V(a[0], 0.1, a[1]), V(b[0], 0.1, b[1]))
    for q in range(20):
        a0, a1 = TAU * q / 20, TAU * (q + 1) / 20
        strip(V(9.15 * math.cos(a0), 0.1, 9.15 * math.sin(a0)), V(9.15 * math.cos(a1), 0.1, 9.15 * math.sin(a1)))
    sc.ground(G_)
    for gx in (-x, x):                                   # goals
        sgn = 1 if gx > 0 else -1
        sc.line3([V(gx, 0, -3.66), V(gx, 2.44, -3.66), V(gx, 2.44, 3.66), V(gx, 0, 3.66)], WHITE, 0.15, 1.0)
        sc.face(Face([V(gx, 0, -3.66), V(gx + sgn * 2, 0, -3.66), V(gx + sgn * 2, 0, 3.66), V(gx, 0, 3.66)], WHITE, alpha=0.25, double=True, outline=False))
def piles(sc, s, T):
    n = s["piles"]
    if n <= 0 or s["t1"] > 0: return
    F = []; pts = []
    for d in (6, 20, 36, 49):
        for k in range(0, NS, 2): pts.append(P(TS[k], d, 0))
    m = int(len(pts) * n)
    for q, Pp in enumerate(pts[:m]):
        F += cyl(Pp[0], -0.2, Pp[2], 0.7, 1.4, CONC_D, n=6)
    sc.faces(F)
    for r in range(3):                                   # drilling rigs moving round the ring
        q = min(len(pts) - 1, m + r * 9); Pp = pts[q]
        F2 = box(Pp[0] - 2.5, 0, Pp[2] - 1.8, Pp[0] + 2.5, 2.2, Pp[2] + 1.8, hx("#f4a300"))
        sc.faces(F2)
        sc.line3([Pp + V(0, 2.2, 0), Pp + V(0, 20, 0)], (0.85, 0.6, 0.1), 0.5, 1.0)
        sc.line3([Pp + V(0, 20, 0), Pp + V(0, 2.2, -1.7)], (0.3, 0.3, 0.3), 0.15, 1.0)
        sc.line3([Pp + V(0, 2.2, 0), Pp + V(0, 0.2 - 0.3 * math.sin(T * 9 + r), 0)], (0.25, 0.25, 0.28), 0.35, 1.0)
def site(sc, s, T):
    if s["t1"] > 0: return
    pts = [P(t, FAC_D, 0.2) for t in TS]
    m = max(2, int(len(pts) * s["site"]))
    for k in range(0, m - 1, 2): sc.line3([pts[k], pts[k + 1]], (1.0, 0.5, 0.1), 0.7, 1.0, bias=-5)
    for k in range(0, m, 8): sc.faces(box(pts[k][0] - 0.3, 0, pts[k][2] - 0.3, pts[k][0] + 0.3, 1.6, pts[k][2] + 0.3, (1.0, 0.5, 0.1)))
def crane(sc, x, z, h, yaw, T, load=None, k=0):
    F = box(x - 1.3, 0, z - 1.3, x + 1.3, h, z + 1.3, hx("#ffc300"), sides="fklr", tex={q: tri_tex(int(h / 3), a=0.7) for q in "fklr"})
    F += box(x - 2.0, h, z - 2.0, x + 2.0, h + 3, z + 2.0, hx("#ffc300"))
    sc.faces(F)
    jx, jz = math.cos(yaw), math.sin(yaw); J = 62
    sc.line3([V(x, h + 2.5, z), V(x + jx * J, h + 2.5, z + jz * J)], hx("#ffc300"), 1.2, 1.0)
    sc.line3([V(x, h + 2.5, z), V(x - jx * 18, h + 2.5, z - jz * 18)], hx("#ffc300"), 1.2, 1.0)
    sc.faces(box(x - jx * 18 - 2, h + 0.5, z - jz * 18 - 2, x - jx * 18 + 2, h + 3.5, z - jz * 18 + 2, (0.5, 0.5, 0.52)))
    sc.line3([V(x, h + 9, z), V(x + jx * J, h + 2.5, z + jz * J)], (0.3, 0.3, 0.3), 0.12, 1.0)
    sc.line3([V(x, h + 9, z), V(x - jx * 18, h + 2.5, z - jz * 18)], (0.3, 0.3, 0.3), 0.12, 1.0)
    tr = 0.55 + 0.25 * math.sin(T * 0.3 + k); hx_, hz_ = x + jx * J * tr, z + jz * J * tr
    hy = h - 8 - (load[1] if load else 10)
    sc.line3([V(hx_, h + 2.5, hz_), V(hx_, hy, hz_)], (0.2, 0.2, 0.22), 0.1, 1.0)
    if load:
        kind, _ = load
        if kind == "piece": sc.faces(box(hx_ - 5, hy - 2.6, hz_ - 2, hx_ + 5, hy, hz_ + 2, CONC))
        else: sc.faces([orient(Face([V(hx_ - 8, hy, hz_ - 8), V(hx_ + 8, hy, hz_ - 8), V(hx_ + 8, hy, hz_ + 8), V(hx_ - 8, hy, hz_ + 8)], (0.7, 0.74, 0.8), tex=lattice_tex(2, 2, 0.9), double=True), ref=V(hx_, 300, hz_))])
def cranes(sc, s, T):
    if not s["cranes"]: return
    ld = s["load"]
    crane(sc, 0, 128, 82, -1.75 + 0.3 * math.sin(T * 0.15), T, load=(ld[0], 6 + 22 * (1 - ld[1])) if ld else None, k=0)
    crane(sc, -150, -40, 86, 0.25 + 0.2 * math.sin(T * 0.2 + 1), T, load=None, k=1)
    crane(sc, 150, 45, 84, 3.4 + 0.2 * math.sin(T * 0.17 + 2), T, load=(ld[0], 10 + 20 * (1 - ld[1])) if ld and ld[0] == "panel" else None, k=2)

def rain_fx(sc, T):
    r = random.Random(4)
    for k in range(70):                                   # water rolling off the curved roof to the gutters
        x = r.uniform(-90, 90); side = r.choice([-1, 1]); u = (T * 0.5 + r.random()) % 1
        z = side * PAN_Z * u
        sc.sprite(V(x, pan_top(z) + 0.4, z), lambda c_, sx, sy, sp: ell(c_, sx, sy, max(2, 0.6 * sp), max(1.5, 0.35 * sp), fill=hx("#9fd3ff"), line=None, a=0.9), bias=6)
    for zz in (-PAN_Z, PAN_Z):
        sc.line3([V(-96, pan_top(zz) - 3.2, zz), V(96, pan_top(zz) - 3.2, zz)], hx("#4aa3ff"), 0.9, 0.9, bias=6)

# ------------------------------------------------------------------ cameras
def cams(nm, i, lt, s):
    D = TL[i][1] - TL[i][0]; u = clamp(lt / max(1.0, D))
    C = {
        "hook": (V(0, 22, 0), 0.55 + 0.25 * u, 0.55, 360),
        "site": (V(0, 0, 0), 0.3 + 0.1 * u, 1.05, 640),
        "piles": (V(-30, 0, 20), 0.8 + 0.2 * u, 0.42, 180),
        "pitch": (V(0, 0, 0), 0.45 + 0.15 * u, 0.85, 175),
        "bowl": (V(0, 12, 0), 0.9 + 0.35 * u, 0.55, 300),
        "precast": (V(30, 26, 75), 0.35 + 0.2 * u, 0.22, 120),
        "seats": (V(0, 16, -66), 0.05 + 0.25 * u, 0.12, 78),
        "ring": (V(0, 40, 0), 1.05 + 0.25 * u, 0.48, 330),
        "trusses": (V(0, 46, 0), 1.35 + 0.15 * u, 0.32, 360),
        "panels": (V(40, 54, 0), 0.75 + 0.2 * u, 0.5, 170),
        "lift": (V(-20, 50, 20), 0.35 + 0.25 * u, 0.3, 210),
        "ask": (V(0, 45, 0), 0.7 + 0.1 * u, 0.42, 320),
        "wheels": (V(40 + 15.6 * s["opn"], TRUSS_Y1 + 1.0, PAN_Z), 1.0 + 0.1 * u, 0.1, 34),
        "motors": (V(0, 40, 0), 0.5 + 0.15 * u, 0.62, 380),
        "door": (V(0, 40, 0), 0.65 + 0.1 * u, 0.66, 380),
        "sync": (V(0, 40, 0), 0.02, 1.25, 430),
        "rain": (V(0, 50, 0), 0.85 + 0.1 * u, 0.32, 250),
        "film": (V(0, 42, 0), 0.4 + 0.2 * u, -0.62, 62),
        "wind": (V(150, 47, 80), 0.75 + 0.15 * u, 0.18, 95),
    }
    if nm in C: return C[nm]
    tt = TL[i][0] - TL[IDX["outro"]][0] + lt
    return (V(0, 20, 0), 0.35 + 0.02 * tt, 0.42 + 0.004 * tt, 360)

# ------------------------------------------------------------------ 2D overlays
def pt(Pp):
    p = cam.proj(Pp); return (clamp(p[0], 260, VW - 260), clamp(p[1], 560, 1220)) if p else None
def piles_inset(c, lt, i):
    a = prog(lt, F_(i, 0.3), 0.4)
    if a <= 0: return
    x0, y0, w, h = 120, 940, VW - 240, 300
    rrect(c, x0, y0, w, h, 30, fill=hx("#8d6e63"), lw=6, a=a)
    rrect(c, x0, y0 + h * 0.66, w, h * 0.34, 0, fill=hx("#6c757d"), line=None, a=a)
    text(c, "SOFT GROUND", x0 + 30, y0 + 40, 32, WHITE, font=FONT_T, anchor="l", bold=False, a=a)
    text(c, "SOLID ROCK", x0 + 30, y0 + h - 40, 32, WHITE, font=FONT_T, anchor="l", bold=False, a=a)
    dep = clamp((lt - F_(i, 0.35)) / F_(i, 0.4))
    for k in range(6):
        px = x0 + 330 + k * 90; ph = (h * 0.66 + 26) * clamp(dep * 1.4 - k * 0.08)
        rrect(c, px - 14, y0 - 20, 28, ph + 20, 4, fill=CONC, lw=3, a=a)
def pitch_inset(c, lt, i):
    a = prog(lt, F_(i, 0.15), 0.4)
    if a <= 0: return
    layers = [("GRASS", GRASS1), ("SAND", hx("#e9d8a6")), ("PIPES", hx("#adb5bd")), ("GRAVEL", hx("#8d99ae"))]
    x0, y0, w = 140, 930, VW - 280; hh = 82
    for k, (nm, col) in enumerate(layers):
        b = prog(lt, F_(i, 0.18 + 0.12 * (3 - k)), 0.3)
        if b <= 0: continue
        y = y0 + k * hh; rrect(c, x0, y, w, hh, 14, fill=col, lw=4, a=a * b)
        text(c, nm, x0 + 30, y + hh / 2, 36, OUT if k != 3 else WHITE, font=FONT_T, anchor="l", bold=False, a=b)
        if nm == "PIPES":
            for q in range(5): ell(c, x0 + 330 + q * 110, y + hh / 2, 22, fill=(hx("#e63946") if q % 2 else hx("#457b9d")), lw=3, a=b)
def sight_inset(c, lt, i):
    a = prog(lt, F_(i, 0.45), 0.4)
    if a <= 0: return
    c.save(); c.translate(0, -180)
    panel(c, 110, 1080, VW - 220, 360, a)
    for k in range(5):
        x, y = 260 + k * 140, 1370 - k * 55
        poly(c, [(x - 70, y), (x + 70, y), (x + 70, y + 55 * (5 - k)), (x - 70, y + 55 * (5 - k))], fill=CONC, lw=3, a=a) if False else rrect(c, x - 70, y, 140, 1420 - y, 4, fill=CONC, lw=3, a=a)
        ell(c, x, y - 34, 22, fill=hx("#f1c27d"), lw=3, a=a); rrect(c, x - 20, y - 14, 40, 14, 4, fill=SEAT, line=None, a=a)
        c.set_source_rgba(*GREEN, a); c.set_line_width(4); c.set_dash([10, 8]); c.move_to(x, y - 34); c.line_to(170, 1400); c.stroke(); c.set_dash([])
    text(c, "PITCH", 170, 1420, 30, OUT, font=FONT_T, bold=False, a=a); c.restore()
def tri_inset(c, lt, i, T):
    a = prog(lt, F_(i, 0.3), 0.4)
    if a <= 0: return
    c.save(); c.translate(0, -190)
    panel(c, 110, 1060, VW - 220, 400, a)
    sq = 0.35 * math.sin(T * 3) * prog(lt, F_(i, 0.45), 0.3)
    x, y, s_ = 330, 1260, 110
    poly(c, [(x - s_ + sq * 120, y - s_), (x + s_ + sq * 120, y - s_), (x + s_, y + s_), (x - s_, y + s_)], fill=None, line=RED, lw=10, a=a)
    check(c, x, y + 175, 38 * a, False)
    x2 = 750; poly(c, [(x2, y - s_ - 10), (x2 + s_ + 10, y + s_), (x2 - s_ - 10, y + s_)], fill=None, line=GREEN, lw=10, a=a)
    check(c, x2, y + 175, 38 * a, True); c.restore()
def bars(c, lt, i, o):
    a = prog(lt, F_(i, 0.1), 0.4)
    if a <= 0: return
    rrect(c, 110, 980, VW - 220, 280, 30, fill=(0.06, 0.08, 0.14), line=GOLD, lw=6, a=0.92 * a)
    for k, lab in enumerate(("LEFT", "RIGHT")):
        y = 1060 + k * 110
        text(c, lab, 150, y, 40, WHITE, font=FONT_T, anchor="l", bold=False, a=a)
        rrect(c, 340, y - 26, 560, 52, 26, fill=(0.2, 0.22, 0.3), line=None, a=a)
        rrect(c, 340, y - 26, max(52, 560 * (1 - o)), 52, 26, fill=GREEN, line=None, a=a)
    check(c, VW - 160, 1115, 44 * a, True)
def padlock(c, x, y, s, a=1.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.set_source_rgba(*OUT, a); c.set_line_width(14); c.arc(0, -30, 34, math.pi, 0); c.stroke()
    rrect(c, -55, -30, 110, 90, 16, fill=GOLD, lw=6, a=a); ell(c, 0, 10, 10, fill=OUT, line=None, a=a)
    c.restore()

STEPS = {"site": (1, "THE RIGHT PLACE"), "piles": (2, "DEEP PILES"), "pitch": (3, "A LIVING PITCH"), "bowl": (4, "THE BOWL"),
         "precast": (5, "GIANT BLOCKS"), "seats": (6, "50,000 SEATS"), "ring": (7, "STEEL RING"), "trusses": (8, "GIANT RAILS"),
         "panels": (9, "STEEL TRIANGLES"), "lift": (9, "STEEL TRIANGLES"), "wheels": (10, "WHEELS"), "motors": (11, "MOTORS"),
         "door": (11, "MOTORS"), "sync": (12, "COMPUTER CONTROL"), "rain": (13, "RAIN GUTTERS"), "film": (14, "SEE-THROUGH ROOF"),
         "wind": (15, "WIND LOCKS")}
def overlays(c, T, i, lt, nm, s):
    words = META[i]["words"]
    def at(k): return words[min(k, len(words) - 1)][1]
    if nm in STEPS: stepper(c, STEPS[nm][0], STEPS[nm][1], lt if nm not in ("lift", "door") else 1.0)
    if nm == "hook":
        title(c, "HOW TO BUILD A", VW / 2, 230, 74, WHITE, pop=prog(lt, 0.0, 0.4))
        title(c, "STADIUM", VW / 2, 345, 130, GOLD, pop=prog(lt, 0.15, 0.4))
        title(c, "WITH A ROOF THAT OPENS", VW / 2, 450, 56, WHITE, pop=prog(lt, 0.3, 0.4))
        p = prog(lt, at(5), 0.35)
        if p > 0: label(c, "= 20 JUMBO JETS", VW / 2, 1150, 60, col=OUT, bg=GOLD, pop=p)
        p = prog(lt, at(10), 0.35)
        if p > 0: label(c, "OPENS IN ~15 MIN", VW / 2, 1240, 52, col=WHITE, bg=BLUE, pop=p)
    elif nm == "site":
        for txt, Pp, w in (("HIGHWAY", V(-150, 0, -291), 10), ("TRAIN", V(309, 0, 80), 12)):
            q = pt(Pp); p = prog(lt, at(w), 0.35)
            if q and p > 0: label(c, txt, q[0], q[1] - 70, 46, col=WHITE, bg=BLUE, pop=p)
    elif nm == "piles": piles_inset(c, lt, i)
    elif nm == "pitch": pitch_inset(c, lt, i)
    elif nm == "bowl": sight_inset(c, lt, i)
    elif nm == "precast":
        p = prog(lt, at(7), 0.35)
        if p > 0: label(c, "MADE IN A FACTORY", VW / 2, 1230, 54, col=OUT, bg=GOLD, pop=p)
    elif nm == "seats":
        n = int(50000 * ease(clamp(lt / max(0.5, F_(i, 0.8)))))
        p = prog(lt, 0.2, 0.3)
        if p > 0:
            c.save(); c.translate(VW / 2, 1180); k_ = pop_k(p); c.scale(k_, k_)
            rrect(c, -330, -100, 660, 200, 50, fill=(0.06, 0.08, 0.14), line=GOLD, lw=8, a=0.92)
            text(c, f"{n:,}", 0, -10, 110, GOLD, font=FONT_T, bold=False, stroke=OUT, sw=8); text(c, "SEATS", 0, 62, 36, WHITE, font=FONT_T, bold=False); c.restore()
    elif nm == "ring":
        q = pt(P(0.7, FAC_D + 3, FAC_H + 2)); p = prog(lt, at(9), 0.35)
        if q and p > 0: label(c, "STEEL RING", q[0], q[1] - 90, 52, col=WHITE, bg=BLUE, pop=p)
    elif nm == "trusses":
        q = pt(V(0, TRUSS_Y1, TRUSS_Z)); p = prog(lt, at(17), 0.35)
        if q and p > 0: label(c, "THE RAILS", q[0], q[1] - 110, 56, col=WHITE, bg=BLUE, pop=p)
    elif nm == "panels": tri_inset(c, lt, i, T)
    elif nm == "ask":
        p = prog(lt, 0.1, 0.3)
        if p > 0: title(c, "?", VW / 2, 1150, 220, GOLD, pop=p)
    elif nm == "wheels":
        p = prog(lt, at(6), 0.35)
        if p > 0: label(c, "STEEL WHEELS", VW / 2, 1240, 58, col=OUT, bg=GOLD, pop=p)
    elif nm == "motors":
        p = prog(lt, at(1), 0.35)
        if p > 0:
            for k in (-1, 1): arrow2d(c, VW / 2 + k * 250, 1090, 140 * pop_k(p), GREEN, 0 if k > 0 else math.pi)
            bolt(c, VW / 2, 1090, 60 * pop_k(p))
        p = prog(lt, at(7), 0.35)
        if p > 0: label(c, "SLOWER THAN WALKING", VW / 2, 1230, 50, col=WHITE, bg=BLUE, pop=p)
    elif nm == "door":
        p = prog(lt, 0.2, 0.3)
        if p > 0: title(c, "SLIDING DOOR!", VW / 2, 1180, 96, GOLD, pop=p)
    elif nm == "sync": bars(c, lt, i, s["opn"])
    elif nm == "rain":
        q = pt(V(-40, pan_top(PAN_Z) - 3, PAN_Z)); p = prog(lt, at(14), 0.35)
        if q and p > 0: label(c, "GUTTER", q[0], q[1] + 100, 52, col=WHITE, bg=BLUE, pop=p)
    elif nm == "film":
        p = prog(lt, at(8), 0.35)
        if p > 0: label(c, "CLEAR FILM", VW / 2, 1240, 58, col=OUT, bg=GOLD, pop=p)
    elif nm == "wind":
        r = random.Random(int(T * 6)); c.set_line_width(5); c.set_line_cap(cairo.LINE_CAP_ROUND)
        for k in range(12):
            y = r.uniform(500, 1500); x = (r.uniform(0, VW) + T * 900) % (VW + 300) - 150
            c.set_source_rgba(1, 1, 1, 0.55); c.move_to(x, y); c.curve_to(x + 80, y - 20, x + 160, y + 20, x + 260, y); c.stroke()
        p = prog(lt, at(10), 0.35)
        if p > 0: padlock(c, VW / 2, 1060, 1.4 * pop_k(p)); label(c, "LOCKED", VW / 2, 1220, 56, col=WHITE, bg=RED, pop=p)
    elif nm == "outro":
        title(c, "STADIUM ROOF", VW / 2, 250, 100, GOLD, pop=prog(lt, 0.0, 0.4))
        items = [("DEEP PILES", 0), ("A CONCRETE BOWL", 2), ("STEEL TRIANGLES", 5), ("WHEELS ON RAILS", 8)]
        for k, (t_, w) in enumerate(items):
            p = prog(lt, at(w), 0.3)
            if p <= 0: continue
            y = 440 + k * 110; check(c, 200, y, 36 * pop_k(p), True); text(c, t_, 260, y, 58, WHITE, font=FONT_T, anchor="l", bold=False, stroke=OUT, sw=9, a=p)
    elif nm == "cta": cta_vertical(c, T, lt, words, "ISLAND", "CANAL LOCK", "in the middle of the sea", "ships climb a mountain", 8, 17, 15, 25)
    elif nm == "sub":
        title(c, "SEE YOU IN", VW / 2, 330, 90, WHITE, pop=prog(lt, 0.0, 0.4)); title(c, "THE NEXT BUILD!", VW / 2, 450, 96, GOLD, pop=prog(lt, 0.2, 0.4))
        like_sub(c, VW / 2, 860, prog(lt, at(0), 0.35), prog(lt, at(2), 0.35), T)
    if nm != "cta": subtitles(c, T, i, lt, y=SUB_Y, size=54)

# ------------------------------------------------------------------ frame
def frame(c, f):
    T = f / FPS; i = line_at(T); nm = ORDER[i]; lt = T - TL[i][0]
    s = state(nm, i, lt)
    t, yaw, pitch_, dist = cams(nm, i, lt, s)
    cam.orbit(t, yaw, pitch_, dist)
    gold, rain = s["gold"], s["rain"]
    top = lc(lc((0.22, 0.45, 0.85), (0.25, 0.25, 0.5), gold), (0.42, 0.46, 0.55), rain)
    mid = lc(lc((0.52, 0.72, 0.94), (0.9, 0.55, 0.42), gold), (0.6, 0.63, 0.68), rain)
    hor = lc(lc((0.86, 0.91, 0.95), (1.0, 0.74, 0.48), gold), (0.75, 0.77, 0.8), rain)
    sun = lc((-0.5, 0.62, 0.6), (0.9, 0.25, 0.3), gold)
    sky(c, cam, top, mid, hor, sun_dir=sun if not rain else None, sun_col=lc((1, 0.95, 0.8), (1, 0.62, 0.32), gold))
    mountains(c, cam, hor); clouds(c, cam, T, a=0.85, dark=0.6 * rain)
    sc = Scene(cam, light=sun, amb=0.5 + 0.1 * rain, fog=hor, fog_d=0.0006, sun=lc(lc((1.0, 0.97, 0.9), (1.0, 0.75, 0.55), gold), (0.75, 0.78, 0.85), rain), shadow_a=0.25 * (1 - rain))
    surroundings(sc, T)
    pitch(sc, s); site(sc, s, T); piles(sc, s, T)
    bowl(sc, s, T); roof_fixed(sc, s, night=gold * 0.7); trusses(sc, s); panels(sc, s, T); cranes(sc, s, T)
    if rain: rain_fx(sc, T)
    sc.render(c)
    if gold: sun_rays(c, cam, sun, 0.7, T)
    if s["film"]:
        g = cairo.LinearGradient(0, 0, 0, VH); g.add_color_stop_rgba(0, 1, 0.97, 0.8, 0.35); g.add_color_stop_rgba(1, 1, 0.97, 0.8, 0)
        c.set_source(g); c.paint()
    if rain:
        r = random.Random(7); c.set_line_width(2)
        for k in range(260):
            x = (r.uniform(0, VW + 200) - T * 200) % (VW + 200) - 100; y = (r.uniform(0, VH) + T * 1500 * r.uniform(0.8, 1.2)) % (VH + 100) - 50
            c.move_to(x, y); c.line_to(x - 8, y + 38)
        c.set_source_rgba(0.8, 0.85, 0.95, 0.45); c.stroke()
    vignette(c, 0.3)
    overlays(c, T, i, lt, nm, s)

if __name__ == "__main__":
    main(frame)
