"""How to Turn Seawater into Drinking Water - vertical 3D explainer (1080x1920).   AUDIO=<dir> python3 water.py stills all 0.6 | render"""
import os, sys
os.environ.setdefault("ENGINE_SIZE", "1080x1920")
HERE = os.path.dirname(os.path.abspath(__file__)); EXPL = os.path.dirname(HERE); ROOT = os.path.dirname(EXPL)
sys.path.insert(0, ROOT); sys.path.insert(0, EXPL); sys.path.insert(0, HERE)
from engine import *
from engine import _bil
from world import sky, mountains, clouds, vignette, sun_rays
from cta import like_sub
from common2d import stepper, check, bolt, panel, cta_vertical, widx, wat
from script import LINES
AUDIO = os.environ.get("AUDIO", "/tmp/claude-0/s/512809031977/scratchpad/water/audio")

NAMES = [l[2] for l in LINES]
PAD = {i: 0.45 for i in range(len(LINES))}
for nm in ("hook", "pumps", "membrane", "brine", "drink", "outro", "cta"): PAD[NAMES.index(nm)] = 0.8
PAD[len(LINES) - 1] = 2.5
META, TL, TOTAL, ORDER = setup(LINES, os.path.join(AUDIO, "lines.json"), PAD, start=0.4)
IDX = {n: k for k, n in enumerate(ORDER)}
cam = Cam(fov=60)
SUB_Y = VH - 560

# ------------------------------------------------------------------ palette
SEA = hx("#1f8fb8"); SEA_D = hx("#16719a"); BED = hx("#c2a878"); BED_D = hx("#8f7a55"); SAND = hx("#ecd9a8"); LAND = hx("#d8cfb4"); GRASS = hx("#9cc36b")
CONC = (0.82, 0.81, 0.78); CONC_D = (0.64, 0.64, 0.64); WALL = hx("#eef1f4"); ROOF = hx("#9fb3c8"); BLUEP = hx("#2f80ed"); GREENP = hx("#27ae60")
WHITEP = hx("#f2f2f2"); BRINE = hx("#9b59b6"); PUMP = hx("#1e6fd9"); YEL = hx("#ffc300"); RED = hx("#e63946")
def seabed_y(x): return -2.0 - 18.0 * clamp(-x / 600) if x < 0 else 2.0
def uw(col, k=0.45): return lc(col, SEA_D, k)          # colour seen through the water

def f_ctr(f): return V(*(sum(p[k] for p in f.V) / len(f.V) for k in range(3)))
def _fixo(F, C=None):
    C = C or V(*(sum(f_ctr(f)[k] for f in F) / len(F) for k in range(3)))
    for f in F:
        if dot(f.n, f_ctr(f) - C) < 0: f.V = f.V[::-1]; f.n = -f.n
    return F

# ------------------------------------------------------------------ textures
def stripe_tex(n, col, a=0.3, lw=0.06, vert=False):
    def fn(c, S, f, depth):
        size = max(abs(S[0][0] - S[2][0]), abs(S[0][1] - S[2][1]))
        if size < 14: return
        c.set_source_rgba(*col, a); c.set_line_width(max(0.8, size / n * lw * 4))
        for j in range(1, n):
            if vert: c.move_to(*_bil(S, j / n, 0)); c.line_to(*_bil(S, j / n, 1))
            else: c.move_to(*_bil(S, 0, j / n)); c.line_to(*_bil(S, 1, j / n))
        c.stroke()
    return fn
def win_tex(nu, nv, col=(0.2, 0.35, 0.55), a=0.55):
    def fn(c, S, f, depth):
        size = max(abs(S[0][0] - S[2][0]), abs(S[0][1] - S[2][1]))
        if size < 10: return
        c.set_source_rgba(*col, a)
        for j in range(nu):
            for k in range(nv):
                q = [_bil(S, (j + 0.2) / nu, (k + 0.25) / nv), _bil(S, (j + 0.8) / nu, (k + 0.25) / nv), _bil(S, (j + 0.8) / nu, (k + 0.7) / nv), _bil(S, (j + 0.2) / nu, (k + 0.7) / nv)]
                c.move_to(*q[0]); [c.line_to(*p) for p in q[1:]]; c.close_path()
        c.fill()
    return fn
def mesh_tex(n, col=(0.25, 0.3, 0.35), a=0.6):
    def fn(c, S, f, depth):
        size = max(abs(S[0][0] - S[2][0]), abs(S[0][1] - S[2][1]))
        if size < 14: return
        c.set_source_rgba(*col, a); c.set_line_width(0.8)
        for j in range(1, n):
            c.move_to(*_bil(S, j / n, 0)); c.line_to(*_bil(S, j / n, 1)); c.move_to(*_bil(S, 0, j / n)); c.line_to(*_bil(S, 1, j / n))
        c.stroke()
    return fn
def dots_tex(seed, n, col, a=0.5, rmax=90):
    def fn(c, S, f, depth):
        size = max(abs(S[0][0] - S[2][0]), abs(S[0][1] - S[2][1]))
        if size < 12: return
        r = random.Random(seed); rad = min(4.0, max(0.8, size / rmax)); c.set_source_rgba(*col, a)
        for k in range(int(min(n, size * 0.6))):
            x, y = _bil(S, r.random(), r.random()); c.arc(x, y, rad * r.uniform(0.6, 1.3), 0, TAU); c.fill()
    return fn

# ------------------------------------------------------------------ static world
_S = {}
def world_static():
    if _S: return _S
    G = []
    for i in range(-14, 1):                              # seabed sloping down away from the shore
        for j in range(-10, 10):
            x0, x1 = i * 45.0, (i + 1) * 45.0; z0, z1 = j * 60.0, (j + 1) * 60.0
            G.append(Face([V(x0, seabed_y(x0), z0), V(x0, seabed_y(x0), z1), V(x1, seabed_y(x1), z1), V(x1, seabed_y(x1), z0)], jitter(BED, i * 7 + j, 0.04), outline=False, bias=0,
                          tex=dots_tex(i * 31 + j, 30, (0.55, 0.45, 0.3), 0.35)))
    G.append(Face([V(-4000, -25, -4000), V(-4000, -25, 4000), V(-630, -20, 4000), V(-630, -20, -4000)], BED_D, outline=False, bias=0))
    SEAF = []
    for j in range(-10, 10):
        for i in range(-14, 0):
            x0, x1 = i * 45.0, (i + 1) * 45.0; z0, z1 = j * 60.0, (j + 1) * 60.0
            SEAF.append(Face([V(x0, 0, z0), V(x0, 0, z1), V(x1, 0, z1), V(x1, 0, z0)], jitter(SEA, i * 3 + j * 11, 0.02), outline=False, alpha=0.78, bias=1000, spec=0.7))
    SEAF.append(Face([V(-4000, 0, -4000), V(-4000, 0, 4000), V(-630, 0, 4000), V(-630, 0, -4000)], SEA_D, outline=False, bias=1000, spec=0.5))
    SEAF.append(Face([V(-630, 0, -4000), V(-630, 0, -600), V(0, 0, -600), V(0, 0, -4000)], SEA_D, outline=False, bias=1000, spec=0.5))
    SEAF.append(Face([V(-630, 0, 600), V(-630, 0, 4000), V(0, 0, 4000), V(0, 0, 600)], SEA_D, outline=False, bias=1000, spec=0.5))
    L = [Face([V(0, 0.3, -4000), V(0, 0.3, 4000), V(30, 2, 4000), V(30, 2, -4000)], SAND, outline=False, bias=1500)]
    L.append(Face([V(30, 2, -4000), V(30, 2, 4000), V(4000, 2, 4000), V(4000, 2, -4000)], LAND, outline=False, bias=1500))
    for k, (x0, x1, z0, z1) in enumerate(((40, 520, -140, 140),)):          # plant yard
        L.append(Face([V(x0, 2.05, z0), V(x0, 2.05, z1), V(x1, 2.05, z1), V(x1, 2.05, z0)], (0.74, 0.74, 0.74), outline=False, bias=1501, tex=stripe_tex(12, (1, 1, 1), 0.25, vert=True)))
    L.append(Face([V(520, 2.06, -6), V(520, 2.06, 6), V(2400, 2.06, 6), V(2400, 2.06, -6)], (0.32, 0.33, 0.36), outline=False, bias=1502))   # road to the city
    r = random.Random(5); TREES = []; CITY = []
    while len(TREES) < 160:
        x, z = r.uniform(40, 1500), r.uniform(-900, 900)
        if 30 < x < 540 and abs(z) < 160: continue
        if abs(z) < 20: continue
        if x > 800 and abs(z) < 500: continue
        TREES.append((x, z, r.uniform(0.9, 1.5), r.randrange(4)))
    for k in range(80):
        x = r.uniform(820, 1500); z = r.uniform(-480, 480); w = r.uniform(18, 34); h = r.uniform(12, 70) * (1.8 if abs(z) < 150 and x < 1100 else 1)
        CITY.append((x, z, w, h, k % 4))
    _S.update(G=G, SEA=SEAF, L=L, TREES=TREES, CITY=CITY); return _S
LEAF = [hx("#3f8f3a"), hx("#4c9a3e"), hx("#2f7d3a"), hx("#5aa646")]
def scenery(sc, T, s):
    S = world_static(); sc.ground(S["G"])
    sea = S["SEA"]
    if s["gold"]: sea = [Face(q.V, lc(q.col, (0.3, 0.42, 0.78), 0.5), outline=False, alpha=0.86, bias=q.bias, spec=1.4) for q in sea]
    if s["clear"]: sea = [Face(q.V, q.col, outline=False, alpha=0.4, bias=q.bias, spec=0.7) for q in sea]
    sc.ground(sea); sc.ground(S["L"])
    rt = cam.rt; R = V(rt[0], 0, rt[2])
    for x, z, sz, k in S["TREES"]:
        if math.hypot(x - cam.p[0], z - cam.p[2]) > 1200: continue
        h = 9 * sz; w = 3.2 * sz
        sc.faces([Face([V(x, 2, z) + R * (w * math.cos(a)) + V(0, h * 0.6 + h * 0.4 * math.sin(a), 0) for a in [TAU * q / 9 for q in range(9)]], LEAF[k], emis=0.45, double=True, outline=False)])
    F = []
    for x, z, w, h, k in S["CITY"]:
        if math.hypot(x - cam.p[0], z - cam.p[2]) > 2200: continue
        col = [hx("#d6dde6"), hx("#c9b8a6"), hx("#a9b8c9"), hx("#e8e2d6")][k]
        F += box(x - w / 2, 2, z - w / 2, x + w / 2, 2 + h, z + w / 2, col, sides="tfklr", tex={q: win_tex(max(1, int(w / 6)), max(1, int(h / 6))) for q in "fklr"})
    sc.faces(F)
    r = random.Random(int(T * 0.2) + 1)
    for k in range(60):                                  # wave crests
        rr = random.Random(k); x = rr.uniform(-600, -10); z = rr.uniform(-500, 500); ph = (T * 0.25 + rr.random()) % 1
        if math.hypot(x - cam.p[0], z - cam.p[2]) < 60: continue
        sc.line3([V(x, 0.15, z - 6), V(x + 1.5, 0.15, z + 6)], WHITE, 0.5, 0.6 * math.sin(math.pi * ph), bias=-2)

# ------------------------------------------------------------------ build stages
STAGES = ["intake", "screens", "filters", "pumps", "membrane", "tubes", "brine", "energy", "minerals", "test", "big"]
def state(nm, i, lt):
    D = TL[i][1] - TL[i][0]; u = clamp(lt / max(0.5, D * 0.85))
    s = {k: 1.0 for k in STAGES}; s.update(gold=0, clear=0, roof=1, flow=0, fish=0, cut=None, glow=None)
    if nm == "why":
        for k in STAGES: s[k] = 0
    elif nm in STAGES or nm in ("strainer", "drink"):
        cur = nm if nm in STAGES else {"strainer": "membrane", "drink": "test"}[nm]
        ci = STAGES.index(cur)
        for k in STAGES[ci + 1:]: s[k] = 0
        if nm in STAGES: s[cur] = ease(clamp(u * 1.4))
        s["glow"] = cur
    if nm in ("membrane", "strainer"): s["membrane"] = 1; s["tubes"] = 0.3
    if nm in ("intake", "brine"): s["clear"] = 1; s["fish"] = 1
    if nm in ("screens", "filters", "pumps", "tubes", "energy", "minerals", "test", "membrane", "strainer"): s["roof"] = 0
    if nm in ("hook", "outro", "cta", "sub", "big", "drink"): s["flow"] = 1
    if nm not in ("hook", "why", "outro", "cta", "sub"): s["flow"] = 1
    if nm in ("outro", "cta", "sub"): s["gold"] = 1
    return s

# ------------------------------------------------------------------ plant geometry
def grow(F, base_y, k):
    if k >= 1: return F
    return xform(F, lambda p: V(p[0], base_y + (p[1] - base_y) * max(0.02, k), p[2]))
def pipe(sc, pts, col, w=1.2, flow=False, T=0.0, a=1.0, fcol=WHITE, uwk=0.0, n=14, speed=0.25):
    sc.line3(pts, uw(col, uwk) if uwk else col, w, a)
    if flow:
        L = [0];
        for p, q in zip(pts, pts[1:]): L.append(L[-1] + length(q - p))
        for k in range(n):
            d = ((T * speed + k / n) % 1) * L[-1]
            for j in range(len(pts) - 1):
                if L[j] <= d <= L[j + 1]:
                    u_ = (d - L[j]) / max(0.01, L[j + 1] - L[j]); Pp = pts[j] * (1 - u_) + pts[j + 1] * u_ + V(0, w * 0.6, 0)
                    sc.sprite(Pp, lambda c_, sx, sy, sp, fc=fcol: ell(c_, sx, sy, min(9, max(2.2, w * 0.9 * sp)), fill=fc, line=None, a=0.95), bias=-1)
                    break
INTAKE_X = -470; OUT_X = -380
def intake(sc, s, T):
    k = s["intake"]
    if k <= 0: return
    # pipe laid on the seabed from the shore out to the intake head
    xe = lerp(30, INTAKE_X, k)
    pts = [V(40, -1.5, -60), V(0, -2.5, -60)] + [V(x, seabed_y(x) + 1.6, -60) for x in range(-40, int(xe) - 1, -40)] + [V(xe, seabed_y(xe) + 1.6, -60)]
    pipe(sc, pts, (0.35, 0.37, 0.42), 1.8, flow=s["flow"] and k >= 1, T=T, fcol=hx("#9fe7ff"), uwk=0.35, speed=-0.12 if False else 0.12)
    if k >= 0.98:
        by = seabed_y(INTAKE_X)
        F = cyl(INTAKE_X, by, -60, 2.2, 9, uw(CONC_D, 0.35), n=10) + cyl(INTAKE_X, by + 9, -60, 9, 1.6, uw(CONC, 0.3), n=14)
        F += cyl(INTAKE_X, by + 7.2, -60, 2.6, 1.8, uw((0.3, 0.3, 0.32), 0.3), n=10)
        sc.faces(F)
        for q in range(8):                                # slow sideways inflow under the cap
            a = TAU * q / 8; ph = (T * 0.5 + q * 0.13) % 1; rr = 14 - 11 * ph
            sc.sprite(V(INTAKE_X + rr * math.cos(a), by + 8, -60 + rr * math.sin(a)), lambda c_, sx, sy, sp, ph=ph: ell(c_, sx, sy, min(8, max(2, 0.6 * sp)), fill=hx("#bdefff"), line=None, a=0.8 * (1 - ph)), bias=-1)
        sc.faces(box(INTAKE_X - 1, 0, -61, INTAKE_X + 1, 2.5, -59, YEL))                   # marker buoy
    if s["fish"]:
        r = random.Random(2)
        for q in range(16):
            ph = (T * 0.08 + r.random()) % 1; x = INTAKE_X + 40 - 80 * ph if q % 2 else INTAKE_X - 40 + 80 * ph
            z = -60 + r.uniform(-30, 30); y = seabed_y(INTAKE_X) + r.uniform(4, 14); sgn = -1 if q % 2 else 1
            col = [hx("#ffb703"), hx("#fb8500"), hx("#8ecae6")][q % 3]
            sc.sprite(V(x, y, z), lambda c_, sx, sy, sp, col=col, sgn=sgn: fish(c_, sx, sy, min(26, max(4, 1.2 * sp)), col, sgn), bias=-1)
def fish(c, x, y, s, col, sgn):
    ell(c, x, y, s, s * 0.45, fill=uw(col, 0.3), lw=1.5)
    poly(c, [(x - sgn * s * 0.9, y), (x - sgn * s * 1.5, y - s * 0.45), (x - sgn * s * 1.5, y + s * 0.45)], fill=uw(col, 0.3), lw=1.5)
def hall(sc, x0, x1, z0, z1, h, k, roof=True, col=WALL, wall_h=None, tex=None):
    F = box(x0, 2, z0, x1, 2 + h, z1, col, sides="fklr", tex=tex or {"f": win_tex(int((x1 - x0) / 8), 2), "k": win_tex(int((x1 - x0) / 8), 2), "l": win_tex(int((z1 - z0) / 8), 2), "r": win_tex(int((z1 - z0) / 8), 2)})
    if roof:
        F += box(x0 - 1, 2 + h, z0 - 1, x1 + 1, 2 + h + 1.2, z1 + 1, ROOF, tex={"t": stripe_tex(int((x1 - x0) / 4), (0.4, 0.45, 0.55), 0.35, vert=True)})
    else:                                             # cutaway: low walls only so we can see inside
        F = box(x0, 2, z0, x1, 2 + 3, z1, col, sides="fklr")
    sc.faces(grow(F, 2, k))
def screens(sc, s, T):
    k = s["screens"]
    if k <= 0: return
    hall(sc, 50, 110, -95, -30, 12, k, roof=s["roof"])
    if not s["roof"] and k > 0.5:
        for q in range(3):                                # travelling band screens with debris
            z = -85 + q * 20
            F = box(60, 2, z - 0.4, 100, 14, z + 0.4, (0.55, 0.6, 0.65), sides="fk", tex={"f": mesh_tex(16), "k": mesh_tex(16)}, alpha=0.9)
            sc.faces(F)
            sc.faces(box(58, 2, z - 1, 60, 16, z + 1, YEL) + box(100, 2, z - 1, 102, 16, z + 1, YEL) + box(58, 14, z - 1, 102, 16, z + 1, YEL))
            r = random.Random(q)
            for d in range(10):
                ph = (T * 0.15 + r.random()) % 1; Pp = V(r.uniform(62, 98), 3 + 11 * ph, z + 0.6)
                col = [hx("#2d6a4f"), hx("#e9c46a"), hx("#6d597a")][d % 3]
                sc.sprite(Pp, lambda c_, sx, sy, sp, col=col: ell(c_, sx, sy, min(14, max(2.5, 0.8 * sp)), min(8, max(1.5, 0.45 * sp)), fill=col, lw=1), bias=-1)
        sc.faces(box(52, 2.1, -93, 108, 2.4, -32, hx("#4cc9f0"), sides="t", alpha=0.85))
def filters(sc, s, T):
    k = s["filters"]
    if k <= 0: return
    F = []
    for q in range(8):
        x0 = 130 + (q % 4) * 26; z0 = -100 + (q // 4) * 38
        F += box(x0, 2, z0, x0 + 22, 9, z0 + 32, CONC, sides="fklr")
        F += box(x0 + 1, 2, z0 + 1, x0 + 21, 6.6, z0 + 31, SAND, sides="t", tex={"t": dots_tex(q, 60, (0.6, 0.5, 0.3), 0.5)})
        F += box(x0 + 1, 7.4, z0 + 1, x0 + 21, 7.6, z0 + 31, hx("#58b4d1"), sides="t", alpha=0.8, spec=0.8)
    sc.faces(grow(F, 2, k))
    if k >= 1 and s["glow"] == "filters":
        for q in range(4):                                # cartridge filters
            sc.faces(cyl(244 + (q % 2) * 9, 2, -90 + q * 14, 3.2, 12, hx("#f1f3f5"), n=10) + cyl(244 + (q % 2) * 9, 14, -90 + q * 14, 3.4, 1.2, hx("#adb5bd"), n=10))
    if k >= 1:
        for q in range(4): sc.faces(cyl(244 + (q % 2) * 9, 2, -90 + q * 14, 3.2, 12, hx("#f1f3f5"), n=10))
def pumps(sc, s, T):
    k = s["pumps"]
    if k <= 0: return
    hall(sc, 130, 260, 5, 65, 13, k, roof=s["roof"])
    if not s["roof"]:
        for q in range(5):
            x = 145 + q * 23; F = cyl(x, 2, 25, 4, 7, PUMP, n=12, axis="x", ) if False else []
            F = cyl(x - 5, 6, 35, 3.6, 10, PUMP, n=12, axis="x") + cyl(x + 5, 6, 35, 2.6, 6, hx("#264653"), n=10, axis="x")
            F += box(x - 6, 2, 31, x + 11, 3, 39, (0.3, 0.3, 0.33))
            F += cyl(x + 3, 6, 18, 1.4, 12, (0.7, 0.72, 0.76), n=8, axis="z")
            sc.faces(grow(F, 2, k))
            sc.sprite(V(x + 2, 13, 35), lambda c_, sx, sy, sp, q=q: gauge(c_, sx, sy, min(34, max(8, 1.4 * sp)), 0.15 + 0.75 * s["pumps"] + 0.03 * math.sin(T * 9 + q)), bias=-2)
def gauge(c, x, y, r, v):
    ell(c, x, y, r, fill=WHITE, lw=max(1.5, r * 0.12))
    for k in range(9):
        a = math.pi * (0.75 + 1.5 * k / 8); c.set_source_rgba(*OUT, 1); c.set_line_width(max(1, r * 0.06))
        c.move_to(x + r * 0.7 * math.cos(a), y + r * 0.7 * math.sin(a)); c.line_to(x + r * 0.9 * math.cos(a), y + r * 0.9 * math.sin(a)); c.stroke()
    a = math.pi * (0.75 + 1.5 * clamp(v)); c.set_source_rgba(*RED, 1); c.set_line_width(max(1.5, r * 0.12))
    c.move_to(x, y); c.line_to(x + r * 0.8 * math.cos(a), y + r * 0.8 * math.sin(a)); c.stroke()
def ro_hall(sc, s, T):
    k = max(s["membrane"], s["tubes"])
    if k <= 0: return
    hall(sc, 280, 430, -110, 110, 16, k, roof=s["roof"])
    if not s["roof"] and s["tubes"] > 0:
        n_ = s["tubes"]; F = []
        for rk in range(4):                              # racks of pressure vessels (rolled membranes inside)
            z = -85 + rk * 50
            cols = 8; lv = 6
            for cx in range(cols):
                for ly in range(lv):
                    if (rk * cols * lv + cx * lv + ly) / (4 * cols * lv) > n_: continue
                    zz = z + cx * 4.4 - 15; yy = 3.5 + ly * 2.2
                    F += cyl(292, yy, zz, 0.95, 120, hx("#f8f9fa"), n=8, axis="x", caps=True)
            F += box(290, 2, z - 17, 292, 17, z + 18, BLUEP) + box(412, 2, z - 17, 414, 17, z + 18, BLUEP)
        sc.faces(F)
    if not s["roof"] and s["energy"] > 0:
        for q in range(4):                                # pressure exchangers (spinning rotors)
            x = 300 + q * 12; zc = 100
            sc.faces(cyl(x, 4, zc - 6, 2.3, 12, hx("#2a9d8f"), n=10, axis="z"))
            a = T * 12 + q
            sc.line3([V(x + 2.4 * math.cos(a), 4 + 2.4 * math.sin(a), zc), V(x - 2.4 * math.cos(a), 4 - 2.4 * math.sin(a), zc)], YEL, 0.4, 1.0, bias=-2)
def brine(sc, s, T):
    k = s["brine"]
    if k <= 0: return
    xe = lerp(20, OUT_X, k)
    pts = [V(430, 3, 90), V(40, 1, 90), V(0, -2.5, 90)] + [V(x, seabed_y(x) + 1.6, 90) for x in range(-40, int(xe) - 1, -40)] + [V(xe, seabed_y(xe) + 1.6, 90)]
    pipe(sc, pts, (0.45, 0.35, 0.5), 1.8, flow=s["flow"] and k >= 1, T=T, fcol=hx("#d7a6ff"), uwk=0.3, speed=0.12)
    if k >= 0.98:
        for q in range(8):                                # diffuser nozzles along the last stretch
            x = OUT_X + q * 14; by = seabed_y(x)
            sc.faces(cyl(x, by + 1.6, 90, 0.7, 3, uw((0.4, 0.4, 0.44), 0.3), n=6))
            for d in range(6):
                ph = (T * 0.7 + d / 6 + q * 0.11) % 1; Pp = V(x + 10 * ph, by + 4.6 + 10 * ph - 9 * ph * ph, 90 + 3 * math.sin(d + q))
                sc.sprite(Pp, lambda c_, sx, sy, sp, ph=ph: ell(c_, sx, sy, min(30, max(2, (0.6 + 2.5 * ph) * sp)), fill=lc(hx("#c77dff"), hx("#9fe7ff"), ph), line=None, a=0.75 * (1 - ph)), bias=-1)
def minerals(sc, s, T):
    k = s["minerals"]
    if k <= 0: return
    F = []
    for q in range(3):
        F += cyl(455 + q * 0, 2, -70 + q * 40, 12, 14, hx("#e9ecef"), n=16) + cyl(455, 16, -70 + q * 40, 12.5, 1.0, hx("#adb5bd"), n=16)
    sc.faces(grow(F, 2, k))
    if s["glow"] == "minerals" and not s["roof"]:
        r = random.Random(4)
        for q in range(16):                               # mineral grains dropping in
            ph = (T * 0.6 + r.random()) % 1; Pp = V(455 + r.uniform(-6, 6), 30 - 14 * ph, -70 + 40 * (q % 3) + r.uniform(-6, 6))
            sc.sprite(Pp, lambda c_, sx, sy, sp: ell(c_, sx, sy, min(9, max(2, 0.5 * sp)), fill=WHITE, lw=1), bias=-2)
def lab(sc, s, T):
    k = s["test"]
    if k <= 0: return
    F = box(450, 2, 40, 500, 10, 75, WALL, tex={"k": win_tex(6, 1), "l": win_tex(4, 1)}) + box(449, 10, 39, 501, 11, 76, hx("#2a9d8f"))
    F += cyl(470, 11, 58, 1.6, 6, (0.7, 0.72, 0.76), n=8)
    sc.faces(grow(F, 2, k))
def city_pipe(sc, s, T):
    k = s["big"]
    if k <= 0: return
    F = cyl(560, 2, 40, 18, 9 * k, hx("#5a8fbf"), n=18)                                  # clean water reservoir tank
    F += cyl(590, 2, -40, 3, 34 * k, hx("#e9ecef"), n=10) + cyl(590, 2 + 34 * k, -40, 10, 10 * k, hx("#4cc9f0"), n=14)   # water tower
    sc.faces(F)
    xe = lerp(560, 1000, k)
    pipe(sc, [V(500, 3, 20), V(560, 3, 20), V(xe, 3, 14)], hx("#4cc9f0"), 1.6, flow=s["flow"], T=T, fcol=WHITE, speed=0.2)
def process_pipes(sc, s, T):
    f = s["flow"]
    if s["screens"] >= 1: pipe(sc, [V(40, 3, -60), V(55, 3, -60)], BLUEP, 1.4, flow=f, T=T, fcol=hx("#bdefff"), n=3)
    if s["filters"] >= 1: pipe(sc, [V(108, 3, -62), V(128, 3, -62), V(128, 3, -20), V(232, 3, -20)], BLUEP, 1.4, flow=f, T=T, fcol=hx("#bdefff"), n=10)
    if s["pumps"] >= 1: pipe(sc, [V(250, 3, -40), V(250, 3, 10)], GREENP, 1.4, flow=f, T=T, fcol=hx("#d8f3dc"), n=5)
    if s["tubes"] >= 1: pipe(sc, [V(262, 4, 35), V(282, 4, 35)], GREENP, 1.8, flow=f, T=T, fcol=hx("#d8f3dc"), n=3)
    if s["minerals"] >= 1: pipe(sc, [V(430, 4, -40), V(443, 4, -40)], WHITEP, 1.6, flow=f, T=T, fcol=hx("#4cc9f0"), n=3)
    if s["big"] >= 1: pipe(sc, [V(467, 3, -40), V(500, 3, -40), V(500, 3, 20)], WHITEP, 1.6, flow=f, T=T, fcol=hx("#4cc9f0"), n=6)
def glow_ring(sc, s, T):
    g = s["glow"]
    pos = {"screens": V(80, 2.3, -62), "filters": V(180, 2.3, -60), "pumps": V(195, 2.3, 35), "membrane": V(355, 2.3, 0), "tubes": V(355, 2.3, 0),
           "energy": V(318, 2.3, 100), "minerals": V(455, 2.3, -30), "test": V(475, 2.3, 58)}
    if g not in pos: return
    C = pos[g]; r = {"membrane": 120, "tubes": 120, "filters": 70, "pumps": 75, "screens": 45, "energy": 25, "minerals": 40, "test": 32}[g]
    a = 0.5 + 0.3 * math.sin(T * 4)
    sc.line3([C + V(r * math.cos(t), 0, r * 0.6 * math.sin(t)) for t in [TAU * q / 40 for q in range(41)]], GOLD, 0.9, a, bias=-3)

# ------------------------------------------------------------------ cameras
def cams(nm, i, lt, s):
    D = TL[i][1] - TL[i][0]; u = clamp(lt / max(1.0, D))
    C = {
        "hook": (V(150, -20, 0), -1.9 + 0.3 * u, 0.42, 560),
        "why": (V(-100, -40, 0), -1.4 + 0.2 * u, 0.25, 300),
        "intake": (V(lerp(-60, INTAKE_X + 30, ease(u)), -45, -60), -2.0 + 0.2 * u, 0.62, 125),
        "screens": (V(80, -20, -62), 0.5 + 0.3 * u, 0.75, 110),
        "filters": (V(185, -25, -60), 0.9 + 0.3 * u, 0.7, 140),
        "pumps": (V(195, -10, 35), -0.6 + 0.3 * u, 0.6, 95),
        "membrane": (V(355, -40, 0), 0.6 + 0.2 * u, 0.7, 260),
        "strainer": (V(355, -40, 0), 0.8 + 0.1 * u, 0.7, 250),
        "tubes": (V(345, -10, -10), 1.2 + 0.4 * u, 0.55, 150),
        "brine": (V(lerp(-150, OUT_X + 50, ease(u)), -45, 90), -2.3 + 0.2 * u, 0.62, 125),
        "energy": (V(318, -12, 100), 0.4 + 0.3 * u, 0.5, 70),
        "minerals": (V(455, -20, -30), -1.2 + 0.3 * u, 0.55, 120),
        "test": (V(475, -10, 58), 0.3 + 0.3 * u, 0.42, 90),
        "drink": (V(300, -60, 0), -1.7 + 0.15 * u, 0.5, 520),
        "big": (V(700, -40, 0), -1.75 + 0.2 * u, 0.3, 560 + 120 * u),
    }
    if nm in C: return C[nm]
    tt = TL[i][0] - TL[IDX["outro"]][0] + lt
    return (V(200, -20, 0), -1.95 + 0.02 * tt, 0.42 + 0.003 * tt, 620)

# ------------------------------------------------------------------ 2D overlays
def glass_inset(c, lt, i, T, words):
    a = prog(lt, F_(i, 0.1), 0.4)
    if a <= 0: return
    x0, y0, w, h = 140, 900, VW - 280, 340
    panel(c, x0, y0, w, h, a)
    cx = VW / 2 - 170
    poly(c, [(cx - 80, y0 + 40), (cx + 80, y0 + 40), (cx + 60, y0 + h - 40), (cx - 60, y0 + h - 40)], fill=hx("#caf0f8"), lw=5, a=a)
    poly(c, [(cx - 72, y0 + 100), (cx + 72, y0 + 100), (cx + 60, y0 + h - 44), (cx - 60, y0 + h - 44)], fill=hx("#4cc9f0"), line=None, a=a)
    r = random.Random(3)
    for q in range(14): rrect(c, cx - 50 + r.uniform(0, 90), y0 + 120 + r.uniform(0, 150), 12, 12, 2, fill=WHITE, lw=2, a=a)
    text(c, "SALT", cx, y0 + 70, 34, OUT, font=FONT_T, bold=False, a=a)
    p = prog(lt, wat(words, "loses"), 0.35)
    if p > 0:
        check(c, cx + 300, y0 + h / 2, 70 * pop_k(p), False)
        text(c, "DON'T DRINK!", cx + 300, y0 + h / 2 + 110, 38, RED, font=FONT_T, bold=False, a=p)
def pressure_inset(c, lt, i, T, words):
    a = prog(lt, wat(words, "thirty") - 0.3, 0.35)
    if a <= 0: return
    x0, y0, w, h = 120, 900, VW - 240, 340
    panel(c, x0, y0, w, h, a)
    ell(c, x0 + 170, y0 + 170, 110, fill=(0.15, 0.15, 0.18), lw=5, a=a); ell(c, x0 + 170, y0 + 170, 55, fill=(0.6, 0.62, 0.66), lw=4, a=a)
    text(c, "x1", x0 + 170, y0 + 310, 40, OUT, font=FONT_T, bold=False, a=a)
    n = int(30 * ease(clamp((lt - wat(words, "thirty")) / 1.2)))
    for q in range(30):
        if q >= n: break
        X = x0 + 370 + (q % 10) * 46; Y = y0 + 80 + (q // 10) * 70
        ell(c, X, Y, 20, fill=(0.15, 0.15, 0.18), lw=2, a=a); ell(c, X, Y, 9, fill=(0.6, 0.62, 0.66), line=None, a=a)
    text(c, f"x{max(1, n)}", x0 + 590, y0 + 310, 44, RED, font=FONT_T, bold=False, a=a)
def membrane_inset(c, lt, i, T):
    a = prog(lt, F_(i, 0.15), 0.4)
    if a <= 0: return
    x0, y0, w, h = 110, 880, VW - 220, 370
    panel(c, x0, y0, w, h, a)
    mx = VW / 2
    rrect(c, x0 + 20, y0 + 20, mx - x0 - 30, h - 40, 20, fill=hx("#4a8fb0"), line=None, a=a)
    rrect(c, mx + 10, y0 + 20, x0 + w - mx - 30, h - 40, 20, fill=hx("#9fe7ff"), line=None, a=a)
    c.set_source_rgba(0.95, 0.85, 0.5, a); c.set_line_width(18); c.set_dash([22, 10]); c.move_to(mx, y0 + 20); c.line_to(mx, y0 + h - 20); c.stroke(); c.set_dash([])
    r = random.Random(1)
    for q in range(26):
        ph = (T * 0.35 + r.random()) % 1; yy = y0 + 50 + r.uniform(0, h - 100)
        if q % 2 == 0:                                   # water molecule passes
            x = lerp(x0 + 40, x0 + w - 40, ph); ell(c, x, yy, 13, fill=hx("#1e88e5"), lw=2, a=a)
        else:                                            # salt bounces back
            x = mx - 30 - abs(math.sin(ph * math.pi * 2)) * 260; rrect(c, x - 13, yy - 13, 26, 26, 5, fill=WHITE, lw=3, a=a)
    text(c, "SEAWATER", x0 + 160, y0 + h - 40, 30, WHITE, font=FONT_T, bold=False, a=a); text(c, "FRESH", x0 + w - 130, y0 + h - 40, 30, OUT, font=FONT_T, bold=False, a=a)
def roll_inset(c, lt, i, T):
    a = prog(lt, F_(i, 0.25), 0.4)
    if a <= 0: return
    x0, y0, w, h = 140, 920, VW - 280, 300
    panel(c, x0, y0, w, h, a)
    rrect(c, x0 + 60, y0 + 90, w - 120, 120, 60, fill=hx("#f8f9fa"), lw=5, a=a)
    for q in range(9):
        X = x0 + 120 + q * 70
        c.set_source_rgba(0.5, 0.55, 0.65, a); c.set_line_width(4); c.move_to(X, y0 + 95); c.curve_to(X + 25, y0 + 120, X + 25, y0 + 180, X, y0 + 205); c.stroke()
    ell(c, x0 + 60, y0 + 150, 30, 60, fill=hx("#ffd166"), lw=4, a=a)
    for k in range(3): ell(c, x0 + 60, y0 + 150, 8 + k * 9, 20 + k * 18, fill=None, line=OUT, lw=2, a=a)
    text(c, "ROLLED MEMBRANE", VW / 2, y0 + h - 40, 34, OUT, font=FONT_T, bold=False, a=a)
def px_inset(c, lt, i, T):
    a = prog(lt, F_(i, 0.25), 0.4)
    if a <= 0: return
    x0, y0, w, h = 140, 920, VW - 280, 300
    panel(c, x0, y0, w, h, a)
    cx, cy = VW / 2, y0 + 140
    ell(c, cx, cy, 90, fill=hx("#2a9d8f"), lw=5, a=a)
    for q in range(6):
        ang = T * 5 + q * TAU / 6; c.set_source_rgba(*WHITE, a); c.set_line_width(8); c.move_to(cx, cy); c.line_to(cx + 80 * math.cos(ang), cy + 80 * math.sin(ang)); c.stroke()
    arrow2d(c, cx - 230, cy, 70, BRINE, 0, a=a); text(c, "BRINE", cx - 260, cy + 80, 30, BRINE, font=FONT_T, bold=False, a=a)
    arrow2d(c, cx + 230, cy, 70, BLUEP, 0, a=a); text(c, "SEAWATER", cx + 230, cy + 80, 30, BLUEP, font=FONT_T, bold=False, a=a)
    bolt(c, cx, cy - 120, 30 * a, a)
def mineral_inset(c, lt, i, T, words):
    a = prog(lt, wat(words, "minerals") - 0.2, 0.35)
    if a <= 0: return
    x0, y0, w, h = 160, 920, VW - 320, 300
    panel(c, x0, y0, w, h, a)
    for q, (sym, col) in enumerate((("Ca", hx("#f4a261")), ("Mg", hx("#2a9d8f")), ("+", GOLD))):
        X = x0 + 130 + q * 190; p = prog(lt, wat(words, "minerals") + q * 0.25, 0.3)
        if p > 0: ell(c, X, y0 + 130, 60 * pop_k(p), fill=col, lw=5); text(c, sym, X, y0 + 130, 54, WHITE, font=FONT_T, bold=False, stroke=OUT, sw=6)
    text(c, "TASTE + PROTECT PIPES", VW / 2, y0 + h - 45, 34, OUT, font=FONT_T, bold=False, a=a)
def tube_inset(c, lt, i, T):
    a = prog(lt, F_(i, 0.2), 0.4)
    if a <= 0: return
    x0, y0, w, h = 200, 920, VW - 400, 300
    panel(c, x0, y0, w, h, a)
    rrect(c, VW / 2 - 50, y0 + 30, 100, 220, 46, fill=hx("#caf0f8"), lw=5, a=a)
    lvl = y0 + 90; rrect(c, VW / 2 - 44, lvl, 88, y0 + 244 - lvl, 40, fill=hx("#4cc9f0"), line=None, a=a)
    if lt > F_(i, 0.5): check(c, VW / 2 + 150, y0 + 140, 50, True, a)
def overlays(c, T, i, lt, nm, s):
    words = META[i]["words"]
    def at(k): return words[min(k, len(words) - 1)][1]
    STEPS = {"intake": (1, "THE INTAKE PIPE"), "screens": (2, "SCREENS"), "filters": (3, "SAND FILTERS"), "pumps": (4, "SUPER PUMPS"),
             "membrane": (5, "THE MEMBRANE"), "strainer": (5, "THE MEMBRANE"), "tubes": (6, "ROLLED UP TUBES"), "brine": (7, "BRINE OUT"),
             "energy": (8, "RECYCLE ENERGY"), "minerals": (9, "ADD MINERALS"), "test": (10, "TEST EVERY DROP")}
    if nm in STEPS: stepper(c, STEPS[nm][0], STEPS[nm][1], lt if nm not in ("strainer",) else 1.0)
    if nm == "hook":
        title(c, "HOW TO TURN", VW / 2, 225, 74, WHITE, pop=prog(lt, 0.0, 0.4))
        title(c, "SEAWATER", VW / 2, 340, 130, hx("#4cc9f0"), pop=prog(lt, 0.15, 0.4))
        title(c, "INTO DRINKING WATER", VW / 2, 450, 62, GOLD, pop=prog(lt, 0.3, 0.4))
        p = prog(lt, wat(words, "ocean"), 0.35)
        if p > 0: label(c, "IN THE OCEAN YESTERDAY...", VW / 2, 1150, 50, col=WHITE, bg=BLUE, pop=p)
        p = prog(lt, wat(words, "machine"), 0.35)
        if p > 0: label(c, "IN YOUR GLASS TODAY!", VW / 2, 1240, 56, col=OUT, bg=GOLD, pop=p)
    elif nm == "why": glass_inset(c, lt, i, T, words)
    elif nm == "intake":
        p = prog(lt, wat(words, "cap"), 0.35)
        if p > 0: label(c, "CAP: FISH SWIM AWAY", VW / 2, 1220, 52, col=OUT, bg=GOLD, pop=p)
    elif nm == "screens":
        p = prog(lt, wat(words, "seaweed"), 0.35)
        if p > 0: label(c, "SEAWEED, SHELLS...", VW / 2, 1220, 54, col=WHITE, bg=GREEN, pop=p)
    elif nm == "filters":
        p = prog(lt, wat(words, "fine"), 0.35)
        if p > 0: label(c, "TINY PARTICLES OUT", VW / 2, 1220, 54, col=OUT, bg=GOLD, pop=p)
    elif nm == "pumps": pressure_inset(c, lt, i, T, words)
    elif nm == "membrane": membrane_inset(c, lt, i, T)
    elif nm == "strainer":
        membrane_inset(c, lt + 3, i, T)
        p = prog(lt, 0.2, 0.3)
        if p > 0: title(c, "SUPER STRAINER!", VW / 2, 820, 92, GOLD, pop=p)
    elif nm == "tubes": roll_inset(c, lt, i, T)
    elif nm == "brine":
        p = prog(lt, wat(words, "brine"), 0.35)
        if p > 0: label(c, "BRINE = EXTRA SALTY", VW / 2, 1150, 52, col=WHITE, bg=BRINE, pop=p)
        p = prog(lt, wat(words, "spread"), 0.35)
        if p > 0: label(c, "SPREAD OUT FAR AWAY", VW / 2, 1240, 52, col=OUT, bg=GOLD, pop=p)
    elif nm == "energy": px_inset(c, lt, i, T)
    elif nm == "minerals": mineral_inset(c, lt, i, T, words)
    elif nm == "test": tube_inset(c, lt, i, T)
    elif nm == "drink":
        p = prog(lt, 0.2, 0.3)
        if p > 0: title(c, "DRINK THE OCEAN?", VW / 2, 1180, 92, GOLD, pop=p)
    elif nm == "big":
        p = prog(lt, wat(words, "millions"), 0.35)
        if p > 0: label(c, "WATER FOR MILLIONS!", VW / 2, 1230, 58, col=OUT, bg=GOLD, pop=p)
    elif nm == "outro":
        title(c, "SEA TO DRINKING WATER", VW / 2, 250, 80, GOLD, pop=prog(lt, 0.0, 0.4))
        items = [("A LONG PIPE", "long"), ("POWERFUL PUMPS", "powerful"), ("A SUPER FINE MEMBRANE", "super")]
        for k, (t_, key) in enumerate(items):
            p = prog(lt, wat(words, key), 0.3)
            if p <= 0: continue
            y = 430 + k * 110; check(c, 150, y, 36 * pop_k(p), True); text(c, t_, 205, y, 56, WHITE, font=FONT_T, anchor="l", bold=False, stroke=OUT, sw=9, a=p)
    elif nm == "cta":
        cta_vertical(c, T, lt, words, "SEWER TUNNELS", "ICE HOTEL", "giant tunnels under a city", "a hotel made of ice",
                     widx(words, "giant") - 2, widx(words, "hotel") - 2, widx(words, "or"), widx(words, "tell"))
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
    gold = s["gold"]
    top = lc((0.2, 0.45, 0.85), (0.3, 0.3, 0.55), gold); mid = lc((0.5, 0.72, 0.95), (0.92, 0.58, 0.45), gold); hor = lc((0.86, 0.92, 0.97), (1.0, 0.78, 0.55), gold)
    sun = lc((-0.45, 0.62, 0.6), (-0.7, 0.42, 0.55), gold)
    sky(c, cam, top, mid, hor, sun_dir=sun, sun_col=lc((1, 0.95, 0.8), (1, 0.62, 0.32), gold))
    mountains(c, cam, hor); clouds(c, cam, T, a=0.85)
    sc = Scene(cam, light=sun, amb=0.52, fog=lc(hor, (0.8, 0.84, 0.9), 0.4 * gold), fog_d=0.00045 - 0.0002 * gold, sun=lc((1.0, 0.97, 0.9), (1.0, 0.8, 0.62), gold), shadow_a=0.22)
    scenery(sc, T, s)
    intake(sc, s, T); screens(sc, s, T); filters(sc, s, T); pumps(sc, s, T); ro_hall(sc, s, T); brine(sc, s, T); minerals(sc, s, T); lab(sc, s, T); city_pipe(sc, s, T)
    process_pipes(sc, s, T); glow_ring(sc, s, T)
    sc.render(c)
    if gold: sun_rays(c, cam, sun, 0.6, T)
    vignette(c, 0.3)
    overlays(c, T, i, lt, nm, s)

if __name__ == "__main__":
    main(frame)
