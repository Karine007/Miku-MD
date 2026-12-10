"""How to Build the Sewers Under a City - vertical 3D explainer (1080x1920).   AUDIO=<dir> python3 sewer.py stills all 0.6 | render
   The ground is cut open along the plane z = 0: everything underground is drawn as its back half, like a section drawing."""
import os, sys
os.environ.setdefault("ENGINE_SIZE", "1080x1920")
HERE = os.path.dirname(os.path.abspath(__file__)); EXPL = os.path.dirname(HERE); ROOT = os.path.dirname(EXPL)
sys.path.insert(0, ROOT); sys.path.insert(0, EXPL); sys.path.insert(0, HERE)
from engine import *
from world import sky, mountains, clouds, vignette, sun_rays, human
from cta import like_sub
from common2d import stepper, check, bolt, panel, cta_vertical, widx, wat
from kit3d import *
from script import LINES
AUDIO = os.environ.get("AUDIO", "/tmp/claude-0/s/512809031977/scratchpad/sewer/audio")

NAMES = [l[2] for l in LINES]
PAD = {i: 0.45 for i in range(len(LINES))}
for nm in ("hook", "bus", "storm", "bugs", "clean", "outro", "cta"): PAD[NAMES.index(nm)] = 0.8
PAD[len(LINES) - 1] = 2.5
META, TL, TOTAL, ORDER = setup(LINES, os.path.join(AUDIO, "lines.json"), PAD, start=0.4)
IDX = {n: k for k, n in enumerate(ORDER)}
cam = Cam(fov=60)
SUB_Y = VH - 560

# ------------------------------------------------------------------ palette + layout
CONC = (0.9, 0.89, 0.86); CONC_D = (0.58, 0.58, 0.58); PIPE = hx("#9aa5b1"); DIRTY = hx("#6f8f4a"); CLEANW = hx("#4cc9f0"); GRASS = hx("#7cbf5f")
ASPH = (0.33, 0.34, 0.37); YEL = hx("#ffc300"); RED = hx("#e63946")
LAYERS = [(0, -3, hx("#7a5230"), "TOPSOIL"), (-3, -16, hx("#b5835a"), "CLAY"), (-16, -30, hx("#c9a46b"), "SAND + GRAVEL"), (-30, -130, hx("#6e6259"), "ROCK")]
X0, X1, YB = -430.0, 930.0, -130.0
RIVER_X = 770.0
SHAFT_X, SHAFT_R, SHAFT_D = 100.0, 8.0, -47.0
TUN_R = 6.0
def tun_y(x): return lerp(-38.0, -44.0, (x + 300) / 680)
TUN_A, TUN_B = -300.0, 380.0
STREET = [((-300, -3.0), (-60, -7.5)), ((-40, -3.0), (40, -5.0)), ((150, -3.0), (90, -6.0))]
TRUNK = [(-60, -8.0), (90, -12.0)]
TANK_X, TANK_R, TANK_Y0, TANK_Y1 = -190.0, 22.0, -34.0, -14.0
MAN_X = 0.0
PUMP_X = 380.0
PLANT_X = 600.0
HOUSES = [-280, -235, -190, -145, -100, -30, 10, 160, 200, 240]

def zf(f):                                               # face the camera side (+z)
    if f.n[2] < 0: f.V = f.V[::-1]; f.n = -f.n
    return f

# ------------------------------------------------------------------ section geometry
def half_pipe(A, B, R, col, n=8, emis=0.25, tex=None, alpha=1.0):
    """back half (z<=0) of a pipe whose axis A->B lies in the plane z=0; seen from +z it shows its inside"""
    d = norm(B - A); nrm = norm(V(-d[1], d[0], 0)); F = []
    for k in range(n):
        t0, t1 = math.pi * k / n, math.pi * (k + 1) / n
        o0 = nrm * (R * math.cos(t0)) + V(0, 0, -R * math.sin(t0)); o1 = nrm * (R * math.cos(t1)) + V(0, 0, -R * math.sin(t1))
        f = Face([A + o0, B + o0, B + o1, A + o1], lc(col, (0.15, 0.15, 0.17), 0.35 * math.sin(t0 + 0.2)), double=True, emis=emis, tex=tex, alpha=alpha)
        F.append(f)
    return F
def pipe_water(A, B, R, level, col, alpha=0.9):
    """water surface inside a half pipe: from the cut plane back to the wall, at height `level` above the invert"""
    d = norm(B - A); nrm = norm(V(-d[1], d[0], 0))
    h = -R + level * 2 * R; w = math.sqrt(max(0.0, R * R - h * h))
    a, b = A + nrm * h, B + nrm * h
    return [Face([a, b, b + V(0, 0, -w), a + V(0, 0, -w)], col, double=True, emis=0.35, alpha=alpha, spec=0.6)]
_S = {}
def static():
    if _S: return _S
    G = []
    for (ya, yb, col, nm) in LAYERS:
        for k in range(int((X1 - X0) / 40)):
            xa = X0 + k * 40; xb = xa + 40
            if xa < RIVER_X + 130 and xb > RIVER_X and ya == 0: pass
            G.append(zf(Face([V(xa, yb, 0), V(xb, yb, 0), V(xb, ya, 0), V(xa, ya, 0)], jitter(col, k * 7 + int(ya), 0.03), outline=False, emis=0.45,
                             tex=dots_tex(k * 13 + int(ya), 40, lc(col, (0, 0, 0), 0.35), 0.4) if nm != "ROCK" else stripe_tex(3, (0.3, 0.3, 0.34), 0.25))))
    # surface behind the cut
    S = []
    for i in range(int((X1 - X0) / 40)):
        for j in range(8):
            xa = X0 + i * 40; za = -j * 40
            col = GRASS if (xa > 280 or xa < -330) else (0.72, 0.72, 0.7)
            if RIVER_X <= xa < RIVER_X + 130: col = CLEANW
            S.append(up(Face([V(xa, 0, za), V(xa, 0, za - 40), V(xa + 40, 0, za - 40), V(xa + 40, 0, za)], jitter(col, i * 5 + j, 0.03), outline=False)))
    S.append(Face([V(-6000, -0.3, -320), V(-6000, -0.3, -6000), V(6000, -0.3, -6000), V(6000, -0.3, -320)], lc(GRASS, (0.4, 0.5, 0.4), 0.3), outline=False, bias=-50))
    S.append(up(Face([V(X0, 0.04, -4), V(X0, 0.04, -16), V(330, 0.04, -16), V(330, 0.04, -4)], ASPH, outline=False, bias=3)))
    for x in range(-420, 330, 18): S.append(up(Face([V(x, 0.06, -9.6), V(x, 0.06, -10.4), V(x + 8, 0.06, -10.4), V(x + 8, 0.06, -9.6)], WHITE, outline=False, bias=4)))
    for x in (-320, -110, 60, 280):
        S.append(up(Face([V(x - 6, 0.05, -16), V(x - 6, 0.05, -320), V(x + 6, 0.05, -320), V(x + 6, 0.05, -16)], ASPH, outline=False, bias=3)))
    # river section (water to -7)
    G.append(zf(Face([V(RIVER_X, -7, 0.05), V(RIVER_X + 130, -7, 0.05), V(RIVER_X + 130, 0, 0.05), V(RIVER_X, 0, 0.05)], CLEANW, outline=False, emis=0.5, bias=1)))
    r = random.Random(7); B = []
    for k in range(70):
        x = r.uniform(-420, 300); z = -r.uniform(25, 300)
        if any(abs(x - sx) < 12 for sx in (-320, -110, 60, 280)): continue
        w, d, h = r.uniform(12, 20), r.uniform(12, 20), r.uniform(8, 30) * (1 + 1.2 * clamp(-z / 300))
        B.append((x, z, w, d, h, k))
    for x in HOUSES: B.append((x, -24, 14, 12, r.uniform(9, 16), 100 + int(x)))
    _S.update(G=G, S=S, B=B); return _S

def city(sc, s, T):
    S = static()
    for (x, z, w, d, h, k) in S["B"]:
        col = [hx("#f1e3c8"), hx("#e9ecef"), hx("#ffd6a5"), hx("#d0ebff"), hx("#fff3bf")][k % 5]
        sc.faces(box(x - w / 2, 0, z - d / 2, x + w / 2, h, z + d / 2, col, sides="tfklr", tex={q: win_tex(3, max(1, int(h / 4)), lit=s["night"] > 0.5 and k % 3 > 0) for q in "fklr"}))
    for q in range(6):                                      # cars on the front street
        u = (T * 0.03 * (1 if q % 2 else -1) + q / 6) % 1; x = lerp(X0, 320, u); z = -7 if q % 2 else -13
        sc.faces(box(x - 2.4, 0, z - 1.1, x + 2.4, 1.5, z + 1.1, [RED, hx("#4361ee"), YEL, WHITE][q % 4]) + box(x - 1.3, 1.5, z - 1, x + 1.2, 2.4, z + 1, (0.2, 0.25, 0.3)))
    if s["rain"]:
        for q in range(40):
            r = random.Random(q); ph = (T * 0.8 + r.random()) % 1; x = r.uniform(-420, 320)
            sc.sprite(V(x, 0.2, -10 + r.uniform(-5, 5)), lambda c_, sx, sy, sp, ph=ph: ell(c_, sx, sy, min(30, (0.5 + ph) * sp), min(10, 0.3 * sp), fill=WHITE, line=None, a=0.6 * (1 - ph)), bias=-2)

def network(sc, s, T):
    hl = s["hl"]
    if s["small"] > 0:
        for (a, b) in STREET:
            A, B = V(a[0], a[1], 0), V(b[0], b[1], 0)
            k = clamp(s["small"])
            Bk = A + (B - A) * k
            sc.faces(half_pipe(A, Bk, 2.4, lc(PIPE, YEL, hl == "small"), n=6))
            if s["flow"]: sc.faces(pipe_water(A, Bk, 2.4, 0.35, DIRTY))
            if s["dots"] and k >= 1: flow_dots(sc, [A + V(0, 0, -0.3), B + V(0, 0, -0.3)], T, col=hx("#c9a227"), n=6, speed=0.35, r=0.9)
        for x in HOUSES:                                      # house drops into the street pipe
            for (a, b) in STREET:
                if min(a[0], b[0]) <= x <= max(a[0], b[0]):
                    y = lerp(a[1], b[1], (x - a[0]) / (b[0] - a[0]))
                    sc.faces(half_pipe(V(x, -0.2, 0), V(x, y + 2.0, 0), 1.1, PIPE, n=4))
                    if s["dots"]: flow_dots(sc, [V(x, -0.3, -0.2), V(x, y + 1.0, -0.2)], T, col=hx("#c9a227"), n=2, speed=0.5, r=0.7)
    if s["trunk"] > 0:
        A, B = V(*TRUNK[0], 0), V(*TRUNK[1], 0); Bk = A + (B - A) * clamp(s["trunk"])
        sc.faces(half_pipe(A, Bk, 3.8, lc(PIPE, YEL, hl == "trunk"), n=8))
        if s["flow"]: sc.faces(pipe_water(A, Bk, 3.8, 0.35, DIRTY))
        if s["dots"]: flow_dots(sc, [A + V(0, -1.5, -0.5), B + V(0, -1.5, -0.5), V(SHAFT_X - 4, -12, -0.5), V(SHAFT_X - 4, SHAFT_D + 6, -0.5)], T, col=hx("#c9a227"), n=10, speed=0.25, r=1.2)
    if s["arrows"] > 0:
        for (a, b) in STREET + [tuple(TRUNK)]:
            A, B = V(a[0], a[1] + 4, 0.5), V(b[0], b[1] + 4, 0.5); M = (A + B) * 0.5
            sc.sprite(M, lambda c_, sx, sy, sp, A=A, B=B: None, bias=-3)

def shaft(sc, s, T):
    k = s["shaft"]
    if k <= 0: return
    y1 = lerp(0, SHAFT_D, k)
    F = []
    n = 10
    for q in range(n):
        t0, t1 = math.pi * q / n, math.pi * (q + 1) / n
        p0 = V(SHAFT_X + SHAFT_R * math.cos(t0), 0, -SHAFT_R * math.sin(t0)); p1 = V(SHAFT_X + SHAFT_R * math.cos(t1), 0, -SHAFT_R * math.sin(t1))
        F.append(Face([p0, p1, p1 + V(0, y1, 0), p0 + V(0, y1, 0)], lc(CONC, (0.3, 0.3, 0.32), 0.4 * math.sin(t0 + 0.3)), double=True, emis=0.35, tex=stripe_tex(int(-y1 / 4) + 1, (0.35, 0.35, 0.35), 0.35)))
    F.append(up(Face([V(SHAFT_X - SHAFT_R, y1, 0), V(SHAFT_X + SHAFT_R, y1, 0)] + [V(SHAFT_X + SHAFT_R * math.cos(math.pi * q / 8), y1, -SHAFT_R * math.sin(math.pi * q / 8)) for q in range(1, 8)][::-1], CONC_D, emis=0.3)))
    sc.faces(F)
    sc.faces(box(SHAFT_X - SHAFT_R - 3, 0, -SHAFT_R - 3, SHAFT_X + SHAFT_R + 3, 1.5, 0, YEL, sides="tf"))
    if s["crane"]:
        x = SHAFT_X + 22
        sc.faces(box(x - 1.2, 0, -14, x + 1.2, 60, -11.6, YEL, sides="fklr", tex={q: stripe_tex(14, (0.3, 0.25, 0), 0.5) for q in "fklr"}))
        sc.line3([V(x, 60, -12.8), V(SHAFT_X - 10, 60, -12.8)], YEL, 1.0, 1.0)
        yb = lerp(-6, y1 + 6, 0.5 + 0.5 * math.sin(T * 0.8)) if k < 1 else 30
        sc.line3([V(SHAFT_X, 60, -6), V(SHAFT_X, yb + 3, -3)], (0.2, 0.2, 0.22), 0.15, 1.0)
        sc.faces(box(SHAFT_X - 2, yb, -5, SHAFT_X + 2, yb + 3, -1, (0.45, 0.45, 0.48)))

def tunnel(sc, s, T):
    if s["tun"] <= 0: return
    xa = lerp(SHAFT_X, TUN_A, s["tun"])
    segs = []
    x = TUN_B
    while x > xa:
        nx = max(xa, x - 20); segs.append((nx, x)); x = nx
    for (a, b) in segs:
        A, B = V(a, tun_y(a), 0), V(b, tun_y(b), 0)
        ring = s["rings"] >= 1 or a > s["ring_x"]
        sc.faces(half_pipe(A, B, TUN_R, CONC if ring else lc(hx("#b5835a"), (0.2, 0.15, 0.1), 0.2), n=10, tex=stripe_tex(3, (0.3, 0.3, 0.32), 0.45, vert=True) if ring else None))
        if s["tflow"] > 0: sc.faces(pipe_water(A, B, TUN_R, 0.28 * s["tflow"] + 0.18 * s["storm"], DIRTY if not s["cleanw"] else CLEANW))
    if s["tflow"] > 0 and s["dots"]:
        flow_dots(sc, [V(TUN_A, tun_y(TUN_A) - 3.5, -1), V(TUN_B, tun_y(TUN_B) - 3.5, -1)], T, col=hx("#c9a227"), n=22, speed=0.12, r=1.4)
    if s["tbm"]:
        xh = xa; yc = tun_y(xh)
        body = cyl(xh + 2, yc, 0, TUN_R - 0.4, 34, hx("#2a9d8f"), n=18, axis="x")
        for f in body:
            if abs(f.n[0]) < 0.5: f.tex = stripe_tex(5, (0.1, 0.25, 0.25), 0.4, vert=True)
        sc.faces(body)
        sc.faces(cyl(xh + 36, yc, 0, TUN_R - 1.2, 30, (0.6, 0.6, 0.62), n=12, axis="x"))
        ang = T * 1.8
        disc = cyl(xh, yc, 0, TUN_R - 0.2, 2, hx("#f4a261"), n=18, axis="x")
        sc.faces(disc)
        for q in range(6):
            a = ang + TAU * q / 6
            sc.line3([V(xh - 0.2, yc, 0), V(xh - 0.2, yc + (TUN_R - 0.5) * math.cos(a), (TUN_R - 0.5) * math.sin(a))], (0.25, 0.25, 0.28), 0.7, 1.0, bias=-1)
        for q in range(10):                                  # spoil on the conveyor
            u = (T * 0.4 + q / 10) % 1
            sc.sprite(V(xh + 6 + u * 60, yc - 2, 0.5), lambda c_, sx, sy, sp: ell(c_, sx, sy, max(2, 0.8 * sp), max(1.5, 0.5 * sp), fill=hx("#8d6e63"), line=None), bias=-2)
    if s["bus"] > 0:
        bx, by = -40, tun_y(-40) - TUN_R + 0.3
        F = box(bx - 6, by, -1.3, bx + 6, by + 3.2, 1.3, YEL, tex={"f": win_tex(5, 1), "k": win_tex(5, 1)})
        F += cyl(bx - 4, by - 0.2, 1.35, 0.7, 0.4, (0.15, 0.15, 0.15), axis="z", n=8) + cyl(bx + 4, by - 0.2, 1.35, 0.7, 0.4, (0.15, 0.15, 0.15), axis="z", n=8)
        sc.faces([Face(f.V, f.col, alpha=s["bus"], tex=f.tex) for f in F])
def storm_tank(sc, s, T):
    if s["tank"] <= 0: return
    n = 14; F = []
    for q in range(n):
        t0, t1 = math.pi * q / n, math.pi * (q + 1) / n
        p0 = V(TANK_X + TANK_R * math.cos(t0), 0, -TANK_R * math.sin(t0)); p1 = V(TANK_X + TANK_R * math.cos(t1), 0, -TANK_R * math.sin(t1))
        F.append(Face([p0 + V(0, TANK_Y0, 0), p1 + V(0, TANK_Y0, 0), p1 + V(0, TANK_Y1, 0), p0 + V(0, TANK_Y1, 0)], lc(CONC, (0.3, 0.3, 0.32), 0.4 * math.sin(t0 + 0.3)), double=True, emis=0.35))
    sc.faces(F)
    lv = s["tank_lv"]
    if lv > 0.01:
        y = lerp(TANK_Y0, TANK_Y1 - 1, lv)
        sc.faces([Face([V(TANK_X - TANK_R, y, 0.02), V(TANK_X + TANK_R, y, 0.02)] + [V(TANK_X + TANK_R * math.cos(math.pi * q / 10), y, -TANK_R * math.sin(math.pi * q / 10)) for q in range(1, 10)][::-1],
                      hx("#5a9fb8"), emis=0.4, alpha=0.9, double=True)])
        sc.faces([zf(Face([V(TANK_X - TANK_R, TANK_Y0, 0.03), V(TANK_X + TANK_R, TANK_Y0, 0.03), V(TANK_X + TANK_R, y, 0.03), V(TANK_X - TANK_R, y, 0.03)], hx("#5a9fb8"), emis=0.4, alpha=0.55))])
    sc.faces(half_pipe(V(TANK_X + 30, -5.5, 0), V(TANK_X + 10, TANK_Y1, 0), 1.5, PIPE, n=6))
    if s["storm"] and s["dots"]: flow_dots(sc, [V(TANK_X + 30, -5.5, -0.3), V(TANK_X + 10, TANK_Y1 + 0.5, -0.3), V(TANK_X + 5, lerp(TANK_Y0, TANK_Y1, lv) + 1, -0.3)], T, col=hx("#90e0ef"), n=8, speed=0.6, r=1.0)
def manhole(sc, s, T):
    if s["manhole"] <= 0: return
    y1 = lerp(TRUNK[0][1], TRUNK[1][1], (MAN_X - TRUNK[0][0]) / (TRUNK[1][0] - TRUNK[0][0])) + 2.5
    sc.faces(half_pipe(V(MAN_X, 0, 0), V(MAN_X, y1, 0), 1.6, CONC, n=6))
    for q in range(int(-y1 / 0.8)):
        y = -0.6 - q * 0.8; sc.line3([V(MAN_X - 0.8, y, -0.9), V(MAN_X + 0.8, y, -0.9)], (0.75, 0.6, 0.2), 0.12, 1.0, bias=-0.5)
    sc.faces(cyl(MAN_X + 2.6, 0, -2, 1.7, 0.25, (0.35, 0.35, 0.38), n=12))
    cl = s["climb"]
    human(sc, V(MAN_X, lerp(-0.5, y1 + 0.3, cl), -0.6), 0.0, T, k=5, shirt=hx("#ff7b00"), pants=hx("#1d3557"), pose="cheer" if cl < 1 else "stand")
def pumps(sc, s, T):
    if s["pumps"] <= 0: return
    sc.faces(half_pipe(V(PUMP_X, tun_y(PUMP_X), 0), V(PUMP_X, -8, 0), 3.5, lc(PIPE, YEL, s["hl"] == "pump"), n=8))
    sc.faces(box(PUMP_X - 14, 0, -26, PUMP_X + 14, 12, -6, hx("#e9ecef"), tex={"f": win_tex(4, 2)}) + gable(PUMP_X - 14, PUMP_X + 14, -26, -6, 12, 17, hx("#457b9d"), wall=hx("#e9ecef")))
    sc.faces(cyl(PUMP_X, -12, 0, 5, 5, hx("#1e6fd9"), n=14))
    a = T * 6
    sc.line3([V(PUMP_X - 4 * math.cos(a), -9.5, 4.5 * abs(math.sin(a)) + 0.6), V(PUMP_X + 4 * math.cos(a), -9.5, 0.6)], WHITE, 0.4, 1.0, bias=-1)
    sc.faces(half_pipe(V(PUMP_X, -8, 0), V(PLANT_X - 90, -3, 0), 2.0, PIPE, n=6))
    if s["dots"]:
        flow_dots(sc, [V(PUMP_X, tun_y(PUMP_X) + 2, -0.5), V(PUMP_X, -8, -0.5), V(PLANT_X - 90, -3, -0.5)], T, col=hx("#c9a227"), n=12, speed=0.3, r=1.2)
def plant(sc, s, T):
    if s["plant"] <= 0: return
    x0 = PLANT_X - 90
    sc.faces(box(x0, 0, -40, x0 + 30, 10, -14, hx("#dee2e6"), tex={"f": win_tex(3, 1), "r": win_tex(3, 1)}))
    for q in range(5): sc.line3([V(x0 + 34 + q * 1.4, 0.5, -16), V(x0 + 34 + q * 1.4, 4, -24)], (0.3, 0.3, 0.32), 0.25, 1.0)
    for k, (cx, cz) in enumerate(((PLANT_X - 20, -40), (PLANT_X + 30, -40), (PLANT_X - 20, -95), (PLANT_X + 30, -95))):
        F = cyl(cx, 0, cz, 20, 2.5, CONC, n=28, caps=False)
        sc.faces(F)
        sc.faces([up(Face([V(cx + 19.3 * math.cos(TAU * q / 28), 2.0, cz + 19.3 * math.sin(TAU * q / 28)) for q in range(28)],
                          lc(hx("#8c7a4a"), hx("#5aa4bc"), clamp(k / 3 + s["cleanw"] * 0.6)), outline=False, spec=0.4))])
        a = T * 0.3 + k
        sc.line3([V(cx, 3.2, cz), V(cx + 20 * math.cos(a), 3.2, cz + 20 * math.sin(a))], (0.85, 0.85, 0.88), 0.9, 1.0)
        sc.faces(cyl(cx, 0, cz, 1.5, 4, (0.6, 0.6, 0.62), n=8))
    ax0 = PLANT_X + 70
    for q in range(3):
        z0 = -20 - q * 34
        sc.faces(box(ax0, 0, z0 - 26, ax0 + 60, 2.5, z0, CONC, sides="fklr"))
        sc.faces([up(Face([V(ax0 + 1, 2, z0 - 25), V(ax0 + 1, 2, z0 - 1), V(ax0 + 59, 2, z0 - 1), V(ax0 + 59, 2, z0 - 25)], hx("#7f9a65"), outline=False))])
        if s["bubbles"]:
            for b in range(16):
                r = random.Random(q * 31 + b); ph = (T * 1.2 + r.random()) % 1
                sc.sprite(V(ax0 + r.uniform(3, 57), 2.2 + ph * 1.5, z0 - r.uniform(2, 24)), lambda c_, sx, sy, sp, ph=ph: ell(c_, sx, sy, min(12, max(1.5, 0.5 * sp)), fill=WHITE, line=None, a=0.8 * (1 - ph)), bias=-1)
    out = [V(ax0 + 62, 1.2, -50), V(RIVER_X + 6, 1.2, -50)]
    sc.faces([up(Face([V(ax0 + 60, 0.3, -46), V(ax0 + 60, 0.3, -54), V(RIVER_X + 4, 0.3, -54), V(RIVER_X + 4, 0.3, -46)], CLEANW, outline=False, emis=0.2))])
    if s["cleanw"]:
        flow_dots(sc, out, T, col=WHITE, n=10, speed=0.4, r=1.0)
        for q in range(5):
            r = random.Random(q); ph = (T * 0.5 + r.random()) % 1
            sc.sprite(V(RIVER_X + 20 + r.uniform(0, 90), 0.4, -60 - r.uniform(0, 150)), lambda c_, sx, sy, sp, ph=ph: sparkle(c_, sx, sy, min(30, 2.5 * sp) * math.sin(math.pi * ph)), bias=-2)

# ------------------------------------------------------------------ state
BUILD = ["why", "slope", "branches", "shaft", "tbm", "rings", "bus", "manhole", "storm", "pumps", "plant", "bacteria", "bugs", "clean"]
def state(nm, i, lt):
    D = TL[i][1] - TL[i][0]; u = clamp(lt / max(0.5, D * 0.85))
    s = dict(small=1, trunk=1, flow=1, dots=1, shaft=1, crane=0, tun=1, rings=1, ring_x=-1e9, tbm=0, tflow=1, bus=0, manhole=1, climb=1, tank=1, tank_lv=0.2,
             storm=0, rain=0, pumps=1, plant=1, bubbles=1, cleanw=0, night=0, hl="", arrows=0, gold=0)
    if nm in BUILD:
        k = BUILD.index(nm)
        def done(n): return BUILD.index(n) < k
        s.update(small=0, trunk=0, flow=0, dots=0, shaft=0, tun=0, tflow=0, manhole=0, tank=0, pumps=0, plant=0)
        if nm in ("why", "slope"): s.update(small=1, trunk=1, flow=1, dots=1, hl="small" if nm == "slope" else "")
        if nm == "branches": s.update(small=1, trunk=clamp(u * 1.5), flow=1, dots=1, hl="trunk")
        if done("branches"): s.update(small=1, trunk=1, flow=1, dots=1)
        if nm == "shaft": s.update(shaft=clamp(u * 1.2), crane=1)
        if done("shaft"): s["shaft"] = 1
        if nm == "tbm": s.update(tun=clamp(u * 0.7), tbm=1, rings=0, ring_x=lerp(SHAFT_X, TUN_A, clamp(u * 0.7)) + 40)
        if nm == "rings": s.update(tun=lerp(0.7, 1.0, u), tbm=1, rings=0, ring_x=lerp(SHAFT_X, TUN_A, lerp(0.7, 1.0, u)) + 40)
        if nm == "bus": s.update(tun=1, bus=clamp(u * 3))
        if done("bus"): s.update(tun=1, tflow=1)
        if nm == "manhole": s.update(manhole=1, climb=clamp(u * 1.2))
        if done("manhole"): s["manhole"] = 1
        if nm == "storm": s.update(tank=1, storm=1, rain=1, tank_lv=lerp(0.1, 0.85, u))
        if done("storm"): s.update(tank=1, tank_lv=0.3)
        if nm == "pumps": s.update(pumps=1, hl="pump")
        if done("pumps"): s["pumps"] = 1
        if nm in ("plant", "bacteria", "bugs", "clean"): s.update(plant=1)
        if nm == "clean": s["cleanw"] = 1
    if nm in ("outro", "cta", "sub"): s["gold"] = 1
    return s

# ------------------------------------------------------------------ cameras
def cams(nm, i, lt, s):
    D = TL[i][1] - TL[i][0]; u = clamp(lt / max(1.0, D))
    C = {
        "hook": (V(-60, -28, 0), -0.05 + 0.15 * u, 0.06, 200 - 30 * u),
        "why": (V(-215, -3, 0), 0.15 + 0.1 * u, 0.06, 80),
        "slope": (V(-150, -5, 0), 0.0 + 0.1 * u, 0.05, 130),
        "branches": (V(10, -7, 0), 0.05 + 0.1 * u, 0.05, 105),
        "shaft": (V(SHAFT_X, -22, 0), -0.15 + 0.15 * u, 0.05, 125),
        "tbm": (V(lerp(SHAFT_X - 40, -170, u), -40, 0), 0.15, 0.04, 100),
        "rings": (V(-210, -38, 0), 0.25 - 0.1 * u, 0.04, 85),
        "bus": (V(-40, -41, 0), -0.2 + 0.1 * u, 0.04, 60),
        "manhole": (V(MAN_X, -5, 0), 0.25 - 0.1 * u, 0.06, 45),
        "storm": (V(-180, -22, 0), 0.15 - 0.1 * u, 0.06, 160),
        "pumps": (V(PUMP_X, -24, 0), -0.25 + 0.1 * u, 0.05, 120),
        "plant": (V(PLANT_X + 20, 0, -60), -0.2 + 0.25 * u, 0.6, 230),
        "bacteria": (V(PLANT_X + 100, 0, -60), 0.1 + 0.1 * u, 0.55, 170),
        "bugs": (V(PLANT_X + 100, 0, -60), 0.2 + 0.1 * u, 0.5, 170),
        "clean": (V(RIVER_X + 30, 0, -60), 0.3 + 0.2 * u, 0.4, 200),
    }
    for k in C:
        if k not in ("plant", "bacteria", "bugs", "clean"):
            sj, y_, p_, d_ = C[k]; C[k] = (sj - V(0, 0.17 * d_, 0), y_, p_, d_)
    if nm in C: return C[nm]
    tt = TL[i][0] - TL[IDX["outro"]][0] + lt
    return (V(180, -25 - 0.17 * 650, 0), -0.1 + 0.01 * tt, 0.06, 650)

# ------------------------------------------------------------------ 2D insets
def why_inset(c, lt, i, T, words):
    a = prog(lt, F_(i, 0.1), 0.4)
    if a <= 0: return
    x0, y0, w, h = 130, 880, VW - 260, 360
    panel(c, x0, y0, w, h, a)
    rrect(c, x0 + 40, y0 + 120, 120, 150, 14, fill=WHITE, lw=5, a=a); ell(c, x0 + 100, y0 + 120, 56, 22, fill=WHITE, lw=5, a=a)
    rrect(c, x0 + 230, y0 + 90, 120, 36, 10, fill=hx("#e9ecef"), lw=4, a=a); rrect(c, x0 + 280, y0 + 60, 12, 40, 4, fill=hx("#adb5bd"), lw=3, a=a)
    for q in range(4): ell(c, x0 + 284, y0 + 140 + ((T * 140 + q * 30) % 120), 6, fill=CLEANW, line=None, a=a)
    c.set_source_rgba(*PIPE, a); c.set_line_width(26); c.move_to(x0 + 100, y0 + 270); c.line_to(x0 + 100, y0 + 300); c.line_to(x0 + w - 60, y0 + 330); c.stroke()
    c.move_to(x0 + 290, y0 + 260); c.line_to(x0 + 290, y0 + 310); c.stroke()
    for q in range(5):
        u = (T * 0.35 + q / 5) % 1; ell(c, lerp(x0 + 110, x0 + w - 70, u), lerp(y0 + 302, y0 + 330, u), 9, fill=DIRTY, line=None, a=a)
    arrow2d(c, x0 + w - 70, y0 + 230, 70, RED, 0, a=a); text(c, "FAR AWAY", x0 + w - 150, y0 + 170, 40, RED, font=FONT_T, bold=False, a=a)
def map_inset(c, lt, i, T):
    a = prog(lt, F_(i, 0.15), 0.4)
    if a <= 0: return
    x0, y0, w, h = 130, 880, VW - 260, 360
    panel(c, x0, y0, w, h, a)
    pts = [(x0 + 60, y0 + 70), (x0 + 300, y0 + 150), (x0 + 520, y0 + 230), (x0 + w - 60, y0 + 290)]
    hill = [(x0 + 30, y0 + 50), (x0 + w - 30, y0 + 270)]
    c.set_source_rgba(*hx("#b7e4c7"), a); c.move_to(x0 + 30, y0 + 40); c.line_to(x0 + w - 30, y0 + 250); c.line_to(x0 + w - 30, y0 + h - 30); c.line_to(x0 + 30, y0 + h - 30); c.close_path(); c.fill()
    rev = clamp((lt - F_(i, 0.2)) / F_(i, 0.4))
    c.set_source_rgba(*PIPE, a); c.set_line_width(16); c.move_to(*pts[0])
    for p in pts[1:int(1 + rev * 3)]: c.line_to(*p)
    c.stroke()
    for k in range(3):
        if rev > k / 3 + 0.1:
            (ax, ay), (bx, by) = pts[k], pts[k + 1]; arrow2d(c, (ax + bx) / 2, (ay + by) / 2 - 40, 46, GREEN, math.atan2(by - ay, bx - ax), a=a)
    if lt > wat(META[i]["words"], "gravity"): label(c, "GRAVITY DOES THE WORK", VW / 2, y0 + h - 50, 40, col=OUT, bg=GOLD, pop=prog(lt, wat(META[i]["words"], "gravity"), 0.35))
def floors_inset(c, lt, i, words):
    a = prog(lt, wat(words, "deeper") - 0.2, 0.4)
    if a <= 0: return
    x0, y0, w, h = 700, 760, 280, 470
    panel(c, x0, y0, w, h, a)
    rrect(c, x0 + 40, y0 + 40, 90, 380, 6, fill=hx("#90e0ef"), lw=4, a=a)
    for q in range(10): c.set_source_rgba(*OUT, 0.5 * a); c.set_line_width(2); c.move_to(x0 + 40, y0 + 40 + q * 38); c.line_to(x0 + 130, y0 + 40 + q * 38); c.stroke()
    rrect(c, x0 + 170, y0 + 30, 70, 400, 8, fill=hx("#7a5230"), lw=4, a=a); rrect(c, x0 + 180, y0 + 30, 50, 400, 6, fill=(0.2, 0.2, 0.22), line=None, a=a)
    text(c, "10 FLOORS", x0 + 85, y0 + h - 20, 26, OUT, font=FONT_T, bold=False, a=a); text(c, "SHAFT", x0 + 205, y0 + h - 20, 26, OUT, font=FONT_T, bold=False, a=a)
def ring_inset(c, lt, i, T):
    a = prog(lt, F_(i, 0.15), 0.4)
    if a <= 0: return
    cx, cy = VW / 2, 1070
    panel(c, 230, 880, VW - 460, 380, a)
    n = int(7 * clamp((lt - F_(i, 0.2)) / F_(i, 0.5)))
    for k in range(7):
        if k >= n: break
        a0, a1 = TAU * k / 7 + 0.03, TAU * (k + 1) / 7 - 0.03
        c.new_path(); c.arc(cx, cy, 150, a0, a1); c.arc_negative(cx, cy, 115, a1, a0); c.close_path()
        c.set_source_rgba(*CONC, a); c.fill_preserve(); c.set_source_rgba(*OUT, a); c.set_line_width(4); c.stroke()
    if n >= 7: text(c, "1 RING!", cx, cy, 54, OUT, font=FONT_T, bold=False, a=a)
def scope_inset(c, lt, i, T, eat):
    a = prog(lt, 0.1 if not eat else 0.0, 0.4)
    if a <= 0: return
    cx, cy = VW / 2, 1060
    ell(c, cx, cy, 230, fill=hx("#e9f5db"), lw=12, a=a)
    c.save(); c.arc(cx, cy, 222, 0, TAU); c.clip()
    r = random.Random(1); eaten = clamp((lt - F_(i, 0.2)) / F_(i, 0.6)) if not eat else 1.0
    for k in range(40):
        x, y = cx + r.uniform(-200, 200), cy + r.uniform(-200, 200)
        if r.random() < eaten: continue
        ell(c, x, y, r.uniform(5, 11), fill=hx("#8c6d31"), line=None, a=a)
    for k in range(9):
        bx = cx + 150 * math.cos(T * 0.5 + k * 0.7) * math.sin(k + 1); by = cy + 150 * math.sin(T * 0.6 + k * 1.3)
        c.save(); c.translate(bx, by); c.rotate(T + k)
        rrect(c, -26, -11, 52, 22, 11, fill=[hx("#80ed99"), hx("#57cc99"), hx("#c77dff")][k % 3], lw=3, a=a)
        ell(c, 10, -3, 3, fill=OUT, line=None, a=a); ell(c, 18, -3, 3, fill=OUT, line=None, a=a)
        c.restore()
    c.restore()
def overlays(c, T, i, lt, nm, s):
    words = META[i]["words"]
    def at(k): return words[min(k, len(words) - 1)][1]
    STEPS = {"slope": (1, "ALWAYS DOWNHILL"), "branches": (2, "BRANCHES + TRUNK"), "shaft": (3, "A DEEP SHAFT"), "tbm": (4, "TUNNEL MACHINE"),
             "rings": (5, "CONCRETE RINGS"), "bus": (5, "CONCRETE RINGS"), "manhole": (6, "MANHOLES"), "storm": (7, "STORM TANKS"), "pumps": (8, "PUMPING STATIONS"),
             "plant": (9, "THE TREATMENT PLANT"), "bacteria": (10, "HELPFUL BACTERIA"), "bugs": (10, "HELPFUL BACTERIA")}
    if nm in STEPS: stepper(c, STEPS[nm][0], STEPS[nm][1], lt if nm not in ("bus", "bugs") else 1.0)
    if nm == "hook":
        title(c, "HOW TO BUILD", VW / 2, 230, 74, WHITE, pop=prog(lt, 0.0, 0.4))
        title(c, "THE SEWERS", VW / 2, 345, 120, GOLD, pop=prog(lt, 0.15, 0.4)); title(c, "UNDER A CITY", VW / 2, 465, 100, GOLD, pop=prog(lt, 0.25, 0.4))
        p = prog(lt, wat(words, "hidden"), 0.35)
        if p > 0: label(c, "A HIDDEN RIVER!", VW / 2, 1200, 58, col=WHITE, bg=BLUE, pop=p)
    elif nm == "why": why_inset(c, lt, i, T, words)
    elif nm == "slope": map_inset(c, lt, i, T)
    elif nm == "branches":
        p = prog(lt, wat(words, "small"), 0.35)
        if p > 0: label(c, "SMALL PIPES", VW / 2, 1120, 54, col=OUT, bg=GOLD, pop=p)
        p = prog(lt, wat(words, "bigger"), 0.35)
        if p > 0: label(c, "BIG TRUNK PIPE", VW / 2, 1220, 54, col=WHITE, bg=BLUE, pop=p)
    elif nm == "shaft": floors_inset(c, lt, i, words)
    elif nm == "tbm":
        p = prog(lt, wat(words, "boring"), 0.35)
        if p > 0: label(c, "TUNNEL BORING MACHINE", VW / 2, 1120, 48, col=OUT, bg=GOLD, pop=p)
        p = prog(lt, wat(words, "day"), 0.35)
        if p > 0: label(c, "DAY AND NIGHT", VW / 2, 1220, 52, col=WHITE, bg=BLUE, pop=p)
    elif nm == "rings": ring_inset(c, lt, i, T)
    elif nm == "bus":
        p = prog(lt, 0.2, 0.3)
        if p > 0: title(c, "BUS SIZED!", VW / 2, 1180, 110, GOLD, pop=p)
    elif nm == "manhole":
        p = prog(lt, wat(words, "manhole"), 0.35)
        if p > 0: label(c, "MANHOLE", VW / 2, 1120, 60, col=OUT, bg=GOLD, pop=p)
        p = prog(lt, wat(words, "check"), 0.35)
        if p > 0: label(c, "CHECK THE TUNNELS", VW / 2, 1220, 50, col=WHITE, bg=BLUE, pop=p)
    elif nm == "storm":
        p = prog(lt, wat(words, "tanks"), 0.35)
        if p > 0: label(c, "GIANT STORM TANK", VW / 2, 1120, 52, col=OUT, bg=GOLD, pop=p)
        p = prog(lt, wat(words, "flood"), 0.35)
        if p > 0: label(c, "NO FLOODED STREETS", VW / 2, 1220, 50, col=WHITE, bg=BLUE, pop=p)
    elif nm == "pumps":
        p = prog(lt, wat(words, "lift"), 0.35)
        if p > 0: label(c, "PUMPS LIFT IT UP", VW / 2, 1150, 56, col=OUT, bg=GOLD, pop=p)
    elif nm == "plant":
        p = prog(lt, wat(words, "screens"), 0.35)
        if p > 0: label(c, "SCREENS CATCH TRASH", VW / 2, 1120, 50, col=OUT, bg=GOLD, pop=p)
        p = prog(lt, wat(words, "mud"), 0.35)
        if p > 0: label(c, "MUD SINKS", VW / 2, 1220, 54, col=WHITE, bg=hx("#6d4c41"), pop=p)
    elif nm == "bacteria":
        scope_inset(c, lt, i, T, False)
        p = prog(lt, wat(words, "bacteria"), 0.35)
        if p > 0: label(c, "BACTERIA EAT THE DIRT", VW / 2, 1340, 48, col=WHITE, bg=GREEN, pop=p)
    elif nm == "bugs":
        scope_inset(c, lt, i, T, True)
        p = prog(lt, 0.2, 0.3)
        if p > 0: title(c, "TINY HELPERS!", VW / 2, 760, 96, GOLD, pop=p)
    elif nm == "clean":
        p = prog(lt, wat(words, "clean"), 0.35)
        if p > 0: label(c, "CLEAN -> BACK TO THE RIVER", VW / 2, 1150, 48, col=WHITE, bg=BLUE, pop=p)
    elif nm == "outro":
        title(c, "CITY SEWERS", VW / 2, 250, 104, GOLD, pop=prog(lt, 0.0, 0.4))
        items = [("DOWNHILL PIPES", "downhill"), ("GIANT TUNNELS", "giant"), ("HUNGRY BACTERIA", "hungry")]
        for k, (t_, key) in enumerate(items):
            p = prog(lt, wat(words, key), 0.3)
            if p <= 0: continue
            y = 430 + k * 110; check(c, 170, y, 36 * pop_k(p), True); text(c, t_, 225, y, 58, WHITE, font=FONT_T, anchor="l", bold=False, stroke=OUT, sw=9, a=p)
    elif nm == "cta":
        cta_vertical(c, T, lt, words, "ICE HOTEL", "LAUNCH PAD", "a hotel made of ice", "a launch pad for rockets",
                     widx(words, "hotel") - 2, widx(words, "launch") - 2, widx(words, "or"), widx(words, "tell"))
    elif nm == "sub":
        title(c, "SEE YOU IN", VW / 2, 330, 90, WHITE, pop=prog(lt, 0.0, 0.4)); title(c, "THE NEXT BUILD!", VW / 2, 450, 96, GOLD, pop=prog(lt, 0.2, 0.4))
        like_sub(c, VW / 2, 860, prog(lt, at(0), 0.35), prog(lt, at(2), 0.35), T)
    if nm != "cta": subtitles(c, T, i, lt, y=SUB_Y, size=54)
def layer_tags(c, nm):
    if nm not in ("hook", "shaft", "outro"): return
    for (ya, yb, col, lab) in LAYERS:
        p = cam.proj(V(X0 + 30, (ya + max(yb, -50)) / 2, 0.5))
        if p and 0 < p[0] < VW and 600 < p[1] < VH - 650: label(c, lab, max(130, p[0] + 80), p[1], 30, col=WHITE, bg=lc(col, (0, 0, 0), 0.3))

# ------------------------------------------------------------------ frame
def frame(c, f):
    T = f / FPS; i = line_at(T); nm = ORDER[i]; lt = T - TL[i][0]
    s = state(nm, i, lt)
    t, yaw, pitch_, dist = cams(nm, i, lt, s)
    cam.orbit(t, yaw, pitch_, dist)
    gold, storm = s["gold"], s["rain"]
    top = lc(lc((0.2, 0.45, 0.85), (0.25, 0.25, 0.5), gold), (0.35, 0.38, 0.46), storm)
    mid = lc(lc((0.5, 0.72, 0.95), (0.92, 0.55, 0.42), gold), (0.52, 0.55, 0.6), storm)
    hor = lc(lc((0.85, 0.92, 0.97), (1.0, 0.74, 0.5), gold), (0.68, 0.7, 0.74), storm)
    sun = lc((-0.45, 0.62, 0.62), (-0.7, 0.42, 0.55), gold)
    sky(c, cam, top, mid, hor, sun_dir=sun if not storm else None, sun_col=lc((1, 0.95, 0.8), (1, 0.62, 0.32), gold))
    mountains(c, cam, hor); clouds(c, cam, T, a=0.8, dark=0.6 * storm)
    sc = Scene(cam, light=sun, amb=0.55, fog=hor, fog_d=0.0004, sun=lc(lc((1.0, 0.97, 0.9), (1.0, 0.75, 0.55), gold), (0.78, 0.8, 0.86), storm), shadow_a=0.18 * (1 - storm))
    S = static(); sc.ground(S["S"]); sc.ground(S["G"])
    city(sc, s, T); network(sc, s, T); shaft(sc, s, T); tunnel(sc, s, T); storm_tank(sc, s, T); manhole(sc, s, T); pumps(sc, s, T); plant(sc, s, T)
    sc.render(c)
    if gold: sun_rays(c, cam, sun, 0.5, T)
    if storm: shade(c, (0.1, 0.12, 0.18), 0.12); rain(c, T, 0.45)
    vignette(c, 0.3)
    layer_tags(c, nm)
    overlays(c, T, i, lt, nm, s)

if __name__ == "__main__":
    main(frame)
