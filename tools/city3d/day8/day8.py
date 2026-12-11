"""Build a City From Scratch - Day 8: the stone granary.   python3 day8.py stills all 0.6 | render"""
import os, sys, re
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE)); sys.path.insert(0, HERE)
from world import *
from school import *
from well import *
from granary import *
from cta import *
from script import LINES
AUDIO = os.environ.get("AUDIO", "/tmp/claude-0/s/512809031977/scratchpad/d8/voice")

LONG = ("join0", "join1", "share", "title", "prev3", "sad", "idea", "math", "cat", "safe", "end2", "plows", "carve")
PAD = {i: (0.9 if nm.startswith("ch") or nm in LONG else 0.45) for i, (_, _, nm) in enumerate(LINES)}
PAD[len(LINES) - 1] = 2.5
META, TL, TOTAL, ORDER = setup(LINES, os.path.join(AUDIO, "lines.json"), PAD, start=0.6)
IDX = {n: k for k, n in enumerate(ORDER)}
cam = Cam(fov=42)
def after(i, nm): return i >= IDX[nm]
def ramp(lt, i, a, b): return clamp((lt - F_(i, a)) / max(0.01, F_(i, b) - F_(i, a)))
def _n(w): return re.sub(r"[^a-z0-9']", "", w.lower())
def wat(i, key, nth=0, fb=0.5):
    k = 0
    for w, s, e in META[i]["words"]:
        if _n(w).startswith(key):
            if k == nth: return s
            k += 1
    return F_(i, fb)
def wat_k(Wd, key, nth):
    k = 0
    for j, (w, s, e) in enumerate(Wd):
        if _n(w).startswith(_n(key)):
            if k == nth: return j
            k += 1
    return 0

WELL_DONE = dict(depth=12, lining=11, wall=1, apron=1, roof=1, crank=1, spin=0, bucket=0, lowered=True, full=False, onwall=True)
HALL_SACKS = (HALL[0] + 1.0, HALL[2] + 2.0)
DRY = (GX + 9.0, GZ - 7.0)                     # drying cloth for the threshed grain
THRESH = (GX + 10.0, GZ + 5.0)
STEP_TOP = V(STEPS_X0 + 0.2, FL - 0.05, GZ)
CARVE = [0.3, 0.75, 1.2, 1.65, 2.1]            # angles of the smoothed stones on the well wall (camera side)
GIRL_SHIRT = (0.85, 0.25, 0.25)
FAMILY = [(0, 0.0, 0.0, 1.05, False, (0.25, 0.42, 0.72)), (1, 1.1, 0.5, 0.98, True, (0.32, 0.6, 0.38)), (2, 0.6, -0.9, 0.62, True, GIRL_SHIRT)]
FAM_AT = (STEPS_X0 + 4.0, GZ + 2.5)

def girl(sc, P, yaw, T, pose="stand", walk=0.0):
    human(sc, P, yaw, T, k=2, s=0.62, dress=True, shirt=GIRL_SHIRT, pose=pose, walk=walk, cast=True)
def crowd_pts(n=22, C=(GX + 9.0, GZ), R0=5.0):
    out = []
    for j in range(n):
        rr = random.Random(j + 800); ang = -1.3 + j / n * 2.6 + rr.uniform(-0.06, 0.06); R = R0 + rr.uniform(0, 4.0)
        out.append((C[0] + R * math.cos(ang), C[1] + R * math.sin(ang), math.atan2(-math.cos(ang), -math.sin(ang)), j))
    return out
def newcomer(j, u):
    rr = random.Random(j + 500); o = -RAMP - 6 - j * 2.3 + u * 70; z = ((j % 3) - 1) * 1.15 + rr.uniform(-0.2, 0.2); return o, z

# ------------------------------------------------------------------ the old way: sacks in the market hall + rats
def hall_sacks(sc, T, rats_on, rot=0.0):
    x0, z0 = HALL_SACKS; y = mk_y(x0, z0); F = []
    for i in range(5):
        for j in range(3):
            col = lc((0.83, 0.68, 0.47), (0.45, 0.5, 0.3), rot * (0.4 + 0.6 * ((i + j) % 2)))
            F += cyl(x0 + i * 0.75, y, z0 + j * 0.8, 0.34, 0.7, col, n=8, r2=0.24)
    for i in range(3): F += cyl(x0 + 0.4 + i * 0.75, y + 0.7, z0 + 0.4, 0.34, 0.7, (0.83, 0.68, 0.47), n=8, r2=0.24)
    sc.faces(F)
    if rats_on:
        for k in range(6):
            sc.sprite(V(x0 + 3.8 + 0.2 * k, y + 0.03, z0 + 1.6 + 0.1 * k), lambda c_, sx, sy, s: ell(c_, sx, sy, max(2, 0.12 * s), max(1, 0.05 * s), fill=(0.95, 0.82, 0.45), line=None))
        for k in range(6):
            a = T * (1.4 + 0.3 * k) + k * 1.3; R = 1.8 + 0.3 * k
            px, pz = x0 + 1.5 + R * math.cos(a), z0 + 0.8 + R * math.sin(a) * 0.8
            rat(sc, V(px, y, pz), a + math.pi / 2)

def carve_stones(sc, a):
    """lighter, smoothed stones on the outside of the well wall, ready for carving"""
    if a <= 0: return
    F = []
    for ang in CARVE:
        c0, s0 = math.cos(ang), math.sin(ang); R = 1.62
        P = V(WX + R * c0, GY + 0.42, WZ + R * s0); t = V(-s0, 0, c0) * 0.32; u = V(0, 0.2, 0)
        F.append(Face([P - t - u, P + t - u, P + t + u, P - t + u][::-1], lc((0.86, 0.84, 0.78), WHITE, 0.1 * a), bias=0.4))
    sc.faces(F)

def fields_gold(sc, a):
    """ripe golden wheat over the fields at harvest time"""
    if a <= 0: return
    x0, x1, z0, z1 = FIELDS; F = []
    for i in range(3):
        for j in range(4):
            xa = lerp(x0, x1, i / 3) + 1.1; xb = lerp(x0, x1, (i + 1) / 3) - 1.1; za = lerp(z0, z1, j / 4) + 1.1; zb = lerp(z0, z1, (j + 1) / 4) - 1.1
            F.append(Face([at(xa, za, 0.32), at(xa, zb, 0.32), at(xb, zb, 0.32), at(xb, za, 0.32)], lc((0.88, 0.7, 0.28), (0.95, 0.8, 0.35), (i + j) % 2 * 0.5),
                          tex=grid_tex(1, 9, col=(0.6, 0.45, 0.15), a=0.35, vlines=False), outline=False, bias=7))
    sc.ground(F)

def drying(sc, a):
    if a <= 0: return
    x, z = DRY; w, d = 3.2, 2.2
    sc.ground([Face([at(x - w, z - d, 0.08), at(x - w, z + d, 0.08), at(x + w, z + d, 0.08), at(x + w, z - d, 0.08)], (0.92, 0.88, 0.78), outline=False, bias=9),
               Face([at(x - w + 0.3, z - d + 0.3, 0.12), at(x - w + 0.3, z + d - 0.3, 0.12), at(x - w + 0.3 + (2 * w - 0.6) * a, z + d - 0.3, 0.12), at(x - w + 0.3 + (2 * w - 0.6) * a, z - d + 0.3, 0.12)],
                    GRAIN, tex=grid_tex(14, 9, col=(0.7, 0.5, 0.2), a=0.3), outline=False, bias=9.5)])

# ------------------------------------------------------------------ people
def people(sc, st, T, nm, i, lt):
    if nm == "join0":
        for kk, ox, oz, s, dress, shirt in FAMILY: human(sc, at(FAM_AT[0] + ox, FAM_AT[1] + oz), math.pi / 2 + 0.25, T, k=kk, s=s, dress=dress, shirt=shirt, cast=True)
    if nm == "carve":
        human(sc, at(WX + 1.0, WZ + 2.6), math.pi + 0.2, T, k=91, pose="chop", cast=True)
    if nm in ("need",):
        human(sc, at(HALL_SACKS[0] + 4.0, HALL_SACKS[1] + 3.0), -2.4, T, k=93, pose="carry", carry=True, walk=0.0, cast=True)
    if nm == "sad":
        x0, z0 = HALL_SACKS; girl(sc, at(x0 + 4.2, z0 + 2.6), -2.0, T, pose="belly")
        human(sc, at(x0 + 5.0, z0 + 1.4), -2.4, T, k=1, dress=True, shirt=(0.32, 0.6, 0.38), cast=True)
    if st["workers"]:
        for j in range(4):
            u = (T * 0.08 + j / 4) % 1; ang = 2.6 + j * 0.5; R = lerp(11, HXW + 2.0, abs(math.sin(u * math.pi)))
            human(sc, at(GX + R * math.cos(ang), GZ + R * math.sin(ang)), ang + (math.pi / 2 if u < 0.5 else -math.pi / 2), T, k=80 + j, walk=1.0, carry=True)
        human(sc, at(GX + HXW + 1.6, GZ - HZD - 1.0), -2.3, T, k=88, pose="chop", cast=True)
    if st["harvest"]:
        x0, x1, z0, z1 = FIELDS
        for j in range(10):
            rr = random.Random(j + 70); x = lerp(x0 + 4, x1 - 4, rr.random()); z = lerp(z0 + 4, z1 - 4, rr.random())
            human(sc, at(x, z), rr.uniform(0, TAU), T, k=200 + j, pose="chop", dress=rr.random() < 0.4)
        for j in range(4):
            a = j * TAU / 4 + 0.4; human(sc, at(THRESH[0] + 1.6 * math.cos(a), THRESH[1] + 1.6 * math.sin(a)), a + math.pi, T, k=220 + j, pose="chop", cast=True)
        sc.ground([Face([at(THRESH[0] + 1.3 * math.cos(TAU * q / 12), THRESH[1] + 1.3 * math.sin(TAU * q / 12), 0.06) for q in range(12)][::-1], (0.85, 0.72, 0.4), outline=False, bias=9)])
        for j in range(3): human(sc, at(DRY[0] - 2 + j * 2, DRY[1] + 3.0), math.pi, T, k=230 + j, pose="pull" if j == 1 else "stand")
    if st["carriers"]:
        for j in range(6):
            u = (T * 0.07 + j / 6) % 1
            if u < 0.55:                                    # walk from the drying cloth to the steps
                v = u / 0.55; P = (lerp(DRY[0], STEPS_X0 + 2.8, v), lerp(DRY[1] + 2.2, GZ + 0.3 * (j % 2), v)); yaw = math.atan2(STEPS_X0 + 2.8 - DRY[0], GZ - DRY[1] - 2.2)
                human(sc, at(*P), yaw, T, k=240 + j, walk=1.0, carry=True)
            elif u < 0.8:                                   # climb the steps
                v = (u - 0.55) / 0.25; x = lerp(STEPS_X0 + 2.6, STEPS_X0 + 0.3, v); y = lerp(hfn(x, GZ), FL, clamp((STEPS_X0 + 2.2 - x) / 1.9))
                human(sc, V(x, y, GZ + 0.25 * (j % 2 - 0.5)), -math.pi / 2, T, k=240 + j, walk=1.0, carry=True)
            else:                                           # walk back empty
                v = (u - 0.8) / 0.2; P = (lerp(STEPS_X0 + 3.0, DRY[0] + 1.5, v), lerp(GZ + 1.6, DRY[1] + 2.8, v))
                human(sc, at(*P), math.atan2(DRY[0] + 1.5 - STEPS_X0 - 3, DRY[1] + 2.8 - GZ - 1.6), T, k=240 + j, walk=1.0)
    if st["cat"]:
        u = (T * 0.25) % 1; x = GX + lerp(-1.8, 1.8, abs(2 * u - 1)); z = GZ - 1.9 + 0.4 * math.sin(T)
        cat(sc, at(x, z), math.pi / 2 if u < 0.5 else -math.pi / 2, T)
    if nm == "cat":
        girl(sc, at(GX + HXW + 0.6, GZ - 4.4), -0.9, T, pose="point")
    if st["winter_q"]:
        for j in range(7):
            P = (STEPS_X0 + 3.2 + j * 1.15, GZ + 0.2 * math.sin(j)); rr = random.Random(j + 900)
            human(sc, at(*P), -math.pi / 2, T, k=300 + j, s=rr.uniform(0.62, 1.05) if j % 3 == 2 else rr.uniform(0.92, 1.05), dress=rr.random() < 0.45, carry=j == 0, pack=j % 2 == 1)
        human(sc, V(STEPS_X0 + 0.25, FL, GZ - 0.4), math.pi / 2, T, k=310, pose="carry", carry=True)
    if st["crowd"]:
        for (x, z, yaw, j) in crowd_pts():
            rr = random.Random(j); human(sc, at(x, z), yaw, T, k=120 + j, s=rr.uniform(0.6, 1.05) if j % 4 == 0 else rr.uniform(0.92, 1.05), dress=rr.random() < 0.45,
                                         pose="cheer" if st["cheer"] and j % 3 == 0 else "stand")
    if st["comers"] is not None:
        u = st["comers"]
        for j in range(30):
            o, z = newcomer(j, u); rr = random.Random(j)
            human(sc, on_bridge(o, z), math.pi / 2, T, k=40 + j, s=rr.uniform(0.6, 1.05) if j % 4 == 0 else rr.uniform(0.9, 1.05), walk=1.0 if u < 1 else 0.0, dress=rr.random() < 0.4, pack=True)
    if nm == "plows":
        x0, x1, z0, z1 = FIELDS; P = at(x1 - 6, z1 - 5)
        human(sc, P, 0.6, T, k=400, pose="pull", cast=True)
        sc.faces(rot_faces(box(P[0] - 0.08, P[1], P[2] + 0.7, P[0] + 0.08, P[1] + 0.12, P[2] + 2.4, WOOD) + box(P[0] - 0.06, P[1] - 0.05, P[2] + 2.3, P[0] + 0.06, P[1] + 0.5, P[2] + 2.42, WOOD_D)
                           + box(P[0] + 0.2, P[1] - 0.02, P[2] + 1.6, P[0] + 0.32, P[1] + 0.06, P[2] + 2.3, WOOD_D), P, 0.6))
        human(sc, at(x1 - 4, z1 - 3.5), -2.2, T, k=401, pose="belly")

# ------------------------------------------------------------------ state per line
ENV = {nm: (0.0, 0.0, 0.0, 0.0, 0.0) for nm in ORDER}
ENV["prev1"] = (0, 0, 0.45, 0, 0)
for nm in ("rats", "sad"): ENV[nm] = (0.65, 0, 0, 0, 0)
for nm in ("ch4", "harvest", "carry", "full", "cat"): ENV[nm] = (0, 0, 0.3, 0, 0)
for nm in ("winter", "safe"): ENV[nm] = (0, 0.25, 0, 0, 1.0)
for nm in ("end2", "recap"): ENV[nm] = (0, 0, 0.35, 0, 0)
for nm in ("grow", "cta", "sub"): ENV[nm] = (0, 0, 0.5, 0, 0)
ENV["plows"] = (0, 0, 0, 0.3, 0)
def env_at(i, lt):
    cur = ENV[ORDER[i]]
    if i == 0 or lt > 1.6: return cur
    prv = ENV[ORDER[i - 1]]; u = ease(lt / 1.6); return tuple(lerp(a, b, u) for a, b in zip(prv, cur))

def state(i, lt):
    nm = ORDER[i]; k = i
    def P(n, a=0.05, b=0.9):
        if k > IDX[n]: return 1.0
        if k < IDX[n]: return 0.0
        return ease(ramp(lt, i, a, b))
    built = k >= IDX["spot"]
    g = gempty()
    if built:
        g = gempty(ghost=(1.0 if nm == "spot" and lt > wat(i, "dry") else 0.0), stakes=P("spot", 0.55, 0.8) if k <= IDX["legs"] else 0.0,
                   legs=P("legs", 0.2, 0.9), caps=P("caps", 0.12, 0.45), beams=P("beams", 0.05, 0.5), floor=P("beams", 0.5, 0.95),
                   walls=P("walls", 0.05, 0.85), vents=P("vents", 0.1, 0.6), roof=P("roof", 0.05, 0.75), door=P("door", 0.05, 0.4), bar=P("door", 0.5, 0.8),
                   steps=P("steps", 0.05, 0.4), bins=P("bins", 0.05, 0.6), fill=0.0)
        if nm == "idea": g = gempty(ghost=prog(lt, wat(i, "granary"), 0.5))
        g["fill"] = 0.05 * P("bins") + 0.95 * P("carry", 0.1, 0.95)
    if nm == "idea": g = gempty(ghost=prog(lt, wat(i, "granary"), 0.5))
    g["cut"] = nm in ("bins", "full")
    if nm == "steps" or nm in ("harvest", "carry", "winter"): g["door_open"] = 1.4 if nm != "steps" else 0.0
    if nm in ("harvest", "carry", "full", "winter", "safe", "cat"): g["bar"] = 0.0 if nm in ("carry", "winter", "harvest") else 1.0
    st = dict(g=g, workers=nm in ("legs", "caps", "beams", "walls", "vents", "roof"), harvest=nm in ("ch4", "harvest"), dry=P("harvest", 0.4, 0.9) if k <= IDX["carry"] else 0.0,
              gold_fields=1.0 if IDX["ch4"] <= k <= IDX["harvest"] else 0.0, carriers=nm in ("carry",), cat=nm in ("air", "cat", "safe"),
              winter_q=nm in ("winter",), crowd=nm in ("end2", "sub"), cheer=nm in ("end2", "sub"), comers=ramp(lt, i, 0.0, 0.9) if nm == "grow" else None,
              hall=nm in ("need", "rats", "sad", "math"), rats_on=nm in ("rats", "sad"), rot=ramp(lt, i, 0.6, 0.95) if nm == "rats" else (1.0 if nm in ("sad", "math") else 0.0),
              carve=1.0 if k >= IDX["carve"] else 0.0)
    return st

# ------------------------------------------------------------------ cameras  (target, yaw, pitch, dist)
def cams(nm, st, lt, i):
    Vc = at(VX, VZ, 2); SC_C = V(SX, YF + 2.0, SZ); WC = V(WX, GY + 1.0, WZ); HS = at(HALL_SACKS[0] + 1.5, HALL_SACKS[1] + 0.8, 0.5)
    G = GC; GL = V(GX, PB - 0.4, GZ); GS = V(STEPS_X0, FL - 0.4, GZ)
    d = {
        "prev1": (Vc, 0.3 + 0.03 * lt, 0.45, 150), "prev2": (WC, 0.85 + 0.03 * lt, 0.3, 16), "prev3": (on_bridge(-12, 0, 0.5), 0.55 + 0.02 * lt, 0.2, 40),
        "title": (at(GX + 10, GZ, 3), 0.75 + 0.03 * lt, 0.32, 120), "join0": (at(FAM_AT[0] - 1.5, FAM_AT[1], 1.6), 1.82 + 0.02 * lt, 0.14, 10),
        "carve": (V(WX + 0.9, GY + 0.6, WZ + 1.0), 0.95 + 0.02 * lt, 0.18, 6.5),
        "need": (HS + V(1, 0.5, 0), 2.3 + 0.02 * lt, 0.35, 11), "rats": (HS, 2.4 + 0.02 * lt, 0.4, 7.5), "sad": (at(HALL_SACKS[0] + 4.4, HALL_SACKS[1] + 2.4, 0.55), 1.2, 0.1, 3.4),
        "math": (HS, 2.2 + 0.02 * lt, 0.3, 12), "idea": (G, 0.95 + 0.03 * lt, 0.35, 40),
        "ch1": (G, 1.1, 0.45, 60), "spot": (at(GX - 8, GZ - 10, 2), 0.9 + 0.015 * lt, 0.62, 150), "legs": (GL, 0.9 + 0.03 * lt, 0.3, 18),
        "caps": (V(GX + 2.4, PB - 0.4, GZ + 3.3), 0.75 + 0.02 * lt, 0.12, 5.5), "air": (V(GX, PB - 0.8, GZ - 1.5), 1.45 + 0.02 * lt, 0.05, 9),
        "ch2": (G, 0.9, 0.35, 34), "beams": (V(GX, PB, GZ), 0.7 + 0.03 * lt, 0.55, 18), "walls": (G, 0.85 + 0.03 * lt, 0.3, 22),
        "vents": (V(GX - HXW, FL + WHT - 0.7, GZ), -0.95 + 0.03 * lt, 0.12, 9), "share": (G, 0.7 + 0.02 * lt, 0.3, 24),
        "ch3": (G, 0.9, 0.3, 30), "roof": (V(GX, EAVE, GZ), 0.75 + 0.03 * lt, 0.3, 22), "door": (V(GX + HXW, FL + 1.1, GZ), 1.45 + 0.02 * lt, 0.1, 6.5),
        "steps": (GS + V(0.8, 0, 0), 2.6 + 0.02 * lt, 0.15, 6), "join1": (G, -0.3 + 0.02 * lt, 0.3, 26),
        "bins": (V(GX - 1.0, FL + 0.8, GZ - 1.6), 0.55 + 0.02 * lt, 0.7, 10), "ch4": (at(-8, -55, 3), 0.9, 0.45, 70),
        "harvest": (at(GX - 2, GZ - 6, 1.5), 0.9 + 0.02 * lt, 0.4, 42), "carry": (V(STEPS_X0 + 2, FL - 0.8, GZ), 1.25 + 0.03 * lt, 0.25, 15),
        "full": (V(GX - 1.0, FL + 1.2, GZ - 1.6), 0.6 + 0.02 * lt, 0.65, 11), "cat": (V(GX + 0.5, PB - 0.6, GZ - 1.9), 1.62, 0.14, 6.5),
        "winter": (V(STEPS_X0 + 3, FL - 0.5, GZ), 1.1 + 0.02 * lt, 0.25, 20), "safe": (G, 0.8 + 0.03 * lt, 0.3, 26),
        "end2": (G, 0.95 + 0.03 * lt, 0.3, 30), "recap": (at(40, 10, 2), 0.7 + 0.02 * lt, 0.55, 170), "grow": (on_bridge(-12, 0, 0.5), 0.55 + 0.02 * lt, 0.2, 40),
        "plows": (at(FIELDS[1] - 5, FIELDS[3] - 4, 0.8), 0.6 + 0.02 * lt, 0.25, 9), "cta": (G, 0.6, 0.3, 60), "sub": (G + V(4, 0, 0), 0.95 + 0.02 * lt, 0.3, 26)}
    return d.get(nm, (G, 0.8, 0.3, 50))

# ------------------------------------------------------------------ overlays
def hud(c, i, lt, nm):
    if nm.startswith("ch") or nm in ("title", "end2", "cta", "sub", "prev1", "sad", "cat"): return
    pop = 260
    if after(i, "grow"): pop = int(lerp(260, 290, clamp((lt - F_(i, 0.5)) / 2.0) if nm == "grow" else 1.0))
    cm = 90
    if after(i, "recap"): cm = int(lerp(90, 94, clamp((lt - F_(i, 0.7)) / 1.5) if nm == "recap" else 1.0))
    rrect(c, 34, 30, 380, 140, 26, fill=hx("#0b0f1a"), lw=4, a=0.72)
    text(c, "POPULATION", 60, 68, 30, (0.8, 0.85, 0.95), anchor="l"); text(c, f"{pop}", 390, 68, 40, GOLD, font=FONT_T, anchor="r", bold=False)
    text(c, "COMFORT", 60, 120, 30, (0.8, 0.85, 0.95), anchor="l")
    rrect(c, 210, 104, 150, 30, 12, fill=hx("#2b2d42"), line=None)
    rrect(c, 210, 104, 150 * cm / 100, 30, 12, fill=lc(RED, GREEN, clamp(cm / 60)), line=None)
    text(c, f"{cm}%", 390, 120, 30, WHITE, anchor="r")
    text(c, "DAY 8", 60, 200, 34, WHITE, font=FONT_T, anchor="l", bold=False)
def tag3(c, s, x, y, P, a=1.0, size=40, col=OUT, bg=CREAM):
    if a <= 0: return
    p = cam.proj(P)
    if p:
        c.set_source_rgba(*WHITE, a); c.set_line_width(4); c.move_to(x, y + size * 0.6); c.line_to(p[0], p[1]); c.stroke()
        ell(c, p[0], p[1], 8, fill=WHITE, lw=3, a=a)
    label(c, s, x, y, size, col=col, bg=bg, pop=a)
def term(c, s, lt, t0, bg=GOLD, col=OUT, y=120):
    label(c, s, VW / 2, y, 60, col=col, bg=bg, pop=prog(lt, t0, 0.35))
def chapter_card(c, lt, n, title_):
    a = prog(lt, 0.0, 0.4) * (1 - prog(lt, 2.6, 0.5))
    if a <= 0: return
    rrect(c, 0, VH / 2 - 120, VW, 240, 0, fill=(0, 0, 0), line=None, a=0.5 * a)
    text(c, f"CHAPTER {n}", VW / 2, VH / 2 - 50, 50, GOLD, font=FONT_T, a=a, bold=False)
    title(c, title_, VW / 2, VH / 2 + 45, 100, WHITE, pop=prog(lt, 0.15, 0.45))
def check_x(c, x, y, ok, a):
    if a <= 0: return
    ell(c, x, y, 40, fill=GREEN if ok else RED, lw=4, a=a); c.set_source_rgba(*WHITE, a); c.set_line_width(10); c.set_line_cap(cairo.LINE_CAP_ROUND)
    if ok: c.move_to(x - 18, y); c.line_to(x - 4, y + 15); c.line_to(x + 20, y - 15)
    else: c.move_to(x - 15, y - 15); c.line_to(x + 15, y + 15); c.move_to(x + 15, y - 15); c.line_to(x - 15, y + 15)
    c.stroke()
def elephant(c, x, y, s, a):
    c.save(); c.translate(x, y); c.scale(s, s)
    col = (0.62, 0.64, 0.7)
    rrect(c, -70, -60, 140, 85, 40, fill=col, lw=4, a=a)
    for dx in (-50, -20, 20, 50): rrect(c, dx - 12, 10, 24, 50, 6, fill=col, lw=3, a=a)
    ell(c, 75, -45, 40, fill=col, lw=4, a=a); ell(c, 55, -50, 26, 34, fill=lc(col, WHITE, 0.15), lw=3, a=a)
    c.set_source_rgba(*OUT, a); c.set_line_width(14); c.move_to(105, -30); c.curve_to(120, 10, 108, 40, 118, 55); c.stroke()
    c.set_source_rgba(*col, a); c.set_line_width(9); c.move_to(105, -30); c.curve_to(120, 10, 108, 40, 118, 55); c.stroke()
    ell(c, 85, -55, 5, fill=OUT, line=None, a=a)
    c.restore()
def scale_panel(c, lt, i, T):
    a = prog(lt, wat(i, "twenty"), 0.4)
    if a <= 0: return
    k = pop_k(a); c.save(); c.translate(VW / 2, 640); c.scale(k, k)
    rrect(c, -760, -230, 1520, 460, 40, fill=CREAM, lw=6, a=0.97)
    # grain pile on the left
    poly(c, [(-680, 120), (-560, -60), (-440, -120), (-320, -60), (-200, 120)], fill=GRAIN, lw=5)
    for q in range(40):
        r = random.Random(q); ell(c, r.uniform(-620, -260), r.uniform(-50, 110), 7, 4, fill=hx("#c9962f"), line=None)
    text(c, "20 TONNES", -440, 180, 48, OUT, font=FONT_T, bold=False)
    for dy in (-22, 22): rrect(c, -60, dy - 10, 120, 20, 8, fill=OUT, line=None)
    b = prog(lt, wat(i, "four"), 0.4)
    for q in range(4):
        e = prog(lt, wat(i, "four") + 0.15 * q, 0.3)
        if e > 0: elephant(c, 170 + q * 140 - (q % 2) * 0, 40 - (q % 2) * 90, 0.75 * pop_k(e), 1.0)
    if b > 0: text(c, "4 ELEPHANTS", 380, 180, 48, OUT, font=FONT_T, bold=False, a=b)
    c.restore()
def staddle_diagram(c, lt, t0, T):
    """side view: rat climbs the leg, can't get around the cap"""
    a = prog(lt, t0, 0.4)
    if a <= 0: return
    k = pop_k(a); c.save(); c.translate(1500, 560); c.scale(k, k)
    rrect(c, -300, -300, 600, 600, 36, fill=CREAM, lw=6)
    poly(c, [(-40, 220), (-28, -40), (28, -40), (40, 220)], fill=hx("#adb5bd"), lw=5)
    poly(c, [(-170, -40), (-150, -95), (150, -95), (170, -40)], fill=hx("#ced4da"), lw=5)
    rrect(c, -200, -150, 400, 55, 6, fill=hx("#8d6e63"), lw=4)
    rrect(c, -280, 215, 560, 20, 4, fill=hx("#7bbf6a"), line=None)
    u = (T * 0.45) % 1
    ry = lerp(200, -30, clamp(u * 1.6)); rx = 52 + (0 if u < 0.62 else -6 * math.sin(T * 14))
    c.save(); c.translate(rx, ry); c.rotate(-math.pi / 2)
    ell(c, 0, 0, 30, 15, fill=hx("#6c757d"), lw=3); ell(c, 30, 0, 14, 11, fill=hx("#868e96"), lw=3); ell(c, 40, -6, 3, fill=OUT, line=None)
    c.set_source_rgb(*hx("#e5989b")); c.set_line_width(4); c.move_to(-30, 0); c.curve_to(-60, 10, -70, -20, -95, -10); c.stroke()
    c.restore()
    if u > 0.62: check_x(c, 200, 30, False, prog(u, 0.62, 0.1)); text(c, "STUCK!", 200, 100, 46, RED, font=FONT_T, bold=False)
    text(c, "STONE MUSHROOM", 0, -240, 44, OUT, font=FONT_T, bold=False)
    c.restore()
def gap_marker(c, a):
    if a <= 0: return
    p = cam.proj(V(GX + HXW + 0.05, FL + 0.05, GZ + 0.9)); q = cam.proj(V(STEPS_X0, FL + 0.05, GZ + 0.9))
    if p and q:
        c.set_source_rgba(*GOLD, a); c.set_line_width(8); c.move_to(p[0], p[1] - 40); c.line_to(q[0], q[1] - 40); c.stroke()
        for e in (p, q): c.move_to(e[0], e[1] - 64); c.line_to(e[0], e[1] - 16); c.stroke()
        label(c, "THE GAP", (p[0] + q[0]) / 2, min(p[1], q[1]) - 120, 50, col=OUT, bg=GOLD, pop=a)
def snowfall(c, T, a, n=160):
    if a <= 0: return
    r = random.Random(9)
    for k_ in range(n):
        x = (r.uniform(0, VW) + 40 * math.sin(T + k_)) % VW; y = (r.uniform(0, VH) + T * r.uniform(60, 140)) % VH
        ell(c, x, y, r.uniform(3, 7), fill=WHITE, line=None, a=0.85 * a)
def rainfall(c, T, a):
    if a <= 0: return
    r = random.Random(4); c.set_line_width(2.5)
    for k_ in range(140):
        x = (r.uniform(0, VW) - T * 200) % VW; y = (r.uniform(0, VH) + T * r.uniform(900, 1300)) % VH
        c.set_source_rgba(0.75, 0.82, 0.95, 0.55 * a); c.move_to(x, y); c.line_to(x - 8, y + 34); c.stroke()

DEMO = [("Y", "Your name", "stores: APPLES", (0.3, 0.55, 0.9)), ("F", "Your friend", "stores: HONEY", (0.9, 0.45, 0.3)), ("Y", "Your name", "stores: POTATOES", (0.35, 0.7, 0.4)), ("F", "Your friend", "stores: CHEESE", (0.75, 0.4, 0.8))]
def overlays(c, T, i, lt, st, nm, Wd):
    if G.get("cover"): return
    if nm == "prev1": label(c, "PREVIOUSLY...", VW / 2, 120, 64, col=WHITE, bg=hx("#2b2d42"), pop=prog(lt, 0.1, 0.35))
    if nm == "prev2":
        term(c, "THE WELL", lt, wat(i, "well"))
        for j, (s_, key) in enumerate((("12 METERS DEEP", "twelve"), ("CLEAN", "clean"), ("COLD", "cold"))):
            label(c, s_, VW / 2 - 400 + j * 400, 900, 46, col=OUT, bg=CREAM, pop=prog(lt, wat(i, key), 0.3))
    if nm == "prev3": term(c, "POPULATION: 260", lt, wat(i, "two"))
    if nm == "title":
        a = prog(lt, 0.1, 0.5)
        rrect(c, 0, VH / 2 - 170, VW, 340, 0, fill=(0, 0, 0), line=None, a=0.45 * a)
        title(c, "BUILD A CITY", VW / 2, VH / 2 - 50, 140, GOLD, pop=a)
        title(c, "FROM SCRATCH", VW / 2, VH / 2 + 80, 110, WHITE, pop=prog(lt, 0.4, 0.5))
        label(c, "DAY 8: THE GRANARY", VW / 2, VH / 2 + 190, 50, col=WHITE, bg=BLUE, pop=prog(lt, 0.8, 0.4))
    if nm == "join0":
        term(c, "YOUR NAME COULD BE HERE", lt, F_(i, 0.55))
        for k_, (kk, ox, oz, s_, dr_, sh_) in enumerate(FAMILY):
            p = cam.proj(at(FAM_AT[0] + ox, FAM_AT[1] + oz, 2.4 * s_))
            if p: name_tag(c, p[0], p[1], ("YOU?", "YOUR NAME?", "YOU?")[k_], prog(lt, F_(i, 0.5) + 0.3 * k_, 0.4), bob=T + k_)
        label(c, "STAY TO THE END", VW / 2, 215, 42, col=WHITE, bg=RED, pop=prog(lt, F_(i, 0.15), 0.3))
    if nm == "carve":
        term(c, "YOUR WORDS IN STONE", lt, wat(i, "words"))
        for k_, ang in enumerate(CARVE[1:4]):
            p = cam.proj(V(WX + 1.65 * math.cos(ang), GY + 0.42, WZ + 1.65 * math.sin(ang)))
            if p: name_tag(c, p[0], p[1] - 30, "YOUR WORD?", prog(lt, wat(i, "ready") + 0.3 * k_, 0.4), bob=T + k_)
    if nm == "need":
        tag3(c, "GRAIN SACKS", 1400, 260, at(HALL_SACKS[0] + 1.5, HALL_SACKS[1] + 0.8, 1.2), prog(lt, wat(i, "sacks"), 0.4), 46)
        tag3(c, "ON THE FLOOR", 560, 820, at(HALL_SACKS[0] + 0.5, HALL_SACKS[1] - 0.3, 0.05), prog(lt, wat(i, "floor"), 0.4), 44, bg=hx("#ffb4a2"))
    if nm == "rats":
        term(c, "RATS + MICE", lt, wat(i, "rats"), bg=RED, col=WHITE)
        rainfall(c, T, prog(lt, wat(i, "rains"), 0.5))
        label(c, "DAMP = ROT", VW / 2, 900, 56, col=WHITE, bg=hx("#606c38"), pop=prog(lt, wat(i, "rot"), 0.3))
    if nm == "math": scale_panel(c, lt, i, T)
    if nm == "idea":
        term(c, "DRY + COOL + NO RATS", lt, wat(i, "dry"))
        label(c, "A GRANARY", VW / 2, 900, 80, col=OUT, bg=GOLD, pop=prog(lt, wat(i, "granary"), 0.35))
    for k, (cn, tt) in enumerate((("ch1", "RAT PROOF LEGS"), ("ch2", "THICK WALLS"), ("ch3", "ROOF AND DOOR"), ("ch4", "THE HARVEST"))):
        if nm == cn: chapter_card(c, lt, k + 1, tt)
    if nm == "spot":
        tag3(c, "HIGH + DRY", 1420, 230, at(GX, GZ, 1.0), prog(lt, wat(i, "high"), 0.4), 50, bg=GOLD)
        tag3(c, "FIELDS", 480, 240, at(-8, -60, 0.5), prog(lt, wat(i, "fields"), 0.4), 44, bg=hx("#e9c46a"))
        tag3(c, "DAMP RIVER", 420, 820, at(xr(-20), -20, 0), prog(lt, wat(i, "river"), 0.4), 42, bg=hx("#a8dadc"))
    if nm == "legs": tag3(c, "STONE LEGS", 1420, 260, at(GX + 2.4, GZ + 3.3, 0.6), prog(lt, wat(i, "stone"), 0.4), 48)
    if nm == "caps":
        tag3(c, "LIKE A MUSHROOM", 520, 230, V(GX + 2.4 + 0.5, PB - 0.1, GZ + 3.3), prog(lt, wat(i, "mushroom"), 0.4), 46, bg=GOLD)
        staddle_diagram(c, lt, wat(i, "rat"), T)
    if nm == "air":
        term(c, "AIR FLOWS UNDER", lt, wat(i, "air"), bg=hx("#a8dadc"))
        tag3(c, "CAT!", 1300, 760, V(GX, PB - 0.3, GZ - 1.9), prog(lt, wat(i, "cats"), 0.4), 50, bg=hx("#ffb703"))
    if nm == "beams":
        tag3(c, "OAK BEAMS", 520, 230, V(GX - 2.4, PB + 0.2, GZ - 2.0), prog(lt, wat(i, "oak"), 0.4), 46)
        tag3(c, "TIGHT PLANKS", 1420, 230, V(GX + 1.0, FL, GZ + 1.0), prog(lt, wat(i, "floor"), 0.4), 46)
    if nm == "walls":
        tag3(c, "STONE WALLS", 1420, 230, V(GX + HXW, FL + 2.0, GZ + 2.0), prog(lt, wat(i, "stone"), 0.4), 46)
        label(c, "HALF A METER THICK", VW / 2, 900, 54, col=OUT, bg=GOLD, pop=prog(lt, wat(i, "half"), 0.3))
        label(c, "COOL INSIDE", VW / 2, 990, 46, col=WHITE, bg=BLUE, pop=prog(lt, wat(i, "cool"), 0.3))
    if nm == "vents":
        tag3(c, "AIR SLIT", 1400, 230, V(GX - HXW - 0.05, FL + WHT - 0.75, GZ), prog(lt, wat(i, "slits"), 0.4), 48)
        tag3(c, "WILLOW SCREEN", 560, 230, V(GX - HXW - 0.05, FL + WHT - 0.75, GZ - 2.6), prog(lt, wat(i, "willow"), 0.4), 44)
        b = prog(lt, wat(i, "air", 1), 0.3); label(c, "AIR", 700, 900, 48, col=WHITE, bg=BLUE, pop=b); check_x(c, 820, 900, True, b)
        b = prog(lt, wat(i, "mice"), 0.3); label(c, "MICE + BIRDS", 1180, 900, 48, col=OUT, bg=CREAM, pop=b); check_x(c, 1390, 900, False, b)
    if nm == "share": share_btn(c, VW / 2, 860, prog(lt, wat(i, "share"), 0.3), T)
    if nm == "roof":
        tag3(c, "CLAY TILES", 1420, 230, V(GX, RIDGE_Y - 0.6, GZ), prog(lt, wat(i, "clay"), 0.4), 48)
        tag3(c, "WIDE EDGES", 520, 230, V(GX - HXW - 0.9, EAVE + 0.1, GZ - HZD), prog(lt, wat(i, "wide"), 0.4), 46)
    if nm == "door":
        tag3(c, "THICK OAK DOOR", 1420, 230, V(GX + HXW + 0.1, FL + 1.6, GZ + 0.4), prog(lt, wat(i, "oak"), 0.4), 46)
        tag3(c, "WOODEN BAR", 500, 820, V(GX + HXW + 0.3, FL + 1.1, GZ - 0.6), prog(lt, wat(i, "bar"), 0.4), 46)
    if nm == "steps":
        term(c, "THE CLEVER TRICK", lt, wat(i, "clever"))
        gap_marker(c, prog(lt, wat(i, "short"), 0.4))
        b = prog(lt, wat(i, "rats"), 0.3); label(c, "RATS", 640, 900, 48, col=OUT, bg=CREAM, pop=b); check_x(c, 770, 900, False, b)
        b = prog(lt, wat(i, "people"), 0.3); label(c, "PEOPLE", 1180, 900, 48, col=WHITE, bg=BLUE, pop=b); check_x(c, 1340, 900, True, b)
    if nm == "join1":
        label(c, "WHAT WOULD YOU STORE?", 560, 180, 56, col=OUT, bg=GOLD, pop=prog(lt, wat(i, "store"), 0.3))
        comments_panel(c, lt, wat(i, "write"), T, DEMO, "YOUR NAME + WHAT YOU'D STORE")
    if nm == "bins":
        x1 = GX + 0.6
        for j, (s_, col) in enumerate(BINS):
            z = GZ - HZD + WT + 0.15 + j * 1.25 + 0.55
            tag3(c, s_, 360 + j * 0 if False else [480, 960, 1440][j], 230, V(x1 - 0.5, FL + 1.95, z), prog(lt, wat(i, s_.lower()), 0.4), 48, bg=GOLD)
        tag3(c, "SLIDE", 1500, 860, V(x1 + 0.3, FL + 0.3, GZ - HZD + WT + 0.15 + 0.55), prog(lt, wat(i, "slide"), 0.4), 44)
    if nm == "harvest":
        tag3(c, "BEATING THE GRAIN", 1400, 230, at(THRESH[0], THRESH[1], 1.0), prog(lt, wat(i, "beaten"), 0.4), 44)
        tag3(c, "DRYING IN THE SUN", 520, 230, at(DRY[0], DRY[1], 0.2), prog(lt, wat(i, "dried"), 0.4), 44, bg=GOLD)
        label(c, "3 DAYS", VW / 2, 900, 56, col=WHITE, bg=hx("#fb8500"), pop=prog(lt, wat(i, "three"), 0.3))
    if nm == "carry": term(c, "SACK BY SACK", lt, wat(i, "sack"))
    if nm == "full": term(c, "FULL TO THE ROOF", lt, wat(i, "full"), bg=GREEN, col=WHITE)
    if nm in ("winter", "safe"): snowfall(c, T, 1.0 if nm == "safe" else prog(lt, wat(i, "winter"), 0.6))
    if nm == "winter": label(c, "EACH FAMILY'S SHARE", VW / 2, 900, 54, col=OUT, bg=GOLD, pop=prog(lt, wat(i, "share"), 0.3))
    if nm == "safe":
        for j, (s_, key) in enumerate((("NO RATS", "rats"), ("NO ROT", "rot"))):
            b = prog(lt, wat(i, key), 0.3); x = 700 + j * 520; label(c, s_, x, 200, 56, col=WHITE, bg=GREEN, pop=b); check_x(c, x + 200, 200, True, b)
        label(c, "0 SACKS LOST", VW / 2, 900, 60, col=OUT, bg=GOLD, pop=prog(lt, wat(i, "single"), 0.3))
    if nm == "end2": congrats(c, lt, "A GRANARY")
    if nm == "recap":
        b = prog(lt, wat(i, "food"), 0.3); label(c, "FOOD FOR THE WINTER", VW / 2 - 60, 300, 54, col=OUT, bg=GOLD, pop=b); check_x(c, VW / 2 + 330, 300, True, b)
    if nm == "grow":
        term(c, "POPULATION: 290", lt, F_(i, 0.7))
        pts = []
        for j in range(30):
            o, z = newcomer(j, st["comers"]); p = cam.proj(on_bridge(o, z, 2.4))
            if p and 500 < p[0] < VW - 150 and 260 < p[1] < VH - 160: pts.append(p)
        pts.sort(key=lambda p: p[0]); ch = []
        for p in pts:
            if all(math.hypot(p[0] - q[0], p[1] - q[1]) > 280 for q in ch): ch.append(p)
        for k_, p in enumerate(ch[:4]): name_tag(c, p[0], p[1], ("YOUR NAME?", "YOU?")[k_ % 2], prog(lt, F_(i, 0.45) + k_ * 0.25, 0.4), bob=T + k_)
    if nm == "plows":
        term(c, "WOODEN PLOWS BREAK", lt, wat(i, "plows"), bg=RED, col=WHITE)
        label(c, "DIGGING IS SLOW", VW / 2, 900, 54, col=WHITE, bg=hx("#2b2d42"), pop=prog(lt, wat(i, "slow"), 0.3))
    if nm == "cta":
        cta_overlay(c, T, lt, Wd, "BLACKSMITH", "HEALER", wat_k(Wd, "a,", 0), wat_k(Wd, "b,", 0), wat_k(Wd, "or", 0), wat_k(Wd, "tell", 0), subA="iron tools", subB="care for the sick")
    if nm == "sub":
        pts = []
        for (x, z, yaw, j) in crowd_pts():
            p = cam.proj(at(x, z, 2.0))
            if p and 700 < p[0] < VW - 150 and 300 < p[1] < VH - 160: pts.append(p)
        ch = []
        for p in sorted(pts, key=lambda p: p[0]):
            if all(math.hypot(p[0] - q[0], p[1] - q[1]) > 260 for q in ch): ch.append(p)
        for k_, p in enumerate(ch[:4]): name_tag(c, p[0], p[1], ("YOUR NAME?", "YOU?")[k_ % 2], prog(lt, wat(i, "next") + k_ * 0.25, 0.4), bob=T + k_)
        like_sub(c, 330, 560, prog(lt, wat(i, "like"), 0.3), prog(lt, wat(i, "subscribe"), 0.3), T)
        a = prog(lt, wat(i, "write"), 0.4)
        rrect(c, VW / 2 - 470, 80, 940, 120, 36, fill=hx("#0b0f1a"), lw=5, a=0.85 * a)
        text(c, "WRITE YOUR NAME IN THE COMMENTS", VW / 2, 140, 50, GOLD, font=FONT_T, a=a, bold=False)
        label(c, "NEXT: DAY 9", VW - 230, 260, 50, col=WHITE, bg=RED, pop=prog(lt, F_(i, 0.85), 0.4))
    hud(c, i, lt, nm)
    subtitles(c, T, i, lt)

# ------------------------------------------------------------------ frame
QUICK = ("sad", "cat", "caps", "door", "steps", "vents", "carve")
INSIDE = ("bins", "full")
def frame(c, f):
    T = f / FPS; i = line_at(T); nm = ORDER[i]; lt = T - TL[i][0]; Wd = META[i]["words"]
    st = state(i, lt); cur = cams(nm, st, lt, i); prev = None
    if i > 0:
        pi_ = i - 1; plt = TL[pi_][1] - TL[pi_][0]; prev = cams(ORDER[pi_], state(pi_, plt), plt, pi_)
        if ORDER[pi_] in QUICK or nm in QUICK or (ORDER[pi_] in INSIDE) != (nm in INSIDE): prev = None if length(V(*prev[0]) - V(*cur[0])) > 8 or (ORDER[pi_] in INSIDE) != (nm in INSIDE) else prev
    t, yaw, pitch, dist = ease_cam(i, lt, cur, prev, dur=0.45 if nm in QUICK else 1.6)
    if G.get("cover"): dist /= G.get("camscale", 1.0)
    cam.orbit(t, yaw, pitch, dist)
    env = env_at(i, lt)
    sc, sun, env = world_scene(c, cam, T, env, extra_cut=lambda x, z: math.hypot(x - WX, z - WZ) < 16 or math.hypot(x - SX, z - SZ) < 24 or math.hypot(x - cam.p[0], z - cam.p[2]) < 16
                               or math.hypot(x - PEN[0], z - PEN[1]) < 16 or math.hypot(x - GX - 5, z - GZ) < 22, market_crowd=12 if not st["hall"] else 4)
    school_path(sc); school(sc, school_done(), T, night=env[0])
    ribbon(sc, [(44, 44), (WX - 2, WZ - 1)], 2.2, DIRT)
    well_top(sc, WELL_DONE, T); carve_stones(sc, st["carve"])
    pen_and_outhouse(sc, T)
    if after(i, "spot"): ribbon(sc, [(STEPS_X0 + 2.6, GZ), (GX + 12, GZ + 4), (16, -15)], 2.0, DIRT)
    fields_gold(sc, st["gold_fields"]); drying(sc, st["dry"])
    granary(sc, st["g"], T, night=env[0])
    if st["hall"]: hall_sacks(sc, T, st["rats_on"], st["rot"])
    people(sc, st, T, nm, i, lt)
    sc.render(c)
    sun_rays(c, cam, sun, (1 - env[0]) * (1 - env[1]) * (0.3 + 0.7 * max(env[2], env[3])), T)
    vignette(c, 0.5)
    overlays(c, T, i, lt, st, nm, Wd)

if __name__ == "__main__":
    main(frame)
