"""The Day 8 stone granary on staddle stones (mushroom legs), oak floor, thick stone walls, willow-screen vents,
tile roof, oak door, stone steps with a rat gap, grain bins inside. Shared by Day 8 and every later episode."""
from world import *

GX, GZ = 28.0, -24.0                         # centre of the granary
HXW, HZD = 3.2, 4.2                          # half width (x) / half length (z) of the floor
LEGS = [(x, z) for x in (-2.4, 0.0, 2.4) for z in (-3.3, -1.1, 1.1, 3.3)]
LEG_ORDER = sorted(range(12), key=lambda k: (LEGS[k][1], LEGS[k][0]))
PB = max(hfn(GX + x, GZ + z) for x, z in LEGS) + 0.75   # underside of the floor beams (top of the mushroom caps)
FL = PB + 0.55                                # floor surface
WT = 0.5                                      # wall thickness (half a meter)
WHT = 3.0                                     # wall height
EAVE = FL + WHT; RIDGE_Y = EAVE + 2.3
DOORZ = (GZ - 0.7, GZ + 0.7); DOORH = 2.1
GAP = 0.7                                     # gap between the top step and the door sill
STEPS_X0 = GX + HXW + GAP
OAK = (0.5, 0.36, 0.22); OAK_D = (0.38, 0.26, 0.16); WILLOW = (0.72, 0.62, 0.38); GRAIN = (0.93, 0.78, 0.4)
BINS = [("WHEAT", (0.95, 0.8, 0.42)), ("BARLEY", (0.86, 0.72, 0.45)), ("BEANS", (0.62, 0.4, 0.3))]
GC = V(GX, FL + 1.5, GZ)

def gempty(**kw):
    st = dict(ghost=0.0, stakes=0.0, legs=0.0, caps=0.0, beams=0.0, floor=0.0, walls=0.0, vents=0.0, roof=0.0, door=0.0, bar=0.0,
              steps=0.0, bins=0.0, fill=0.0, cut=False)
    st.update(kw); return st
def gdone(**kw):
    return gempty(**dict(dict(legs=1.0, caps=1.0, beams=1.0, floor=1.0, walls=1.0, vents=1.0, roof=1.0, door=1.0, bar=1.0, steps=1.0, bins=1.0, fill=1.0), **kw))

def _leg(F, x, z, u_leg, u_cap):
    g = hfn(x, z); top = PB - 0.2
    if u_leg > 0:
        h = (top - g + 0.3) * u_leg
        F += cyl(x, g - 0.3, z, 0.26, h, jitter(STONE, int(x * 7 + z), 0.04), n=8, r2=0.17, tex=stone_tex)
    if u_cap > 0:
        y = lerp(top + 1.2, top, ease(u_cap))
        F += cyl(x, y, z, 0.62, 0.2, lc(STONE, WHITE, 0.08), n=12, r2=0.55)

def granary(sc, st, T, night=0.0):
    """st: progress 0..1 for each part; st['cut'] removes the roof and the +z half so we can see inside"""
    F = []
    if st["ghost"] > 0:
        a = st["ghost"]; g = (1.0, 0.92, 0.55)
        sc.faces(box(GX - HXW, PB, GZ - HZD, GX + HXW, EAVE, GZ + HZD, g, alpha=0.45 * a) +
                 gable(GX - HXW, GX + HXW, GZ - HZD, GZ + HZD, EAVE, RIDGE_Y, g, axis="z", alpha=0.45 * a))
    if st["stakes"] > 0:
        for (x, z) in ((-HXW, -HZD), (HXW, -HZD), (HXW, HZD), (-HXW, HZD)):
            sc.faces(cyl(GX + x, hfn(GX + x, GZ + z), GZ + z, 0.07, 1.2 * st["stakes"], WOOD, n=5))
        if st["stakes"] >= 1:
            sc.line3([at(GX + x, GZ + z, 1.0) for x, z in ((-HXW, -HZD), (HXW, -HZD), (HXW, HZD), (-HXW, HZD), (-HXW, -HZD))], (0.95, 0.95, 0.9), 0.04)
    # staddle stones: legs rise one by one, then the mushroom caps drop on
    nl = st["legs"] * 12; nc = st["caps"] * 12
    for j, k in enumerate(LEG_ORDER):
        x, z = LEGS[k]
        _leg(F, GX + x, GZ + z, clamp(nl - j), clamp(nc - j))
    sc.faces(F); sc.cast(F[::4], hfn(GX, GZ)); F = []
    # oak beams along z on top of each row of caps, then joists, then the plank floor
    b = st["beams"]
    if b > 0:
        for x in (-2.4, 0.0, 2.4):
            L = (2 * HZD) * clamp(b * 1.5 - (x + 2.4) / 2.4 * 0.25)
            if L > 0.05: F += box(GX + x - 0.18, PB, GZ - HZD, GX + x + 0.18, PB + 0.32, GZ - HZD + L, OAK_D)
        for j in range(9):
            if b * 9 > j + 1.5:
                z = GZ - HZD + 0.3 + j * (2 * HZD - 0.6) / 8; F += box(GX - HXW, PB + 0.32, z - 0.1, GX + HXW, PB + 0.48, z + 0.1, OAK)
    f = st["floor"]
    if f > 0:
        z1 = GZ - HZD + 2 * HZD * f
        F += box(GX - HXW, PB + 0.48, GZ - HZD, GX + HXW, FL, z1, (0.62, 0.46, 0.3), tex={s_: plank_tex for s_ in "tfklr"})
    sc.faces(F); F = []
    # thick stone walls, course by course (door gap on +x, vents high up)
    w = st["walls"]
    if w > 0:
        h = WHT * w; y0 = FL
        def wall_box(x0, z0, x1, z1, ya, yb):
            yb = min(yb, y0 + h)
            if yb > ya: F.extend(box(x0, ya, z0, x1, yb, z1, jitter(STONE, int(x0 + z0), 0.03), tex={s_: stone_tex for s_ in "fklrt"}))
        cut = st["cut"]
        zm = GZ if cut else GZ + HZD
        wall_box(GX - HXW, GZ - HZD, GX + HXW, GZ - HZD + WT, y0, y0 + WHT)                        # -z end wall
        if not cut: wall_box(GX - HXW, GZ + HZD - WT, GX + HXW, GZ + HZD, y0, y0 + WHT)            # +z end wall
        wall_box(GX - HXW, GZ - HZD, GX - HXW + WT, zm, y0, y0 + WHT)                               # -x long wall
        wall_box(GX + HXW - WT, GZ - HZD, GX + HXW, DOORZ[0], y0, y0 + WHT)                         # +x long wall with door
        if not cut:
            wall_box(GX + HXW - WT, DOORZ[1], GX + HXW, zm, y0, y0 + WHT)
        else:
            wall_box(GX + HXW - WT, DOORZ[1], GX + HXW, GZ + 0.01, y0, y0 + WHT) if False else None
        wall_box(GX + HXW - WT, DOORZ[0], GX + HXW, DOORZ[1], y0 + DOORH, y0 + WHT)                 # lintel
        if w >= 1 and not cut:                                                                     # dark doorway when the door is open
            F.append(Face([V(GX + HXW + 0.01, FL, DOORZ[0]), V(GX + HXW + 0.01, FL, DOORZ[1]), V(GX + HXW + 0.01, FL + DOORH, DOORZ[1]), V(GX + HXW + 0.01, FL + DOORH, DOORZ[0])][::-1],
                          (0.08, 0.06, 0.05), bias=-0.3))
    sc.faces(F); sc.cast(F[::3], hfn(GX, GZ)); F = []
    v = st["vents"]
    if v > 0 and w >= 1:
        y = FL + WHT - 0.75
        def slit(P, nrm, axis, k):
            a = clamp(v * 6 - k)
            if a <= 0: return
            if axis == "x":
                pts = [P + V(0, -0.35, -0.12), P + V(0, -0.35, 0.12), P + V(0, 0.35, 0.12), P + V(0, 0.35, -0.12)]
            else:
                pts = [P + V(-0.12, -0.35, 0), P + V(0.12, -0.35, 0), P + V(0.12, 0.35, 0), P + V(-0.12, 0.35, 0)]
            fc = Face(pts, lc((0.1, 0.08, 0.06), WILLOW, 0.75 * a), bias=-0.3, tex=grid_tex(4, 3, col=(0.3, 0.22, 0.1), a=0.8 * a))
            if dot(fc.n, nrm) < 0: fc = Face(pts[::-1], fc.col, bias=-0.3, tex=fc.tex)
            F.append(fc)
        for k, z in enumerate((-2.6, 0.0, 2.6)):
            slit(V(GX - HXW - 0.01, y, GZ + z), V(-1, 0, 0), "x", k)
        for k, z in enumerate((-2.6, 2.6)):
            slit(V(GX + HXW + 0.01, y, GZ + z), V(1, 0, 0), "x", 3 + k)
        if not st["cut"]: slit(V(GX, y, GZ + HZD + 0.01), V(0, 0, 1), "z", 5)
        slit(V(GX, y, GZ - HZD - 0.01), V(0, 0, -1), "z", 5)
    sc.faces(F); F = []
    # roof: clay tiles, wide overhang
    r = st["roof"]
    if r > 0 and not st["cut"]:
        for j in range(5):
            if r * 5 > j + 0.3:
                x = GX - HXW + 0.2 + j * (2 * HXW - 0.4) / 4
                F += box(x - 0.1, EAVE, GZ - HZD - 0.9, x + 0.1, EAVE + 0.2, GZ + HZD + 0.9, OAK_D)          # wall plates / purlins
        if r >= 0.35:
            u = clamp((r - 0.35) / 0.65)
            F += gable(GX - HXW, GX + HXW, GZ - HZD, GZ - HZD + 2 * HZD * max(0.05, u), EAVE + 0.15, RIDGE_Y, TILE, tex=tile_tex, over=0.95, axis="z")
            if u >= 1:
                for sz in (-1, 1):
                    gz = GZ + sz * (HZD - WT / 2)
                    F.append(Face([V(GX - HXW, EAVE + 0.15, gz), V(GX + HXW, EAVE + 0.15, gz), V(GX, RIDGE_Y - 0.05, gz)][::(1 if sz > 0 else -1)], lc(STONE, BLACK, 0.05), tex=stone_tex))
    sc.faces(F); sc.cast(F[::2], hfn(GX, GZ)); F = []
    # door + bar
    d = st["door"]
    if d > 0 and not st["cut"]:
        ang = (1 - d) * 1.6 if d < 1 else st.get("door_open", 0.0)
        hinge = V(GX + HXW + 0.06, FL, DOORZ[0])
        P = [V(0, 0, 0), V(0, 0, 1.4), V(0, DOORH, 1.4), V(0, DOORH, 0)]
        def rot(p): return hinge + V(math.sin(ang) * p[2], p[1], math.cos(ang) * p[2])
        door = box(0, 0, 0, 0.12, DOORH, 1.4, OAK, tex={s_: plank_tex for s_ in "fklr"})
        door = [Face([rot(p) for p in fc.V], fc.col, tex=fc.tex) for fc in door]
        F += door
        if st["bar"] > 0 and ang < 0.05:
            yb = FL + 1.1; zb = lerp(GZ + 2.5, GZ, ease(st["bar"]))
            F += box(GX + HXW + 0.18, yb - 0.09, zb - 1.1, GX + HXW + 0.34, yb + 0.09, zb + 1.1, OAK_D)
            for zz in (GZ - 0.95, GZ + 0.95): F += box(GX + HXW + 0.12, yb - 0.16, zz - 0.08, GX + HXW + 0.36, yb + 0.16, zz + 0.08, (0.3, 0.2, 0.12))
    sc.faces(F); F = []
    # stone steps that stop short of the door
    s = st["steps"]
    if s > 0:
        n = 4
        for j in range(n):
            if s * n <= j: break
            top = FL - 0.05 - j * (FL - hfn(STEPS_X0, GZ)) / n
            x0 = STEPS_X0 + j * 0.55
            F += box(x0, hfn(x0 + 0.3, GZ) - 0.3, GZ - 0.85, x0 + 0.55 + (n - 1 - j) * 0.0, top, GZ + 0.85, jitter(STONE, j, 0.05), tex={s_: stone_tex for s_ in "fklrt"})
        F += box(STEPS_X0 + 0.55 * n - 0.05, hfn(STEPS_X0 + 2.4, GZ) - 0.3, GZ - 0.85, STEPS_X0 + 0.55 * n + 0.4, hfn(STEPS_X0 + 2.4, GZ) + 0.12, GZ + 0.85, PAVE) if s >= 1 else []
    sc.faces(F); sc.cast(F[::2], hfn(GX, GZ)); F = []
    # bins inside (only drawn when we can see in)
    bn = st["bins"]
    if bn > 0 and st["cut"]:
        for j, (nm, col) in enumerate(BINS):
            u = clamp(bn * 3 - j)
            if u <= 0: continue
            z0 = GZ - HZD + WT + 0.15 + j * 1.25; z1 = z0 + 1.1
            x0, x1 = GX - HXW + WT + 0.1, GX + 0.6
            hgt = 1.9 * u
            F += box(x0, FL, z0, x1, FL + hgt, z0 + 0.08, OAK, tex={s_: plank_tex for s_ in "fk"}) + box(x0, FL, z1 - 0.08, x1, FL + hgt, z1, OAK, tex={s_: plank_tex for s_ in "fk"})
            F += box(x1 - 0.08, FL, z0, x1, FL + hgt, z1, OAK, tex={"r": plank_tex, "l": plank_tex}) + box(x0, FL, z0, x0 + 0.08, FL + hgt, z1, OAK)
            if u >= 1:
                F += box(x1, FL + 0.05, (z0 + z1) / 2 - 0.2, x1 + 0.35, FL + 0.4, (z0 + z1) / 2 + 0.2, OAK_D)          # the little slide at the bottom
                fl = st["fill"]
                if fl > 0:
                    gy_ = FL + 0.1 + 1.7 * fl
                    F.append(Face([V(x0 + 0.08, gy_, z0 + 0.08), V(x0 + 0.08, gy_, z1 - 0.08), V(x1 - 0.08, gy_, z1 - 0.08), V(x1 - 0.08, gy_, z0 + 0.08)], col, tex=grid_tex(8, 8, col=lc(col, BLACK, 0.25), a=0.25), bias=0.2))
    sc.faces(F)

def sack(sc, P, col=(0.83, 0.68, 0.47), s=1.0):
    sc.faces(cyl(P[0], P[1], P[2], 0.34 * s, 0.7 * s, col, n=8, r2=0.24 * s))

def cat(sc, P, yaw, T, k=0):
    x, y, z = P; F = []
    col = (0.95, 0.55, 0.2) if k == 0 else (0.25, 0.24, 0.25)
    F += box(x - 0.12, y + 0.14, z - 0.28, x + 0.12, y + 0.36, z + 0.2, col)
    F += box(x - 0.11, y + 0.3, z + 0.18, x + 0.11, y + 0.5, z + 0.38, col)
    F += box(x - 0.1, y + 0.5, z + 0.22, x - 0.04, y + 0.58, z + 0.28, col) + box(x + 0.04, y + 0.5, z + 0.22, x + 0.1, y + 0.58, z + 0.28, col)
    for dx in (-0.08, 0.08):
        for dz in (-0.2, 0.14): F += box(x + dx - 0.03, y, z + dz - 0.03, x + dx + 0.03, y + 0.16, z + dz + 0.03, col)
    F = rot_faces(F, P, yaw); sc.faces(F)
    sw = math.sin(T * 3 + k) * 0.2
    sc.line3([rotY(V(x, y + 0.32, z - 0.28), P, yaw), rotY(V(x + sw, y + 0.6, z - 0.45), P, yaw)], col, 0.035)

def rat(sc, P, yaw):
    x, y, z = P
    F = box(x - 0.08, y, z - 0.2, x + 0.08, y + 0.14, z + 0.18, (0.42, 0.4, 0.4)) + box(x - 0.06, y + 0.02, z + 0.18, x + 0.06, y + 0.12, z + 0.3, (0.5, 0.47, 0.47))
    sc.faces(rot_faces(F, V(x, y, z), yaw))
    sc.line3([rotY(V(x, y + 0.07, z - 0.2), V(x, y, z), yaw), rotY(V(x, y + 0.05, z - 0.5), V(x, y, z), yaw)], (0.75, 0.55, 0.55), 0.02)
