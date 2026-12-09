"""Build a City From Scratch - Day 7: the well.   python3 day7.py stills all 0.6 | render"""
import os, sys, re
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE)); sys.path.insert(0, HERE)
from world import *
from school import *
from cta import *
from script import LINES
AUDIO = os.environ.get("AUDIO", "/tmp/claude-0/s/512809031977/scratchpad/d7/voice")

LONG = ("join0", "join1", "share", "title", "prev3", "tummy", "idea", "seep", "clear", "drink", "later", "end2", "rats")
PAD = {i: (0.9 if nm.startswith("ch") or nm in LONG else 0.45) for i, (_, _, nm) in enumerate(LINES)}
PAD[len(LINES) - 1] = 2.5
META, TL, TOTAL, ORDER = setup(LINES, os.path.join(AUDIO, "lines.json"), PAD, start=0.6)
IDX = {n: k for k, n in enumerate(ORDER)}
cam = Cam(fov=42)
def after(i, nm): return i >= IDX[nm]
def ramp(lt, i, a, b): return clamp((lt - F_(i, a)) / max(0.01, F_(i, b) - F_(i, a)))
def _n(w): return re.sub(r"[^a-z0-9']", "", w.lower())
def wat(i, key, nth=0, fb=0.5):
    """time (line-local) of the nth word starting with `key`"""
    k = 0
    for w, s, e in META[i]["words"]:
        if _n(w).startswith(key):
            if k == nth: return s
            k += 1
    return F_(i, fb)

# ------------------------------------------------------------------ the well
WX, WZ = 50.0, 54.0
GY = hfn(WX, WZ)
RI, RO = 0.8, 1.15                     # shaft inner radius / stone lining outer radius
DMAX = 12.0                            # final depth below ground
WTAB = 10.0                            # water table depth
LAYERS = [(0.0, 0.6, (0.36, 0.25, 0.16), "TOPSOIL"), (0.6, 4.0, (0.62, 0.42, 0.28), "CLAY"), (4.0, 7.5, (0.82, 0.7, 0.48), "SAND"),
          (7.5, 9.6, (0.56, 0.53, 0.49), "GRAVEL"), (9.6, 13.0, (0.42, 0.56, 0.7), "WET SAND"), (13.0, 30.0, (0.38, 0.38, 0.41), "ROCK")]
BX0, BX1, BZ0 = WX - 46.0, WX + 46.0, WZ - 6.0
RX0, RX1 = WX - 4.0, WX + 4.0                # ruler / labels sit beside the shaft
STONEW = (0.68, 0.65, 0.6)
PEN = (114.0, -22.0); OUTHOUSE = (100.0, -36.0)
FAM_AT = (WX + 4.5, WZ + 5.0)
WATER_POINT = (xr(8) + RW + 1.2, 8.0)          # where the kids fill buckets at the river
COWS = [(xr(40) + 4, 40.0, 2.0), (xr(46) + 2, 46.0, 2.6), (xr(43) + RW + 2.5, 43.0, -1.2)]
WASHERS = [(xr(28) + RW - 0.2, 28.0), (xr(30.5) + RW - 0.1, 30.5)]
GIRL_SHIRT = (0.85, 0.25, 0.25)

def lay_col(d):
    for a, b, col, _ in LAYERS:
        if a <= d < b: return col
    return LAYERS[-1][2]

def cutaway(sc, st, T):
    """section through the ground at z = WZ (looking from +z): soil layers, the shaft, the stone lining, water and gravel"""
    d = st["depth"]; lin = st["lining"]; F = []
    xs_l = [BX0, WX - RO]; xs_r = [WX + RO, BX1]
    def gyx(x): return hfn(x, WZ) + 0.02
    for a, b, col, _ in LAYERS:
        for (xa, xb) in (xs_l, xs_r):
            n = 14
            for k in range(n):
                x0, x1 = lerp(xa, xb, k / n), lerp(xa, xb, (k + 1) / n)
                g0, g1 = gyx(x0), gyx(x1)
                F.append(Face([V(x0, g0 - b, WZ), V(x1, g1 - b, WZ), V(x1, g1 - a, WZ), V(x0, g0 - a, WZ)], jitter(col, k + int(a * 3), 0.03), outline=False, emis=0.45))
        # under the hole floor the soil continues across the shaft
        top = max(a, d)
        if b > top:
            F.append(Face([V(WX - RO, GY - b, WZ), V(WX + RO, GY - b, WZ), V(WX + RO, GY - top, WZ), V(WX - RO, GY - top, WZ)], jitter(col, 9, 0.03), outline=False, emis=0.45))
    # lining cut faces + shaft interior (back half)
    if d > 0:
        for xa, xb in ((WX - RO, WX - RI), (WX + RI, WX + RO)):
            if lin > 0: F.append(Face([V(xa, GY - lin, WZ + 0.01), V(xb, GY - lin, WZ + 0.01), V(xb, GY + 0.05, WZ + 0.01), V(xa, GY + 0.05, WZ + 0.01)], (0.6, 0.58, 0.55), tex=stone_tex, outline=False))
            if d > lin:   # unlined soil between lining and hole wall
                for a, b, col, _ in LAYERS:
                    ya, yb = max(a, lin), min(b, d)
                    if yb > ya: F.append(Face([V(xa, GY - yb, WZ + 0.01), V(xb, GY - yb, WZ + 0.01), V(xb, GY - ya, WZ + 0.01), V(xa, GY - ya, WZ + 0.01)], col, outline=False))
        n = 12
        for k in range(n):
            a0, a1 = math.pi + math.pi * k / n, math.pi + math.pi * (k + 1) / n
            p0 = (WX + RI * math.cos(a0), WZ + RI * math.sin(a0)); p1 = (WX + RI * math.cos(a1), WZ + RI * math.sin(a1))
            shade_k = 0.55 + 0.45 * abs(math.cos((a0 + a1) / 2))
            if lin > 0:
                F.append(Face([V(p0[0], GY - lin, p0[1]), V(p1[0], GY - lin, p1[1]), V(p1[0], GY, p1[1]), V(p0[0], GY, p0[1])], lc((0.5, 0.48, 0.45), BLACK, 1 - shade_k), double=True, tex=stone_tex, outline=False))
            for a, b, col, _ in LAYERS:
                ya, yb = max(a, lin), min(b, d)
                if yb > ya: F.append(Face([V(p0[0], GY - yb, p0[1]), V(p1[0], GY - yb, p1[1]), V(p1[0], GY - ya, p1[1]), V(p0[0], GY - ya, p0[1])], lc(col, BLACK, (1 - shade_k) * 0.8 + 0.15), double=True, outline=False))
        bot = [V(WX + RI * math.cos(math.pi + math.pi * k / 12), GY - d, WZ + RI * math.sin(math.pi + math.pi * k / 12)) for k in range(13)]
        F.append(Face(bot, lc(lay_col(d - 0.01), BLACK, 0.3), double=True, outline=False))
        if st["gravel"] > 0:
            r = random.Random(3)
            for k in range(int(26 * st["gravel"])):
                ang = math.pi + r.uniform(0.1, math.pi - 0.1); rr = r.uniform(0, RI - 0.12)
                F += sphere(WX + rr * math.cos(ang), GY - d + 0.08, WZ + rr * math.sin(ang), 0.1, jitter((0.75, 0.73, 0.7), k, 0.06), nu=5, nv=3)
        wl = st["water"]
        if wl > 0:
            wy = GY - d + wl
            F.append(Face([V(WX + RI * math.cos(math.pi + math.pi * k / 12), wy, WZ + RI * math.sin(math.pi + math.pi * k / 12)) for k in range(13)], (0.3, 0.6, 0.85), alpha=0.85, spec=1.5, double=True, outline=False, bias=0.2))
            F.append(Face([V(WX - RI, GY - d, WZ + 0.02), V(WX + RI, GY - d, WZ + 0.02), V(WX + RI, wy, WZ + 0.02), V(WX - RI, wy, WZ + 0.02)], (0.3, 0.58, 0.85), alpha=0.55, outline=False, bias=0.2))
    sc.faces(F)
    # outline of the section
    sc.line3([V(x, hfn(x, WZ) + 0.03, WZ + 0.02) for x in [BX0 + k * 2.0 for k in range(int((BX1 - BX0) / 2) + 1)]], (0.18, 0.12, 0.07), 0.06)
    # trickles from the water table into the shaft
    if st["seep"] > 0 and d >= WTAB:
        for j in range(10):
            u = (T * 1.3 + j * 0.37) % 1; sg = -1 if j % 2 else 1
            x = WX + sg * (RI - 0.05 - 0.4 * u); y = GY - WTAB - 0.3 * (j % 3) - u * 1.2
            sc.sprite(V(x, y, WZ - 0.1), lambda c_, sx, sy, s, u=u: ell(c_, sx, sy, max(2, 0.06 * s), max(3, 0.1 * s), fill=(0.55, 0.8, 1.0), line=None, a=0.9 * st["seep"] * (1 - u * 0.5)), bias=1)
    if st["rain"] > 0:            # rain soaking down through the layers (idea)
        for j in range(26):
            u = (T * 0.35 + j * 0.173) % 1; x = WX - 9 + (j * 0.457 % 1) * 18
            y = GY - u * (WTAB - 0.2)
            sc.sprite(V(x, y, WZ + 0.05), lambda c_, sx, sy, s, u=u: ell(c_, sx, sy, max(2, 0.09 * s), max(3, 0.15 * s), fill=lc((0.55, 0.45, 0.35), (0.45, 0.8, 1.0), u), line=None, a=0.9 * st["rain"]), bias=1)

def tripod(sc, a=1.0):
    if a <= 0: return
    top = V(WX, GY + 3.4, WZ - 0.2); F = []
    for k in range(3):
        ang = k * TAU / 3 + 0.5; b = V(WX + 2.0 * math.cos(ang), GY, WZ - 0.2 + 2.0 * math.sin(ang))
        F += hexa([b + V(-0.08, 0, -0.08), b + V(0.08, 0, -0.08), b + V(0.08, 0, 0.08), b + V(-0.08, 0, 0.08)],
                  [top + V(-0.06, 0, -0.06), top + V(0.06, 0, -0.06), top + V(0.06, 0, 0.06), top + V(-0.06, 0, 0.06)], WOOD_D)
    F += cyl(WX - 0.15, GY + 3.3, WZ - 0.2, 0.18, 0.3, (0.4, 0.3, 0.2), n=8, axis="x")
    sc.faces(F)

def bucket(sc, P, full=False):
    F = cyl(P[0], P[1], P[2], 0.26, 0.38, (0.5, 0.36, 0.22), n=10, r2=0.3, caps=False) + cyl(P[0], P[1] + 0.12, P[2], 0.275, 0.05, (0.3, 0.3, 0.32), n=10, caps=False)
    F.append(Face([V(P[0] + 0.24 * math.cos(TAU * k / 10), P[1] + 0.01, P[2] + 0.24 * math.sin(TAU * k / 10)) for k in range(10)], (0.35, 0.25, 0.15), double=True))
    if full: F.append(Face([V(P[0] + 0.27 * math.cos(TAU * k / 10), P[1] + 0.33, P[2] + 0.27 * math.sin(TAU * k / 10)) for k in range(10)][::-1], (0.35, 0.65, 0.9), spec=1.6, bias=0.1, double=True))
    sc.faces(F)

def well_top(sc, st, T):
    """everything above ground: lining collar, wall, apron + drain, roof, crank, rope and bucket"""
    if st["depth"] <= 0 and st["wall"] <= 0: return
    F = []; n = 16
    if st["depth"] > 0:   # dark hole + stone collar at ground level
        F.append(Face([V(WX + RI * math.cos(TAU * k / n), GY + 0.06, WZ + RI * math.sin(TAU * k / n)) for k in range(n)][::-1], (0.08, 0.07, 0.07), bias=2, outline=False))
        if st["lining"] > 0:
            for k in range(n):
                a0, a1 = TAU * k / n, TAU * (k + 1) / n
                F.append(Face([V(WX + RI * math.cos(a0), GY + 0.08, WZ + RI * math.sin(a0)), V(WX + RI * math.cos(a1), GY + 0.08, WZ + RI * math.sin(a1)),
                               V(WX + RO * math.cos(a1), GY + 0.08, WZ + RO * math.sin(a1)), V(WX + RO * math.cos(a0), GY + 0.08, WZ + RO * math.sin(a0))][::-1], STONEW, bias=2.5, outline=False, tex=stone_tex))
    sc.ground(F); F = []
    ap = st["apron"]
    if ap > 0:
        R0, R1 = 1.65, 1.65 + 1.9 * ap
        for k in range(n):
            a0, a1 = TAU * k / n, TAU * (k + 1) / n
            F.append(Face([V(WX + R0 * math.cos(a0), GY + 0.18, WZ + R0 * math.sin(a0)), V(WX + R1 * math.cos(a0), GY + 0.05, WZ + R1 * math.sin(a0)),
                           V(WX + R1 * math.cos(a1), GY + 0.05, WZ + R1 * math.sin(a1)), V(WX + R0 * math.cos(a1), GY + 0.18, WZ + R0 * math.sin(a1))], jitter(PAVE, k, 0.04), tex=pave_tex, bias=3, outline=False))
        if ap >= 1: ribbon(sc, [(WX + 3.4, WZ + 1.2), (WX + 7, WZ + 4), (WX + 10, WZ + 9)], 0.6, (0.5, 0.5, 0.52), bias=9)
        sc.ground(F); F = []
    w = st["wall"]
    if w > 0:
        h = 0.85 * w; R2 = 1.6
        for k in range(n):
            a0, a1 = TAU * k / n, TAU * (k + 1) / n
            c0, s0, c1, s1 = math.cos(a0), math.sin(a0), math.cos(a1), math.sin(a1)
            F.append(Face([V(WX + R2 * c0, GY, WZ + R2 * s0), V(WX + R2 * c0, GY + h, WZ + R2 * s0), V(WX + R2 * c1, GY + h, WZ + R2 * s1), V(WX + R2 * c1, GY, WZ + R2 * s1)], jitter(STONEW, k, 0.04), tex=stone_tex))
            F.append(Face([V(WX + RI * c1, GY - 0.6, WZ + RI * s1), V(WX + RI * c1, GY + h, WZ + RI * s1), V(WX + RI * c0, GY + h, WZ + RI * s0), V(WX + RI * c0, GY - 0.6, WZ + RI * s0)], lc(STONEW, BLACK, 0.35), tex=stone_tex))
            F.append(Face([V(WX + RI * c0, GY + h, WZ + RI * s0), V(WX + RI * c1, GY + h, WZ + RI * s1), V(WX + R2 * c1, GY + h, WZ + R2 * s1), V(WX + R2 * c0, GY + h, WZ + R2 * s0)], lc(STONEW, WHITE, 0.12)))
        if w >= 1:   # dark water deep inside
            F.append(Face([V(WX + RI * math.cos(TAU * k / n), GY + 0.1, WZ + RI * math.sin(TAU * k / n)) for k in range(n)][::-1], (0.05, 0.06, 0.08), bias=-0.5, outline=False))
    r = st["roof"]
    if r > 0:
        for sx in (-1.75, 1.75): F += box(WX + sx - 0.14, GY + 0.8, WZ - 0.14, WX + sx + 0.14, GY + 0.8 + 2.4 * r, WZ + 0.14, WOOD)
        if r >= 1:
            F += gable(WX - 2.3, WX + 2.3, WZ - 1.75, WZ + 1.75, GY + 3.2, GY + 4.4, TILE, tex=tile_tex, over=0.25, axis="x")
            F += box(WX - 1.9, GY + 3.05, WZ - 0.12, WX + 1.9, GY + 3.25, WZ + 0.12, WOOD_D)
    sc.faces(F); sc.cast(F[::3], GY)
    cr = st["crank"]
    if cr > 0:
        ya = GY + 2.0; sp = st["spin"]; F = []
        F += cyl(WX - 1.75, ya, WZ, 0.1, 3.5, WOOD_D, n=8, axis="x") + cyl(WX - 0.6, ya, WZ, 0.22, 1.2, (0.55, 0.4, 0.25), n=10, axis="x")
        hx_ = WX + 1.95; arm = V(hx_, ya + 0.55 * math.sin(sp), WZ + 0.55 * math.cos(sp))
        F += hexa([V(hx_ - 0.05, ya - 0.05, WZ - 0.05), V(hx_ + 0.05, ya - 0.05, WZ - 0.05), V(hx_ + 0.05, ya + 0.05, WZ + 0.05), V(hx_ - 0.05, ya + 0.05, WZ + 0.05)],
                  [arm + V(-0.05, -0.05, -0.05), arm + V(0.05, -0.05, -0.05), arm + V(0.05, 0.05, 0.05), arm + V(-0.05, 0.05, 0.05)], WOOD_D)
        F += cyl(arm[0], arm[1], arm[2], 0.06, 0.45, WOOD, n=6, axis="x")
        sc.faces(F)
        by = lerp(GY - 0.6, GY + 1.0, st["bucket"])
        if st["bucket"] > 0.02 or st["lowered"]:
            sc.line3([V(WX, ya - 0.2, WZ), V(WX, by + 0.42, WZ)], (0.75, 0.65, 0.45), 0.03)
            bucket(sc, V(WX, by, WZ), full=st["full"])
        if st["onwall"]: bucket(sc, V(WX + 1.35, GY + 0.86, WZ + 0.3), full=True)

def cow(sc, P, yaw, T, k=0, drink=False):
    x, y, z = P; col = (0.95, 0.94, 0.9) if k % 2 == 0 else (0.55, 0.36, 0.22); F = []
    F += box(x - 0.45, y + 0.75, z - 0.95, x + 0.45, y + 1.55, z + 0.95, col)
    if k % 2 == 0: F += box(x - 0.46, y + 0.95, z - 0.3, x + 0.46, y + 1.4, z + 0.35, (0.2, 0.18, 0.16))
    for dx in (-0.3, 0.3):
        for dz in (-0.7, 0.7): F += box(x + dx - 0.1, y, z + dz - 0.1, x + dx + 0.1, y + 0.78, z + dz + 0.1, lc(col, BLACK, 0.2))
    hy = y + (0.7 if drink else 1.25) + 0.08 * math.sin(T * 2 + k)
    F += box(x - 0.25, hy, z + 0.95, x + 0.25, hy + 0.5, z + 1.55, col) + box(x - 0.2, hy - 0.05, z + 1.5, x + 0.2, hy + 0.2, z + 1.65, (0.9, 0.7, 0.65))
    F += box(x - 0.38, hy + 0.45, z + 1.05, x - 0.25, hy + 0.6, z + 1.15, (0.9, 0.88, 0.8)) + box(x + 0.25, hy + 0.45, z + 1.05, x + 0.38, hy + 0.6, z + 1.15, (0.9, 0.88, 0.8))
    F = rot_faces(F, P, yaw); sc.faces(F); sc.cast(F[:6], y)

def pen_and_outhouse(sc, T):
    x, z = PEN; F = []
    for i in range(9):
        for (ax, az, bx, bz) in ((x - 9, z - 7, x + 9, z - 7), (x + 9, z - 7, x + 9, z + 7), (x + 9, z + 7, x - 9, z + 7), (x - 9, z + 7, x - 9, z - 7)):
            px, pz = lerp(ax, bx, i / 8), lerp(az, bz, i / 8); F += box(px - 0.1, hfn(px, pz), pz - 0.1, px + 0.1, hfn(px, pz) + 1.3, pz + 0.1, WOOD_D)
    for (ax, az, bx, bz) in ((x - 9, z - 7, x + 9, z - 7), (x + 9, z - 7, x + 9, z + 7), (x + 9, z + 7, x - 9, z + 7), (x - 9, z + 7, x - 9, z - 7)):
        for hh in (0.6, 1.1): sc.line3([at(ax, az, hh), at(bx, bz, hh)], WOOD, 0.07)
    sc.faces(F)
    ribbon(sc, [(x - 8, z), (x + 8, z)], 13, (0.55, 0.45, 0.3), bias=8)
    for j in range(5):
        rr = random.Random(j + 40); cow(sc, at(x - 6 + j * 3, z + rr.uniform(-4, 4)), rr.uniform(0, TAU), T, k=j)
    ox, oz = OUTHOUSE; y = hfn(ox, oz)
    F = box(ox - 0.8, y, oz - 0.8, ox + 0.8, y + 2.3, oz + 0.8, WOOD, sides="fklr", tex={s_: plank_tex for s_ in "fklr"}) + gable(ox - 1.0, ox + 1.0, oz - 1.0, oz + 1.0, y + 2.3, y + 2.9, WOOD_D, axis="z")
    F.append(Face([V(ox - 0.35, y, oz + 0.81), V(ox + 0.35, y, oz + 0.81), V(ox + 0.35, y + 1.9, oz + 0.81), V(ox - 0.35, y + 1.9, oz + 0.81)], WOOD_D, bias=0.05))
    sc.faces(F); sc.cast(F[:4], y)

def river_life(sc, T, nm):
    for k, (x, z, yaw) in enumerate(COWS): cow(sc, V(x, max(WATER_Y - 0.4, hfn(x, z)), z), yaw, T, k=k, drink=True)
    for k, (x, z) in enumerate(WASHERS):
        human(sc, at(x, z), -math.pi / 2, T, k=70 + k, pose="carry", dress=True)
        sc.sprite(V(x - 1.0, WATER_Y + 0.05, z), lambda c_, sx, sy, s, k=k: ell(c_, sx, sy, max(3, 0.5 * s), max(2, 0.15 * s), fill=((0.9, 0.85, 0.7), (0.6, 0.75, 0.9))[k], line=None), bias=0.5)

def sacks_and_rats(sc, T):
    x0, z0 = HALL[0] + 1.0, HALL[2] + 2.0; y = mk_y(x0, z0); F = []
    for i in range(4):
        for j in range(2):
            F += cyl(x0 + i * 0.75, y, z0 + j * 0.8, 0.34, 0.7, (0.83, 0.68, 0.47), n=8, r2=0.24)
    F += cyl(x0 + 1.1, y + 0.7, z0 + 0.4, 0.34, 0.7, (0.83, 0.68, 0.47), n=8, r2=0.24)
    sc.faces(F)
    for k in range(4):           # grain spilled out of a chewed sack
        sc.sprite(V(x0 + 2.8 + 0.2 * k, y + 0.03, z0 + 1.3 + 0.1 * k), lambda c_, sx, sy, s: ell(c_, sx, sy, max(2, 0.12 * s), max(1, 0.05 * s), fill=(0.95, 0.82, 0.45), line=None))
    for k in range(5):
        a = T * (1.4 + 0.3 * k) + k * 1.3; R = 1.6 + 0.3 * k
        px, pz = x0 + 1.1 + R * math.cos(a), z0 + 0.4 + R * math.sin(a) * 0.8
        yaw = a + math.pi / 2; F = box(px - 0.08, y, pz - 0.2, px + 0.08, y + 0.14, pz + 0.18, (0.42, 0.4, 0.4)) + box(px - 0.06, y + 0.02, pz + 0.18, px + 0.06, y + 0.12, pz + 0.3, (0.5, 0.47, 0.47))
        F = rot_faces(F, V(px, y, pz), yaw); sc.faces(F)
        tail = rotY(V(px, y + 0.05, pz - 0.5), V(px, y, pz), yaw); sc.line3([rotY(V(px, y + 0.07, pz - 0.2), V(px, y, pz), yaw), tail], (0.75, 0.55, 0.55), 0.02)

# ------------------------------------------------------------------ people
def girl(sc, P, yaw, T, pose="stand", walk=0.0, hold=None):
    human(sc, P, yaw, T, k=2, s=0.62, dress=True, shirt=GIRL_SHIRT, pose=pose, walk=walk, cast=True, hold=hold)
def kid(sc, P, yaw, T, j, pose="stand", walk=0.0, carry=False):
    rr = random.Random(j * 31 + 5)
    human(sc, P, yaw, T, k=300 + j, s=rr.uniform(0.58, 0.7), dress=rr.random() < 0.45, pose=pose, walk=walk, carry=carry)
FAMILY = [(0, 0.0, 0.0, 1.05, False, (0.25, 0.42, 0.72)), (1, 1.1, 0.4, 0.98, True, (0.32, 0.6, 0.38)), (2, 0.6, -0.9, 0.62, True, GIRL_SHIRT)]
def crowd_pts(n=22):
    out = []
    for j in range(n):
        rr = random.Random(j + 600); ang = j / n * TAU + rr.uniform(-0.1, 0.1); R = rr.uniform(4.6, 7.5)
        if abs(((ang - 0.9 + math.pi) % TAU) - math.pi) < 0.45: R += 3.0          # keep the camera side open
        out.append((WX + R * math.cos(ang), WZ + R * math.sin(ang), math.atan2(-math.cos(ang), -math.sin(ang)), j))
    return out
def newcomer(j, u):
    rr = random.Random(j + 500); o = -RAMP - 6 - j * 2.3 + u * 70; z = ((j % 3) - 1) * 1.15 + rr.uniform(-0.2, 0.2); return o, z
KID_PATH = [gate_pt(GATES[1]), (6, -18), (-14, -8), (WATER_POINT[0] + 2.5, WATER_POINT[1])]
def along(pts, u):
    L = [math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:])]; tot = sum(L); d = clamp(u) * tot
    for (a, b), l in zip(zip(pts, pts[1:]), L):
        if d <= l: t = d / l; return (lerp(a[0], b[0], t), lerp(a[1], b[1], t)), math.atan2(b[0] - a[0], b[1] - a[1])
        d -= l
    a, b = pts[-2], pts[-1]; return b, math.atan2(b[0] - a[0], b[1] - a[1])

def people(sc, st, T, nm, i, lt):
    if nm == "join0":
        for kk, ox, oz, s, dress, shirt in FAMILY: human(sc, at(FAM_AT[0] + ox, FAM_AT[1] + oz), -2.4, T, k=kk, s=s, dress=dress, shirt=shirt, cast=True)
    if nm in ("need", "sick"):
        for j in range(4):
            u = (T * 0.05 + j * 0.23) % 1
            (x, z), yaw = along(KID_PATH, 0.75 + 0.25 * u) if j < 2 else ((WATER_POINT[0] + 0.3 + j * 0.6, WATER_POINT[1] + j * 0.9), -math.pi / 2)
            kid(sc, at(x, z), yaw, T, j, walk=1.0 if j < 2 else 0.0, pose="carry", carry=True)
        girl(sc, at(WATER_POINT[0] + 0.6, WATER_POINT[1] - 1.2), -math.pi / 2, T, pose="carry")
        bucket(sc, at(WATER_POINT[0] - 0.2, WATER_POINT[1] - 1.2, 0.0), full=True)
    if nm == "tummy":
        girl(sc, at(WATER_POINT[0] + 0.6, WATER_POINT[1] - 1.2), -math.pi / 2 + 0.9, T, pose="belly")
        human(sc, at(WATER_POINT[0] - 0.6, WATER_POINT[1] + 0.5), -math.pi / 2 + 0.6, T, k=1, dress=True, shirt=(0.32, 0.6, 0.38), cast=True)
    if st["diggers"]:
        d = st["depth"]
        if d > 0.3: human(sc, V(WX - 0.1, GY - d, WZ - 0.35), 0.0, T, k=61, pose="chop", s=0.95)
        else: human(sc, at(WX + 0.4, WZ - 0.4), 0.0, T, k=61, pose="chop")
        human(sc, at(WX + 1.5, WZ - 1.3), -0.9, T, k=62, pose="pull", cast=True)
        u = abs(math.sin(T * 0.6)); by = lerp(GY - max(0.4, d - 0.2), GY + 0.6, u)
        top = V(WX, GY + 3.3, WZ - 0.2)
        sc.line3([top, V(WX + 0.0, by + 0.42, WZ - 0.2)], (0.75, 0.65, 0.45), 0.03); sc.line3([top, V(WX + 1.3, GY + 1.2, WZ - 1.1)], (0.75, 0.65, 0.45), 0.03)
        bucket(sc, V(WX, by, WZ - 0.2))
        pr = st["pile"]
        if pr > 0: sc.faces(cone(WX + 4.0, GY - 0.2, WZ - 3.4, 0.6 + 1.6 * pr, 0.4 + 1.3 * pr, (0.62, 0.45, 0.3), n=10))
    if st["cavein"] > 0 and st["cavein"] < 1:
        u = st["cavein"]; r = random.Random(4)
        for k in range(9):
            x = WX + r.uniform(-0.6, 0.6); y = GY - 0.4 - r.uniform(0, 1.0) - u * u * 2.0
            sc.faces(box(x - 0.13, y, WZ - 0.4 - 0.1 * k % 0.4, x + 0.13, y + 0.2, WZ - 0.2, (0.62, 0.45, 0.3)))
    if st["builders"]:
        for j in range(4):
            u = (T * 0.09 + j / 4) % 1; ang = 2.2 + j * 0.6; R = lerp(9, 2.4, abs(math.sin(u * math.pi)))
            human(sc, at(WX + R * math.cos(ang), WZ + R * math.sin(ang)), ang + (math.pi / 2 if u < 0.5 else -math.pi / 2), T, k=80 + j, walk=1.0, carry=True)
    if st["crowd"]:
        for (x, z, yaw, j) in crowd_pts():
            rr = random.Random(j); human(sc, at(x, z), yaw, T, k=120 + j, s=rr.uniform(0.6, 1.05) if j % 4 == 0 else rr.uniform(0.92, 1.05), dress=rr.random() < 0.45,
                                         pose="cheer" if st["cheer"] and j % 3 == 0 else "stand")
        human(sc, at(WX + 2.4, WZ + 0.2), -math.pi / 2, T, k=150, pose="carry", cast=True)
    if nm in ("clear", "drink"):
        girl(sc, at(WX + 2.2, WZ + 1.5), -2.2, T, pose="cheer" if nm == "drink" else "stand")
    if st["yard"]:
        for j in range(14):
            ang = j * 0.9 + T * 0.15 * (1 if j % 2 else -1); R_ = 4 + (j % 4) * 1.6
            kid(sc, at(WX + 9 + R_ * math.cos(ang), WZ + 4 + R_ * math.sin(ang)), -ang, T, j, walk=1.2)
    if st["comers"] is not None:
        u = st["comers"]
        for j in range(30):
            o, z = newcomer(j, u); rr = random.Random(j)
            human(sc, on_bridge(o, z), math.pi / 2, T, k=40 + j, s=rr.uniform(0.6, 1.05) if j % 4 == 0 else rr.uniform(0.9, 1.05), walk=1.0 if u < 1 else 0.0, dress=rr.random() < 0.4, pack=True)

# ------------------------------------------------------------------ state per line
ENV = {nm: (0.0, 0.0, 0.0, 0.0, 0.0) for nm in ORDER}
ENV["prev1"] = (0, 0, 0.45, 0, 0)
for nm in ("need", "sick", "tummy"): ENV[nm] = (0, 0, 0, 0.4, 0)
for nm in ("ch4", "turn", "clear", "drink"): ENV[nm] = (0, 0, 0, 0.35, 0)
for nm in ("end2", "recap"): ENV[nm] = (0, 0, 0.35, 0, 0)
for nm in ("grow", "cta", "sub"): ENV[nm] = (0, 0, 0.5, 0, 0)
ENV["rats"] = (0, 0.6, 0, 0, 0)
def env_at(i, lt):
    cur = ENV[ORDER[i]]
    if i == 0 or lt > 1.6: return cur
    prv = ENV[ORDER[i - 1]]; u = ease(lt / 1.6); return tuple(lerp(a, b, u) for a, b in zip(prv, cur))

CUT = ("idea", "ch2", "dig", "cave", "lining", "deeper", "seep", "dry", "gravel")
def state(i, lt):
    nm = ORDER[i]; k = i
    st = dict(depth=0.0, lining=0.0, cavein=0.0, seep=0.0, water=0.0, gravel=0.0, pile=0.0, cut=nm in CUT, rain=0.0, diggers=False, wall=0.0, apron=0.0, roof=0.0,
              crank=0.0, spin=0.0, bucket=0.0, lowered=False, full=False, onwall=False, crowd=False, cheer=False, yard=False, comers=None, builders=False, clue=False, snow=0.0)
    def P(n, a=0.05, b=0.9):
        if k > IDX[n]: return 1.0
        if k < IDX[n]: return 0.0
        return ease(ramp(lt, i, a, b))
    if nm == "idea": st["rain"] = 1.0
    # digging timeline
    st["depth"] = 2.5 * P("dig", 0.1, 0.95) + 3.5 * P("lining", 0.05, 0.9) + 4.0 * P("deeper", 0.05, 0.85) + 2.0 * P("dry", 0.05, 0.85)
    st["lining"] = clamp(st["depth"] - 0.7, 0, DMAX) if k > IDX["cave"] else (2.5 * P("cave", 0.55, 0.95) if k == IDX["cave"] else 0.0)
    if k >= IDX["seep"] and k <= IDX["gravel"]: st["lining"] = min(st["lining"], WTAB - 0.4)
    if k > IDX["gravel"]: st["lining"] = DMAX - 0.6
    if nm == "cave": st["cavein"] = ramp(lt, i, 0.18, 0.45)
    st["seep"] = 1.0 if IDX["seep"] <= k <= IDX["gravel"] else 0.0
    st["water"] = 0.5 * P("seep", 0.3, 0.95) + 1.2 * P("dry", 0.3, 0.95)
    if k > IDX["dry"]: st["water"] = 1.7
    st["gravel"] = P("gravel", 0.3, 0.8)
    st["pile"] = clamp(st["depth"] / DMAX)
    st["diggers"] = nm in ("ch2", "dig", "cave", "lining", "deeper", "dry")
    st["tripod"] = IDX["ch2"] <= k <= IDX["ch3"]
    # top works
    st["wall"] = P("wall", 0.1, 0.8); st["apron"] = P("apron", 0.1, 0.75); st["roof"] = P("roof", 0.1, 0.7); st["crank"] = P("crank", 0.05, 0.3)
    st["builders"] = nm in ("wall", "apron", "roof")
    if nm == "crank":
        st["spin"] = -lt * 3.2 * ramp(lt, i, 0.55, 0.6); st["bucket"] = 0.55 * ramp(lt, i, 0.6, 1.0); st["lowered"] = True
    if k > IDX["crank"]: st["lowered"] = True
    if nm in ("join1", "rules", "ch4"): st["bucket"] = 0.0
    if nm == "turn": st["spin"] = -lt * 3.0; st["bucket"] = ramp(lt, i, 0.35, 1.0); st["full"] = True
    if nm in ("clear", "drink"): st["bucket"] = 1.0; st["full"] = True; st["spin"] = 0.0
    if k > IDX["drink"]: st["onwall"] = True
    st["crowd"] = nm in ("ch4", "turn", "clear", "sub")
    st["cheer"] = nm in ("clear", "sub")
    st["yard"] = nm in ("later", "end2")
    st["clue"] = nm == "clue"
    if nm == "grow": st["comers"] = ramp(lt, i, 0.0, 0.9)
    if nm == "rats": st["snow"] = ramp(lt, i, 0.5, 0.75)
    return st

# ------------------------------------------------------------------ cameras  (target, yaw, pitch, dist)
WC = V(WX, GY + 1.0, WZ)
CUTC = V(WX, GY - 5.5, WZ)
def cams(nm, st, lt, i):
    Vc = at(VX, VZ, 2); MC = at(MKX, MKZ, 1.0); SC_C = V(SX, YF + 2.0, SZ); WP = at(WATER_POINT[0] - 1, WATER_POINT[1], 1.0)
    dd = st["depth"]
    d = {
        "prev1": (Vc, 0.3 + 0.03 * lt, 0.45, 150), "prev2": (SC_C, 0.9 + 0.03 * lt, 0.3, 42), "prev3": (on_bridge(-12, 0, 0.5), 0.55 + 0.02 * lt, 0.2, 40),
        "title": (at(40, 50, 2), 0.7 + 0.03 * lt, 0.32, 110), "join0": (at(FAM_AT[0] + 0.5, FAM_AT[1], 1.2), 0.75 + 0.02 * lt, 0.16, 11),
        "need": (WP + V(0, 0, 12), 1.9 + 0.02 * lt, 0.22, 26), "sick": (WP, 1.6 + 0.02 * lt, 0.25, 8), "tummy": (at(WATER_POINT[0] + 0.6, WATER_POINT[1] - 1.2, 0.6), 1.5, 0.08, 3.2),
        "idea": (V(WX, GY - 5.0, WZ), 0.12 + 0.01 * lt, 0.12, 30),
        "ch1": (WC, 1.1, 0.5, 70), "spot": (at(55, 15, 2), 0.95 + 0.015 * lt, 0.72, 175), "clue": (WC, 0.5 + 0.03 * lt, 0.45, 26),
        "ch2": (CUTC, 0.1, 0.15, 28), "dig": (V(WX, GY - 1.2, WZ), 0.15 + 0.01 * lt, 0.18, 14), "cave": (V(WX, GY - 1.5, WZ), 0.05, 0.12, 11),
        "lining": (V(WX, GY - 3.0 - 0.15 * lt, WZ), 0.1, 0.12, 17), "deeper": (V(WX, GY - 6.0, WZ), 0.12, 0.08, 28), "seep": (V(WX, GY - 9.8, WZ), 0.05, 0.05, 8.5),
        "dry": (V(WX, GY - 9.5, WZ), 0.15, 0.08, 15), "gravel": (V(WX, GY - 11.4, WZ), 0.1, 0.1, 6),
        "share": (WC, 0.8 + 0.02 * lt, 0.4, 18), "ch3": (WC, 0.9, 0.35, 26), "wall": (WC, 0.7 + 0.03 * lt, 0.4, 13), "apron": (WC, 1.0 + 0.03 * lt, 0.55, 14),
        "roof": (V(WX, GY + 2.2, WZ), 0.6 + 0.03 * lt, 0.25, 14), "crank": (V(WX + 1.0, GY + 1.6, WZ), 1.1 + 0.02 * lt, 0.15, 7.5),
        "join1": (WC, -0.3 + 0.02 * lt, 0.3, 26), "rules": (WC, 0.9 + 0.02 * lt, 0.35, 22), "ch4": (WC, 0.9, 0.35, 30),
        "turn": (V(WX, GY + 1.4, WZ), 0.95 + 0.02 * lt, 0.25, 11), "clear": (V(WX + 0.2, GY + 1.2, WZ), 1.15, 0.5, 3.6),
        "drink": (at(WX + 2.2, WZ + 1.5, 0.75), 0.95, 0.1, 3.4), "later": (at(WX + 6, WZ + 3, 1.5), 1.0 + 0.02 * lt, 0.35, 28),
        "end2": (WC, 0.9 + 0.03 * lt, 0.4, 30), "recap": (at(40, 30, 2), 0.7 + 0.02 * lt, 0.55, 170), "grow": (on_bridge(-12, 0, 0.5), 0.55 + 0.02 * lt, 0.2, 40),
        "rats": (at(HALL[0] + 2.2, HALL[2] + 2.4, 0.4), 2.4 + 0.02 * lt, 0.35, 6.5), "cta": (WC, 0.6, 0.3, 60), "sub": (WC, 0.85 + 0.02 * lt, 0.3, 22)}
    return d.get(nm, (WC, 0.8, 0.3, 50))

# ------------------------------------------------------------------ overlays
def hud(c, i, lt, nm):
    if nm.startswith("ch") or nm in ("title", "end2", "cta", "sub", "prev1", "tummy", "drink"): return
    pop = 230
    if after(i, "grow"): pop = int(lerp(230, 260, clamp((lt - F_(i, 0.5)) / 2.0) if nm == "grow" else 1.0))
    cm = 84
    if after(i, "recap"): cm = int(lerp(84, 90, clamp((lt - F_(i, 0.7)) / 1.5) if nm == "recap" else 1.0))
    rrect(c, 34, 30, 380, 140, 26, fill=hx("#0b0f1a"), lw=4, a=0.72)
    text(c, "POPULATION", 60, 68, 30, (0.8, 0.85, 0.95), anchor="l"); text(c, f"{pop}", 390, 68, 40, GOLD, font=FONT_T, anchor="r", bold=False)
    text(c, "COMFORT", 60, 120, 30, (0.8, 0.85, 0.95), anchor="l")
    rrect(c, 210, 104, 150, 30, 12, fill=hx("#2b2d42"), line=None)
    rrect(c, 210, 104, 150 * cm / 100, 30, 12, fill=lc(RED, GREEN, clamp(cm / 60)), line=None)
    text(c, f"{cm}%", 390, 120, 30, WHITE, anchor="r")
    text(c, "DAY 7", 60, 200, 34, WHITE, font=FONT_T, anchor="l", bold=False)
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
def germ(c, x, y, r, a, T, j=0):
    ell(c, x, y, r, fill=hx("#80b918"), lw=3, a=a)
    for q in range(6): ell(c, x + r * 1.3 * math.cos(q + T + j), y + r * 1.3 * math.sin(q + T + j), r * 0.23, fill=hx("#80b918"), line=None, a=a)
    ell(c, x - r * 0.3, y - r * 0.2, r * 0.18, fill=OUT, line=None, a=a); ell(c, x + r * 0.3, y - r * 0.2, r * 0.18, fill=OUT, line=None, a=a)
def magnifier(c, x, y, R, a, T, clean=False):
    if a <= 0: return
    k = pop_k(a); c.save(); c.translate(x, y); c.scale(k, k)
    c.save(); c.arc(0, 0, R, 0, TAU); c.clip(); c.set_source_rgb(0.62, 0.8, 0.92); c.paint()
    r = random.Random(5)
    for j in range(0 if clean else 7):
        germ(c, r.uniform(-R * 0.6, R * 0.6) + 12 * math.sin(T * 2 + j), r.uniform(-R * 0.6, R * 0.6) + 12 * math.cos(T * 1.7 + j), 26, 1.0, T, j)
    for j in range(5 if clean else 0): ell(c, r.uniform(-R * 0.6, R * 0.6), r.uniform(-R * 0.6, R * 0.6) - (T * 40 + j * 30) % 120, 8, fill=WHITE, line=None, a=0.6)
    c.restore()
    c.set_source_rgb(*OUT); c.set_line_width(26); c.move_to(R * 0.72, R * 0.72); c.line_to(R * 1.45, R * 1.45); c.stroke()
    ell(c, 0, 0, R, fill=None, line=OUT, lw=14) if False else (c.arc(0, 0, R, 0, TAU), c.set_line_width(14), c.stroke())
    c.restore()
def depth_ruler(c, a, d):
    if a <= 0: return
    for m in range(0, 13):
        p = cam.proj(V(RX0 - 0.2, GY - m, WZ + 0.05)); q = cam.proj(V(RX0 - 0.9 if m % 5 == 0 else RX0 - 0.55, GY - m, WZ + 0.05))
        if not p or not q: continue
        c.set_source_rgba(1, 1, 1, a); c.set_line_width(4 if m % 5 == 0 else 2.5); c.move_to(p[0], p[1]); c.line_to(q[0], q[1]); c.stroke()
        if m in (5, 8, 10, 12): text(c, f"{m} m", q[0] - 14, q[1], 34, WHITE if m <= d + 0.05 else (0.7, 0.7, 0.7), font=FONT_T, anchor="r", stroke=OUT, sw=6, a=a, bold=False)
def layer_names(c, a):
    if a <= 0: return
    for (ya, yb, col, nm_) in LAYERS[:5]:
        p = cam.proj(V(RX1 + 2.5, GY - (ya + yb) / 2, WZ + 0.05))
        if p: text(c, nm_, p[0], p[1], 30, WHITE, font=FONT_T, anchor="r", stroke=OUT, sw=6, a=a, bold=False)
def rules_board(c, lt, t0, lines_):
    a = prog(lt, t0, 0.4)
    if a <= 0: return
    k = pop_k(a); c.save(); c.translate(1420, 470); c.scale(k, k); c.rotate(0.03)
    rrect(c, -330, -250, 660, 500, 26, fill=hx("#e9d8a6"), lw=6); rrect(c, -300, -220, 600, 440, 18, fill=None, line=hx("#9c6b3f"), lw=4)
    text(c, "WELL RULES", 0, -160, 58, hx("#5a3a1e"), font=FONT_T, bold=False)
    for j, (s, tt) in enumerate(lines_):
        b = prog(lt, tt, 0.3); text(c, f"{j + 1}. {s}", -260, -60 + j * 90, 40, hx("#3d2a16"), font=FONT_T, anchor="l", a=b, bold=False)
    c.restore()

DEMO = [("Y", "Your name", "carves: HOPE", (0.3, 0.55, 0.9)), ("F", "Your friend", "carves: FRIENDS", (0.9, 0.45, 0.3)), ("Y", "Your name", "carves: WATER", (0.35, 0.7, 0.4)), ("F", "Your friend", "carves: TOGETHER", (0.75, 0.4, 0.8))]
def overlays(c, T, i, lt, st, nm, Wd):
    if G.get("cover"): return
    if nm == "prev1": label(c, "PREVIOUSLY...", VW / 2, 120, 64, col=WHITE, bg=hx("#2b2d42"), pop=prog(lt, 0.1, 0.35))
    if nm == "prev2":
        term(c, "THE SCHOOL", lt, wat(i, "school"))
        for j, (s_, key) in enumerate((("BELL", "bell"), ("BLACKBOARD", "blackboard"), ("SLATES", "slate"))):
            label(c, s_, VW / 2 - 380 + j * 380, 900, 46, col=OUT, bg=CREAM, pop=prog(lt, wat(i, key), 0.3))
    if nm == "prev3": term(c, "POPULATION: 230", lt, wat(i, "two"))
    if nm == "title":
        a = prog(lt, 0.1, 0.5)
        rrect(c, 0, VH / 2 - 170, VW, 340, 0, fill=(0, 0, 0), line=None, a=0.45 * a)
        title(c, "BUILD A CITY", VW / 2, VH / 2 - 50, 140, GOLD, pop=a)
        title(c, "FROM SCRATCH", VW / 2, VH / 2 + 80, 110, WHITE, pop=prog(lt, 0.4, 0.5))
        label(c, "DAY 7: THE WELL", VW / 2, VH / 2 + 190, 50, col=WHITE, bg=BLUE, pop=prog(lt, 0.8, 0.4))
    if nm == "join0":
        term(c, "YOUR NAME COULD BE HERE", lt, F_(i, 0.55))
        for k_, (kk, ox, oz, s_, dr_, sh_) in enumerate(FAMILY):
            p = cam.proj(at(FAM_AT[0] + ox, FAM_AT[1] + oz, 2.4 * s_))
            if p: name_tag(c, p[0], p[1], ("YOU?", "YOUR NAME?", "YOU?")[k_], prog(lt, F_(i, 0.5) + 0.3 * k_, 0.4), bob=T + k_)
        label(c, "STAY TO THE END", VW / 2, 215, 42, col=WHITE, bg=RED, pop=prog(lt, F_(i, 0.15), 0.3))
    if nm == "need":
        tag3(c, "COWS IN THE WATER", 1350, 230, V(COWS[0][0], 1.4, COWS[0][1]), prog(lt, wat(i, "cows"), 0.4), 44, bg=hx("#ffb4a2"))
        tag3(c, "WASHING CLOTHES", 560, 230, at(WASHERS[0][0], WASHERS[0][1], 1.2), prog(lt, wat(i, "wash"), 0.4), 44, bg=hx("#ffb4a2"))
    if nm == "sick":
        magnifier(c, 1300, 480, 210, prog(lt, wat(i, "full"), 0.4), T)
        term(c, "TINY GERMS", lt, wat(i, "germs"), bg=RED, col=WHITE)
        label(c, "THE CHILDREN GET SICK", VW / 2, 900, 50, col=WHITE, bg=hx("#2b2d42"), pop=prog(lt, wat(i, "sick"), 0.3))
    if nm == "idea":
        term(c, "THE GROUND FILTERS IT", lt, wat(i, "filters"))
        layer_names(c, prog(lt, wat(i, "sand"), 0.5))
        p = cam.proj(V(WX, GY - WTAB - 1.0, WZ + 0.1))
        if p: label(c, "CLEAN WATER", p[0], p[1], 46, col=WHITE, bg=BLUE, pop=prog(lt, wat(i, "clean"), 0.35))
        label(c, "A WELL", VW / 2, 900, 80, col=OUT, bg=GOLD, pop=prog(lt, wat(i, "well"), 0.35))
    for k, (cn, tt) in enumerate((("ch1", "FINDING WATER"), ("ch2", "DIGGING DOWN"), ("ch3", "KEEPING IT CLEAN"), ("ch4", "THE FIRST WATER"))):
        if nm == cn: chapter_card(c, lt, k + 1, tt)
    if nm == "spot":
        tag3(c, "WELL SPOT", 1420, 230, at(WX, WZ, 0.5), prog(lt, wat(i, "spot"), 0.4), 50, bg=GOLD)
        tag3(c, "RIVER", 460, 260, at(xr(40), 40, 0), prog(lt, wat(i, "river"), 0.4), 44, bg=hx("#a8dadc"))
        tag3(c, "TOILETS", 1460, 820, at(OUTHOUSE[0], OUTHOUSE[1], 2.5), prog(lt, wat(i, "toilets"), 0.4), 42, bg=hx("#ffb4a2"))
        tag3(c, "ANIMAL PEN", 1500, 950, at(PEN[0], PEN[1], 1.5), prog(lt, wat(i, "animal"), 0.4), 42, bg=hx("#ffb4a2"))
        p = cam.proj(at(WX, WZ, 0.3)); q = cam.proj(at(PEN[0], PEN[1], 0.3))
        if p and q and lt > wat(i, "far"):
            c.set_source_rgba(1, 1, 1, 0.9 * prog(lt, wat(i, "far"), 0.4)); c.set_dash([18, 12]); c.set_line_width(6); c.move_to(p[0], p[1]); c.line_to(q[0], q[1]); c.stroke(); c.set_dash([])
    if nm == "clue":
        term(c, "MIDDLE OF SUMMER", lt, wat(i, "summer"), bg=hx("#fb8500"), col=WHITE)
        tag3(c, "STILL GREEN!", 1400, 300, at(WX, WZ, 0.2), prog(lt, wat(i, "green"), 0.4), 52, bg=GREEN, col=WHITE)
    if nm == "dig":
        tag3(c, "DIGGER", 520, 260, V(WX, GY - st["depth"] + 1.6, WZ - 0.3), prog(lt, wat(i, "digs"), 0.4), 44)
        tag3(c, "BUCKET + ROPE", 1420, 260, V(WX, GY + 2.0, WZ - 0.2), prog(lt, wat(i, "bucket"), 0.4), 44)
    if nm == "cave":
        a = prog(lt, wat(i, "cave"), 0.3) * (1 - prog(lt, wat(i, "line"), 0.3)); term(c, "CAVE-IN!", lt, wat(i, "cave"), bg=RED, col=WHITE) if a > 0 else None
        if lt > wat(i, "line"): term(c, "STONE LINING", lt, wat(i, "line"))
    if nm == "lining": tag3(c, "STONE LINING", 1420, 260, V(WX + RI + 0.15, GY - 2.0, WZ), prog(lt, wat(i, "lining"), 0.4), 46)
    if nm in ("deeper", "seep", "dry", "gravel"): depth_ruler(c, 1.0 if nm != "deeper" else prog(lt, 0.2, 0.4), st["depth"])
    if nm == "deeper":
        for key, n_ in (("five", "5 METERS"), ("eight", "8 METERS"), ("ten", "10 METERS")):
            t0 = wat(i, key)
            if t0 <= lt < t0 + 1.4 or (key == "ten" and lt >= t0): term(c, n_, lt, t0, bg=hx("#2b2d42"), col=WHITE)
        if lt > wat(i, "wet"): label(c, "WET MUD!", VW / 2, 900, 56, col=WHITE, bg=BLUE, pop=prog(lt, wat(i, "wet"), 0.3))
    if nm == "seep":
        term(c, "THE WATER TABLE", lt, wat(i, "water", 1), bg=BLUE, col=WHITE)
    if nm == "dry": label(c, "+2 METERS", 1460, 300, 56, col=OUT, bg=GOLD, pop=prog(lt, wat(i, "two"), 0.3)); term(c, "NEVER RUNS DRY", lt, wat(i, "never"), bg=GREEN, col=WHITE, y=900)
    if nm == "gravel": tag3(c, "CLEAN GRAVEL", 1420, 260, V(WX + 0.3, GY - DMAX + 0.1, WZ - 0.3), prog(lt, wat(i, "gravel"), 0.4), 46)
    if nm == "share": share_btn(c, VW / 2, 860, prog(lt, wat(i, "share"), 0.3), T)
    if nm == "wall":
        tag3(c, "STONE WALL", 1420, 260, V(WX + 1.6, GY + 0.6, WZ + 0.2), prog(lt, wat(i, "stone"), 0.4), 46)
        term(c, "KNEE HIGH", lt, wat(i, "knee"), y=900)
    if nm == "apron":
        tag3(c, "SLOPED STONE FLOOR", 1380, 230, V(WX + 2.6, GY + 0.1, WZ + 1.0), prog(lt, wat(i, "sloped"), 0.4), 44)
        tag3(c, "DRAIN", 520, 820, at(WX + 7, WZ + 4, 0.1), prog(lt, wat(i, "runs"), 0.4), 44, bg=hx("#a8dadc"))
    if nm == "roof":
        tag3(c, "ROOF", 1420, 230, V(WX + 1.0, GY + 4.0, WZ), prog(lt, wat(i, "roof"), 0.4), 48)
        for j, (s_, key) in enumerate((("LEAVES", "leaves"), ("BIRD POOP", "bird"), ("DIRTY RAIN", "dirty"))):
            b = prog(lt, wat(i, key), 0.3); x = 560 + j * 400; label(c, s_, x, 880, 42, col=OUT, bg=CREAM, pop=b); check_x(c, x + 160, 880, False, b)
    if nm == "crank":
        tag3(c, "CRANK", 1420, 230, V(WX + 1.95, GY + 2.0, WZ), prog(lt, wat(i, "crank"), 0.4), 48)
        tag3(c, "ROPE + BUCKET", 480, 230, V(WX, GY + 1.2, WZ), prog(lt, wat(i, "rope"), 0.4), 44)
    if nm == "join1":
        label(c, "ONE WORD IN STONE?", 520, 180, 56, col=OUT, bg=GOLD, pop=prog(lt, wat(i, "carve"), 0.3))
        comments_panel(c, lt, wat(i, "write"), T, DEMO, "YOUR NAME + YOUR WORD")
    if nm == "rules":
        rules_board(c, lt, wat(i, "rules"), [("ONE CLEAN BUCKET", wat(i, "one")), ("NO WASHING HERE", wat(i, "washing")), ("NO ANIMALS NEARBY", wat(i, "animals"))])
    if nm == "turn": term(c, "THE FIRST BUCKET", lt, wat(i, "bucket"))
    if nm == "clear":
        magnifier(c, 1350, 470, 190, prog(lt, 0.3, 0.4), T, clean=True)
        term(c, "CLEAR + COLD", lt, wat(i, "clear"), bg=BLUE, col=WHITE)
    if nm == "later":
        term(c, "A FEW WEEKS LATER...", lt, 0.1, bg=hx("#2b2d42"), col=WHITE)
        label(c, "NO MORE TUMMY ACHES", VW / 2 - 60, 900, 52, col=WHITE, bg=GREEN, pop=prog(lt, wat(i, "sick"), 0.3)); check_x(c, VW / 2 + 330, 900, True, prog(lt, wat(i, "sick") + 0.2, 0.3))
    if nm == "end2": congrats(c, lt, "A WELL")
    if nm == "recap":
        b = prog(lt, wat(i, "clean"), 0.3); label(c, "CLEAN WATER", VW / 2 - 60, 300, 54, col=WHITE, bg=BLUE, pop=b); check_x(c, VW / 2 + 230, 300, True, b)
    if nm == "grow":
        term(c, "POPULATION: 260", lt, F_(i, 0.7))
        pts = []
        for j in range(30):
            o, z = newcomer(j, st["comers"]); p = cam.proj(on_bridge(o, z, 2.4))
            if p and 500 < p[0] < VW - 150 and 260 < p[1] < VH - 160: pts.append(p)
        pts.sort(key=lambda p: p[0]); ch = []
        for p in pts:
            if all(math.hypot(p[0] - q[0], p[1] - q[1]) > 280 for q in ch): ch.append(p)
        for k_, p in enumerate(ch[:4]): name_tag(c, p[0], p[1], ("YOUR NAME?", "YOU?")[k_ % 2], prog(lt, F_(i, 0.45) + k_ * 0.25, 0.4), bob=T + k_)
    if nm == "rats":
        term(c, "RATS IN THE GRAIN", lt, wat(i, "rats"), bg=RED, col=WHITE)
        a = st["snow"]
        if a > 0:
            r = random.Random(9)
            for k_ in range(120):
                x = (r.uniform(0, VW) + 40 * math.sin(T + k_)) % VW; y = (r.uniform(0, VH) + T * r.uniform(60, 140)) % VH
                ell(c, x, y, r.uniform(3, 7), fill=WHITE, line=None, a=0.85 * a)
            label(c, "WINTER IS COMING", VW / 2, 900, 56, col=OUT, bg=hx("#caf0f8"), pop=prog(lt, wat(i, "winter"), 0.3))
    if nm == "cta":
        cta_overlay(c, T, lt, Wd, "BLACKSMITH", "GRANARY", wat_k(Wd, "a,", 0), wat_k(Wd, "b,", 0), wat_k(Wd, "or", 0), wat_k(Wd, "tell", 0), subA="iron tools", subB="food safe for winter")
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
        label(c, "NEXT: DAY 8", VW - 230, 260, 50, col=WHITE, bg=RED, pop=prog(lt, F_(i, 0.85), 0.4))
    hud(c, i, lt, nm)
    subtitles(c, T, i, lt)
def wat_k(Wd, key, nth):
    """word index (for cta_overlay) of the nth word starting with key"""
    k = 0
    for j, (w, s, e) in enumerate(Wd):
        if _n(w).startswith(_n(key)):
            if k == nth: return j
            k += 1
    return 0

# ------------------------------------------------------------------ frame
QUICK = ("tummy", "drink", "clear", "gravel", "seep")
def frame(c, f):
    T = f / FPS; i = line_at(T); nm = ORDER[i]; lt = T - TL[i][0]; Wd = META[i]["words"]
    st = state(i, lt); cur = cams(nm, st, lt, i); prev = None
    if i > 0:
        pi_ = i - 1; plt = TL[pi_][1] - TL[pi_][0]; prev = cams(ORDER[pi_], state(pi_, plt), plt, pi_)
        if ORDER[pi_] in QUICK or nm in QUICK or (ORDER[pi_] in CUT) != (nm in CUT): prev = None if length(V(*prev[0]) - V(*cur[0])) > 8 or (ORDER[pi_] in CUT) != (nm in CUT) else prev
    t, yaw, pitch, dist = ease_cam(i, lt, cur, prev, dur=0.45 if nm in QUICK else 1.6)
    if G.get("cover"): dist /= G.get("camscale", 1.0)
    cam.orbit(t, yaw, pitch, dist)
    env = env_at(i, lt)
    sc, sun, env = world_scene(c, cam, T, env, extra_cut=lambda x, z: math.hypot(x - WX, z - WZ) < 16 or math.hypot(x - SX, z - SZ) < 24 or math.hypot(x - cam.p[0], z - cam.p[2]) < 16
                               or math.hypot(x - PEN[0], z - PEN[1]) < 16, market_crowd=12)
    school_path(sc); school(sc, school_done(), T, night=env[0])
    ribbon(sc, [(44, 44), (WX - 2, WZ - 1)], 2.2, DIRT)
    pen_and_outhouse(sc, T)
    if st["clue"]:
        disk = lambda R, col, b: sc.ground([Face([at(WX + R * math.cos(TAU * k / 24), WZ + R * math.sin(TAU * k / 24), 0.04) for k in range(24)][::-1], col, outline=False, bias=b)])
        disk(30, (0.7, 0.66, 0.36), 8.5); disk(5.5, (0.3, 0.6, 0.22), 9.0)
    if nm in ("need", "sick", "tummy"): river_life(sc, T, nm)
    if st["cut"]:
        cutaway(sc, st, T)
        if st["tripod"]: tripod(sc)
    else:
        well_top(sc, st, T)
        if st["tripod"] and st["wall"] <= 0: tripod(sc)
    if nm == "rats": sacks_and_rats(sc, T)
    people(sc, st, T, nm, i, lt)
    sc.render(c)
    sun_rays(c, cam, sun, (1 - env[0]) * (1 - env[1]) * (0.3 + 0.7 * max(env[2], env[3])), T)
    vignette(c, 0.5)
    overlays(c, T, i, lt, st, nm, Wd)

if __name__ == "__main__":
    main(frame)
