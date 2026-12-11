"""The Day 7 well (stone collar, wall, sloped floor, roof, crank, bucket) + animal pen and outhouse. Shared by Day 7 and every later episode."""
from world import *

# ------------------------------------------------------------------ the well
WX, WZ = 50.0, 54.0
GY = hfn(WX, WZ)
RI, RO = 0.8, 1.15                     # shaft inner radius / stone lining outer radius
DMAX = 12.0                            # final depth below ground
WTAB = 10.0                            # water table depth
STONEW = (0.68, 0.65, 0.6)
PEN = (114.0, -22.0); OUTHOUSE = (100.0, -36.0)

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
