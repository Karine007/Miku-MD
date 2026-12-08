"""Build a City From Scratch - Day 6: the school.   python3 day6.py stills all 0.6 | render"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE)); sys.path.insert(0, HERE)
from world import *
from cta import *
from script import LINES
AUDIO = os.environ.get("AUDIO", "/tmp/claude-0/s/512809031977/scratchpad/day6/audio")

PAD = {i: (0.9 if nm.startswith("ch") or nm in ("join0", "join1", "share", "title", "prev3", "change", "idea", "bell", "stove", "abacus", "rules",
                                                  "ring", "myname", "right", "end2", "sick") else 0.45) for i, (_, _, nm) in enumerate(LINES)}
PAD[len(LINES) - 1] = 2.5
META, TL, TOTAL, ORDER = setup(LINES, os.path.join(AUDIO, "lines.json"), PAD, start=0.6)
IDX = {n: k for k, n in enumerate(ORDER)}
cam = Cam(fov=42)
def after(i, nm): return i >= IDX[nm]
def ramp(lt, i, a, b): return clamp((lt - F_(i, a)) / max(0.01, F_(i, b) - F_(i, a)))
def P_(nm, i, lt, a=0.0, d=None):
    k = IDX[nm]
    if i < k: return 0.0
    if i > k: return 1.0
    dur = d if d is not None else F_(i, 1.0) * (1 - a)
    return ease(clamp((lt - F_(i, a)) / max(0.1, dur)))

# ------------------------------------------------------------------ school geometry (long axis along z, front door faces +x / the road)
SX, SZ = SCH
X0, X1, Z0, Z1 = SX - 4.5, SX + 4.5, SZ - 7.0, SZ + 7.0
YF = 7.65; WH = 4.4; RIDGE = YF + WH + 3.4; YB = 5.0          # floor, wall height, ridge, foundation bottom
DOOR = (SZ - 0.8, SZ + 0.8)
WIN_FRONT = [(SZ - 5.2, SZ - 3.6), (SZ - 3.0, SZ - 1.6), (SZ + 1.6, SZ + 3.0), (SZ + 3.6, SZ + 5.2)]
WIN_BACK = [(SZ - 5.4, SZ - 3.6), (SZ - 2.6, SZ - 0.8), (SZ + 0.8, SZ + 2.6), (SZ + 3.6, SZ + 5.4)]
SILL, HEAD = 1.0, 3.5
BOARD_Z = Z0 + 0.32                                          # blackboard on the south wall, facing +z
DESKS = [(SX - 2.4 + c * 2.4, SZ - 3.2 + r * 2.0) for r in range(4) for c in range(3)]
STOVE = (X0 + 1.0, Z1 - 1.1)
TOWER = (SX, SZ + 2.0)
WALLC = (0.74, 0.38, 0.27)

def _wall_x(x, zs, open_, y0, y1, h, sgn, col):
    """wall in the plane x=const from z0..z1 with openings [(za,zb,sill,head)], built up to height h"""
    F = []; za_all = [zs[0]] + sum([[a, b] for a, b, s, t in open_], []) + [zs[1]]
    t = 0.32
    def slab(za, zb, ya, yb):
        yb = min(yb, y0 + h)
        if yb <= ya or zb <= za: return
        xa, xb = (x - t, x) if sgn > 0 else (x, x + t)
        F.extend(box(xa, ya, za, xb, yb, zb, col, tex={s_: brick_tex for s_ in "fklrt"}))
    for k in range(0, len(za_all), 2): slab(za_all[k], za_all[k + 1], y0, y1)
    for (a, b, s, t_) in open_:
        slab(a, b, y0, y0 + s); slab(a, b, y0 + t_, y1)
    return F
def _wall_z(z, xs, open_, y0, y1, h, sgn, col):
    F = []; xa_all = [xs[0]] + sum([[a, b] for a, b, s, t in open_], []) + [xs[1]]; t = 0.32
    def slab(xa, xb, ya, yb):
        yb = min(yb, y0 + h)
        if yb <= ya or xb <= xa: return
        za, zb = (z - t, z) if sgn > 0 else (z, z + t)
        F.extend(box(xa, ya, za, xb, yb, zb, col, tex={s_: brick_tex for s_ in "fklrt"}))
    for k in range(0, len(xa_all), 2): slab(xa_all[k], xa_all[k + 1], y0, y1)
    for (a, b, s, t_) in open_:
        slab(a, b, y0, y0 + s); slab(a, b, y0 + t_, y1)
    return F

def school(sc, st, T, night=0.0):
    f = st["found"]
    if st["ghost"] > 0:
        a = st["ghost"]; g = (1.0, 0.92, 0.55)
        sc.faces(box(X0, YF, Z0, X1, YF + WH, Z1, g, alpha=0.5 * a) + gable(X0, X1, Z0, Z1, YF + WH, RIDGE, g, axis="z", alpha=0.5 * a))
    if st["stakes"] > 0:
        for (x, z) in ((X0, Z0), (X1, Z0), (X1, Z1), (X0, Z1)):
            sc.faces(cyl(x, hfn(x, z), z, 0.07, 1.2 * st["stakes"], WOOD, n=5))
        if st["stakes"] >= 1:
            pts = [V(x, hfn(x, z) + 1.0, z) for x, z in ((X0, Z0), (X1, Z0), (X1, Z1), (X0, Z1), (X0, Z0))]
            sc.line3(pts, (0.95, 0.95, 0.9), 0.04)
    if f <= 0: return
    # foundation: stone blocks course by course
    nC = 5; F = []
    for k in range(nC):
        if f * nC <= k: break
        u = clamp(f * nC - k); ya = YB + (YF - YB) * k / nC; yb = ya + (YF - YB) / nC * u
        F += box(X0 - 0.3, ya, Z0 - 0.3, X1 + 0.3, yb, Z1 + 0.3, jitter(STONE, k, 0.03), sides="fklr" + ("t" if k == nC - 1 and u >= 1 else ""), tex={s_: stone_tex for s_ in "fklr"})
    if f >= 1:   # floor + steps at the door
        F.append(Face([V(X0, YF + 0.01, Z0), V(X0, YF + 0.01, Z1), V(X1, YF + 0.01, Z1), V(X1, YF + 0.01, Z0)], (0.62, 0.47, 0.3), tex=grid_tex(1, 12, a=0.2, vlines=False)))
        for s_ in range(3):
            F += box(X1 + 0.3 + s_ * 0.45, YF - 0.3 * (s_ + 1), DOOR[0] - 0.6, X1 + 0.75 + s_ * 0.45, YF - 0.3 * s_, DOOR[1] + 0.6, STONE)
    sc.faces(F)
    h = WH * st["walls"]
    if h > 0:
        cut = st["cut"]
        W = []
        if cut < 0.5: W += _wall_x(X1, (Z0, Z1), [(a, b, SILL, HEAD) for a, b in WIN_FRONT] + [(DOOR[0], DOOR[1], 0.0, 2.9)], YF, YF + WH, h, 1, WALLC)
        else: W += _wall_x(X1, (Z0, Z1), [(a, b, SILL, HEAD) for a, b in WIN_FRONT] + [(DOOR[0], DOOR[1], 0.0, 2.9)], YF, YF + min(WH, SILL), min(h, SILL), 1, WALLC)
        W += _wall_x(X0 + 0.32, (Z0, Z1), [(a, b, SILL, HEAD) for a, b in WIN_BACK], YF, YF + WH, h, 1, WALLC)
        W += _wall_z(Z0 + 0.32, (X0 + 0.32, X1 - 0.32), [(SX - 1.0, SX + 1.0, SILL + 1.6, HEAD + 0.3)] if False else [], YF, YF + WH, h, 1, WALLC)
        W += _wall_z(Z1, (X0 + 0.32, X1 - 0.32), [(SX - 1.2, SX + 1.2, SILL, HEAD)], YF, YF + WH, h, 1, WALLC)
        sc.faces(W); sc.cast(W[::3], YF)
        if st["walls"] >= 1:
            glass = (0.55, 0.72, 0.85) if night < 0.4 else (1.0, 0.85, 0.5)
            G_ = []
            for (a, b) in WIN_FRONT if cut < 0.5 else []:
                G_.append(Face([V(X1 - 0.16, YF + SILL, a), V(X1 - 0.16, YF + SILL, b), V(X1 - 0.16, YF + HEAD, b), V(X1 - 0.16, YF + HEAD, a)][::-1], glass, double=True, alpha=0.75, spec=1.5, emis=night))
            for (a, b) in WIN_BACK:
                G_.append(Face([V(X0 + 0.16, YF + SILL, a), V(X0 + 0.16, YF + SILL, b), V(X0 + 0.16, YF + HEAD, b), V(X0 + 0.16, YF + HEAD, a)], glass, double=True, alpha=0.75, spec=1.5, emis=night))
            sc.faces(G_)
            for (a, b) in (WIN_FRONT if cut < 0.5 else []) + []:      # window crosses
                m = (a + b) / 2; sc.line3([V(X1 + 0.02, YF + SILL, m), V(X1 + 0.02, YF + HEAD, m)], WOOD_D, 0.08); sc.line3([V(X1 + 0.02, YF + (SILL + HEAD) / 2, a), V(X1 + 0.02, YF + (SILL + HEAD) / 2, b)], WOOD_D, 0.08)
            if cut < 0.5:  # door
                dz = DOOR; sc.face(Face([V(X1 + 0.01, YF, dz[0]), V(X1 + 0.01, YF, dz[1]), V(X1 + 0.01, YF + 2.9, dz[1]), V(X1 + 0.01, YF + 2.9, dz[0])][::-1], WOOD_D, double=True, tex=grid_tex(4, 1, a=0.3)))
    # roof
    r = st["roof"]
    if r > 0 and st["cut"] < 0.5:
        zz1 = lerp(Z0 - 0.5, Z1 + 0.5, r)
        R = gable(X0, X1, Z0, Z1, YF + WH, RIDGE, TILE, wall=WALLC if r >= 1 else None, tex=tile_tex, over=0.55, axis="z")
        R = xform(R, lambda p: V(p[0], p[1], min(p[2], zz1)))
        sc.faces(R); sc.cast(R[:2], YF)
    # bell tower on the ridge
    b = st["tower"]
    if b > 0 and st["cut"] < 0.5:
        tx, tz = TOWER; y0 = RIDGE - 0.6; th = 3.0 * b; F = []
        F += box(tx - 0.9, y0 - 0.6, tz - 0.9, tx + 0.9, y0 + 0.6, tz + 0.9, (0.93, 0.88, 0.78))
        for (dx, dz) in ((-0.8, -0.8), (0.8, -0.8), (0.8, 0.8), (-0.8, 0.8)): F += cyl(tx + dx, y0 + 0.6, tz + dz, 0.1, th - 0.6, WOOD, n=5, caps=False)
        if b >= 1:
            F += cone(tx, y0 + th, tz, 1.4, 1.4, TILE, n=4)
            sw = st["swing"]
            bell = cone(tx, y0 + 1.3, tz, 0.5, 0.9, (0.85, 0.68, 0.2), n=10, spec=1.5) + sphere(tx, y0 + 2.2, tz, 0.22, (0.85, 0.68, 0.2), nu=6, nv=3)
            if sw: bell = xform(bell, lambda p: V(p[0], y0 + 2.3 + (p[1] - y0 - 2.3) * math.cos(sw) - (p[2] - tz) * math.sin(sw), tz + (p[1] - y0 - 2.3) * math.sin(sw) + (p[2] - tz) * math.cos(sw)))
            F += bell
        sc.faces(F)
    if st["walls"] >= 1: interior(sc, st, T)

def board_tex(lines_, size=0.36, col=(0.95, 0.95, 0.92)):
    """chalk text on a quad face; lines_: list of (text, x_m, y_m) in metres from the top-left corner of the board"""
    def fn(c, S, f, depth, Wm=3.8, Hm=1.5):
        a, b, cc, d = S
        ex = ((b[0] - a[0]) / Wm, (b[1] - a[1]) / Wm); ey = ((a[0] - d[0]) / Hm, (a[1] - d[1]) / Hm)
        c.save(); c.transform(cairo.Matrix(ex[0], ex[1], ey[0], ey[1], d[0], d[1]))
        c.select_font_face("Fredoka", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(size); c.set_source_rgba(*col, 0.95)
        for s, x, y in lines_:
            c.move_to(x, y); c.show_text(s)
        c.restore()
    return fn

def interior(sc, st, T):
    F = []
    if st["desks"] > 0:
        n = st["desks"] * len(DESKS)
        for k, (x, z) in enumerate(DESKS):
            u = clamp(n - k)
            if u <= 0: continue
            y = YF + 0.0
            hgt = 0.75 * ease(u)
            F += box(x - 0.95, y + hgt - 0.06, z - 0.32, x + 0.95, y + hgt, z + 0.32, (0.62, 0.45, 0.28), tex={"t": plank_tex})
            F += box(x - 0.9, y, z - 0.05, x + 0.9, y + hgt - 0.06, z + 0.05, (0.5, 0.36, 0.22), sides="fk")
            F += box(x - 0.95, y + 0.42 * ease(u) - 0.05, z + 0.55, x + 0.95, y + 0.42 * ease(u), z + 0.85, (0.58, 0.42, 0.26))          # bench behind
            if st["slates"] > 0 and u >= 1:
                for j in (-0.5, 0.5):
                    if (k * 2 + (j > 0)) / (2 * len(DESKS)) < st["slates"]:
                        F += box(x + j - 0.22, y + hgt, z - 0.16, x + j + 0.22, y + hgt + 0.03, z + 0.14, (0.18, 0.2, 0.22), sides="tfklr")
        # teacher's desk
        F += box(SX - 1.0, YF + 0.78, Z0 + 1.2, SX + 1.0, YF + 0.86, Z0 + 2.0, (0.55, 0.38, 0.22)) + box(SX - 0.9, YF, Z0 + 1.25, SX + 0.9, YF + 0.78, Z0 + 1.95, (0.48, 0.34, 0.2), sides="fklr")
    if st["board"] > 0:
        w = 3.8 * st["board"]; y0, y1 = YF + 1.25, YF + 2.75
        F += box(SX - w / 2 - 0.12, y0 - 0.12, Z0 + 0.3, SX + w / 2 + 0.12, y1 + 0.12, Z0 + 0.34, WOOD)
        bt = board_tex(st["chalk"]) if st["chalk"] else None
        F.append(Face([V(SX - w / 2, y0, BOARD_Z + 0.04), V(SX + w / 2, y0, BOARD_Z + 0.04), V(SX + w / 2, y1, BOARD_Z + 0.04), V(SX - w / 2, y1, BOARD_Z + 0.04)], (0.12, 0.16, 0.14), tex=bt, bias=0.1, outline=False))
    if st["stove"] > 0:
        x, z = STOVE; y = YF; s = st["stove"]
        F += cyl(x, y, z, 0.45, 1.0 * s, (0.2, 0.2, 0.22), n=10, spec=0.8) + cyl(x, y + 1.0 * s, z, 0.12, (RIDGE - YF - 1.4) * s, (0.25, 0.25, 0.27), n=6)
        if st["fire"] > 0:
            F.append(Face([V(x + 0.46, y + 0.25, z - 0.18), V(x + 0.46, y + 0.25, z + 0.18), V(x + 0.46, y + 0.6, z + 0.18), V(x + 0.46, y + 0.6, z - 0.18)][::-1], (1.0, 0.55, 0.15), emis=1.0, double=True, outline=False))
            sc.sprite(V(x + 0.6, y + 0.45, z), lambda c_, sx, sy, sp: glow(c_, sx, sy, max(10, 2.2 * sp), (1.0, 0.6, 0.2), 0.45 * st["fire"]), bias=1)
            top = V(x, RIDGE + 0.3, z)
            for j in range(4):
                u = (T * 0.3 + j / 4) % 1; sc.sprite(top + V(u * 1.2, u * 5, 0), lambda c_, sx, sy, s_, u=u: ell(c_, sx, sy, max(2, (0.3 + u) * s_), fill=(0.85, 0.85, 0.88), line=None, a=0.45 * (1 - u)), bias=1)
    if st["abacus"] > 0:
        x, z = SX + 2.6, Z0 + 0.9; y = YF; F2 = []
        F2 += box(x - 0.75, y, z - 0.06, x - 0.68, y + 1.9, z + 0.06, WOOD) + box(x + 0.68, y, z - 0.06, x + 0.75, y + 1.9, z + 0.06, WOOD)
        F2 += box(x - 0.75, y + 0.65, z - 0.06, x + 0.75, y + 0.72, z + 0.06, WOOD) + box(x - 0.75, y + 1.83, z - 0.06, x + 0.75, y + 1.9, z + 0.06, WOOD)
        cols = [(0.9, 0.25, 0.25), (0.95, 0.75, 0.2), (0.25, 0.55, 0.9), (0.3, 0.7, 0.4), (0.8, 0.45, 0.75)]
        for r_ in range(5):
            yy = y + 0.85 + r_ * 0.22; sc.line3([V(x - 0.68, yy, z), V(x + 0.68, yy, z)], (0.5, 0.5, 0.5), 0.015)
            moved = st["beads"][r_] if st["beads"] else 0
            for j in range(10):
                bx = (x - 0.6 + j * 0.075) if j >= moved else (x + 0.6 - (moved - 1 - j) * 0.075 - 0.0)
                if j < moved: bx = x + 0.6 - (moved - j - 1) * 0.075 - 0.075 * 0
                F2 += sphere(bx, yy, z, 0.04, cols[r_], nu=6, nv=3)
        sc.faces(F2)
    sc.faces(F)

# ------------------------------------------------------------------ people
GIRL_SHIRT = (0.85, 0.25, 0.25)
def girl(sc, P, yaw, T, pose="stand", walk=0.0, hold=None):
    human(sc, P, yaw, T, k=2, s=0.62, dress=True, shirt=GIRL_SHIRT, pose=pose, walk=walk, cast=True, hold=hold)
def kid(sc, P, yaw, T, j, pose="stand", walk=0.0, hold=None):
    rr = random.Random(j * 31 + 5)
    human(sc, P, yaw, T, k=300 + j, s=rr.uniform(0.58, 0.7), dress=rr.random() < 0.45, pose=pose, walk=walk, hold=hold)
STALL0 = STALLS[1]          # the bread stall (row 0 faces +z)
TRADER_AT = (STALL0[0] + 0.3, STALL0[1] - 1.4)
GIRL_MK = (STALL0[0] - 0.3, STALL0[1] + 1.8)
TEACHER_AT = (SX + 1.4, Z0 + 1.0)
FAMILY = [(0, 0.0, 0.0, 1.05, False, (0.25, 0.42, 0.72)), (1, 1.1, 0.4, 0.98, True, (0.32, 0.6, 0.38)), (2, 0.6, -0.9, 0.62, True, GIRL_SHIRT)]
FAM_AT = (X1 + 6.0, SZ + 6.0)
SEATS = [(x + j, z + 0.68) for (x, z) in DESKS for j in (-0.5, 0.5)]
GIRL_SEAT = SEATS[9]

def run_path(j):
    """kids running to school: half from the bridge (via market), half from the village"""
    if j % 2 == 0: pts = [(BXC + RAMP + 2, BZ + (j % 3 - 1) * 0.8), (MK_X0 + 14, MK_Z0 - 2), (24, 98), (34, 72), (X1 + 2.0, SZ)]
    else: pts = [(VX + 12 * math.cos(GATES[0]), VZ + 12 * math.sin(GATES[0])), gate_pt(GATES[0]), (40, 52), (34, 68), (X1 + 2.0, SZ)]
    return pts
def along(pts, u):
    L = [math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:])]; tot = sum(L); d = clamp(u) * tot
    for (a, b), l in zip(zip(pts, pts[1:]), L):
        if d <= l: t = d / l; return (lerp(a[0], b[0], t), lerp(a[1], b[1], t)), math.atan2(b[0] - a[0], b[1] - a[1])
        d -= l
    a, b = pts[-2], pts[-1]; return b, math.atan2(b[0] - a[0], b[1] - a[1])
def newcomer(j, u):
    rr = random.Random(j + 500); o = -RAMP - 6 - j * 2.3 + u * 70; z = ((j % 3) - 1) * 1.15 + rr.uniform(-0.2, 0.2); return o, z

def people(sc, st, T, nm, i, lt):
    if nm == "join0":
        for kk, ox, oz, s, dress, shirt in FAMILY: human(sc, at(FAM_AT[0] + ox, FAM_AT[1] + oz), math.pi / 2 + 0.3, T, k=kk, s=s, dress=dress, shirt=shirt, cast=True)
    if nm in ("need", "count", "change", "later", "right"):
        old = nm in ("need", "count", "change")
        human(sc, at(*TRADER_AT), 0.0, T, k=133, shirt=(0.9, 0.85, 0.75), hair=(0.5, 0.35, 0.2), pose="point" if nm == "change" else "stand")
        girl(sc, at(*GIRL_MK), (1.3 if nm in ("change", "right") else math.pi), T, pose="cheer" if nm == "right" else "stand")
        human(sc, at(GIRL_MK[0] - 1.4, GIRL_MK[1] - 0.2), math.pi - 0.3, T, k=0, s=1.05, shirt=(0.25, 0.42, 0.72), cast=True)
    if st["workers"]:
        r = random.Random(4)
        for j in range(5):
            u = (T * 0.08 + j / 5) % 1
            x = lerp(X1 + 6, X1 + 1.0, abs(math.sin(u * math.pi))); z = SZ - 6 + j * 3
            human(sc, at(x, z) if x > X1 + 0.4 else V(x, YF, z), -math.pi / 2 if u < 0.5 else math.pi / 2, T, k=60 + j, walk=1.0, carry=True)
        human(sc, at(X1 + 3, Z0 - 2), -0.8, T, k=66, pose="chop")
    if st["teacher"] > 0:
        u = st["teacher"]; P = (lerp(X1 + 3, TEACHER_AT[0], clamp(u)), lerp(SZ, TEACHER_AT[1], clamp(u)))
        y = YF if P[0] < X1 + 0.2 else hfn(*P)
        human(sc, V(P[0], y, P[1]), math.pi if u < 1 else 0.0, T, k=150, s=1.0, hair=(0.85, 0.85, 0.83), shirt=(0.35, 0.3, 0.55), walk=1.0 if u < 1 else 0.0,
              pose="write" if nm in ("letters",) and u >= 1 else ("point" if u >= 1 else "stand"), cast=True)
    if st["pupils"] > 0:
        n = int(st["pupils"] * len(SEATS))
        for j, (x, z) in enumerate(SEATS[:n]):
            if j == 9:
                girl(sc, V(x, YF, z - 0.1), math.pi, T, pose="sit"); continue
            kid(sc, V(x, YF, z - 0.1), math.pi, T, j, pose="write" if st["writing"] else "sit")
    if st["run"] is not None:
        for j in range(26):
            u = st["run"] * 1.15 - (j % 7) * 0.05
            (x, z), yaw = along(run_path(j), u)
            if u >= 1: x, z = X1 + 2.5 + (j % 5) * 0.7, SZ - 2 + (j // 5) * 0.8
            kid(sc, at(x, z), yaw, T, j, walk=1.6 if u < 1 else 0.0, pose="stand")
    if nm == "myname": girl(sc, V(GIRL_SEAT[0], YF, GIRL_SEAT[1] - 0.1), math.pi, T, pose="sit")
    if st["yard"]:
        for j in range(16):
            ang = j * 0.9 + T * 0.15 * (1 if j % 2 else -1); R_ = 2.5 + (j % 4) * 1.4
            kid(sc, at(X1 + 7 + R_ * math.cos(ang), SZ + R_ * math.sin(ang)), -ang, T, j, walk=1.2)
    if st["sick"]:
        bx = xr(SZ + 30) + RW + 0.6
        for j in range(4): kid(sc, at(bx + 0.6 + j * 0.2, SZ + 26 + j * 1.6), -math.pi / 2, T, j, pose="carry" if j % 2 else "stand")
    if st["comers"] is not None:
        u = st["comers"]
        for j in range(30):
            o, z = newcomer(j, u); rr = random.Random(j)
            human(sc, on_bridge(o, z), math.pi / 2, T, k=40 + j, s=rr.uniform(0.6, 1.05) if j % 4 == 0 else rr.uniform(0.9, 1.05), walk=1.0 if u < 1 else 0.0, dress=rr.random() < 0.4, pack=True)
    if nm == "prev3":
        for j in range(30):
            o, z = newcomer(j, st["prevc"]); rr = random.Random(j)
            human(sc, on_bridge(o, z), math.pi / 2, T, k=40 + j, walk=1.0, dress=rr.random() < 0.4, pack=True)

# ------------------------------------------------------------------ state per line
ENV = {nm: (0.0, 0.0, 0.0, 0.0, 0.0) for nm in ORDER}
ENV["prev1"] = (0, 0, 0.5, 0, 0)
for nm in ("ch4", "ring", "arrive"): ENV[nm] = (0, 0, 0, 0.55, 0)
for nm in ("end2", "recap"): ENV[nm] = (0, 0, 0.35, 0, 0)
for nm in ("grow", "sick", "cta", "sub"): ENV[nm] = (0, 0, 0.5, 0, 0)
def env_at(i, lt):
    cur = ENV[ORDER[i]]
    if i == 0 or lt > 1.6: return cur
    prv = ENV[ORDER[i - 1]]; u = ease(lt / 1.6); return tuple(lerp(a, b, u) for a, b in zip(prv, cur))

def state(i, lt):
    nm = ORDER[i]; k = i
    st = dict(ghost=0.0, stakes=0.0, found=0.0, walls=0.0, roof=0.0, tower=0.0, swing=0.0, cut=0.0, desks=0.0, board=0.0, chalk=None, slates=0.0, stove=0.0, fire=0.0,
              abacus=0.0, beads=None, teacher=0.0, pupils=0.0, writing=False, run=None, yard=False, sick=False, comers=None, workers=False, rain=0.0, prevc=0.0)
    def from_(n, key, a=0.05, b=0.9, ease_=True):
        if k > IDX[n]: st[key] = 1.0
        elif k == IDX[n]: u = ramp(lt, i, a, b); st[key] = ease(u) if ease_ else u
    if nm == "idea": st["ghost"] = ramp(lt, i, 0.25, 0.55)
    if nm == "ch1": st["ghost"] = 0.6
    from_("spot", "stakes", 0.3, 0.6)
    from_("found", "found", 0.05, 0.6, False)
    if k > IDX["found"]: st["stakes"] = 0.0
    if nm == "found": st["rain"] = ramp(lt, i, 0.6, 0.7)
    from_("walls", "walls", 0.05, 0.85, False)
    from_("roof", "roof", 0.1, 0.8, False)
    from_("bell", "tower", 0.1, 0.55)
    if nm in ("found", "walls", "roof", "bell"): st["workers"] = True
    if nm == "bell": st["swing"] = 0.5 * math.sin(lt * 5) * ramp(lt, i, 0.75, 0.85)
    inside = ("ch2", "desks", "board", "slate", "stove", "ch3", "teacher", "letters", "abacus", "write", "myname")
    if nm in inside: st["cut"] = 1.0
    from_("desks", "desks", 0.25, 0.8, False)
    from_("board", "board", 0.15, 0.45)
    from_("slate", "slates", 0.55, 0.9, False)
    from_("stove", "stove", 0.2, 0.5)
    if k >= IDX["stove"]: st["fire"] = 1.0 if nm != "stove" else ramp(lt, i, 0.55, 0.7)
    if k >= IDX["teacher"]: st["teacher"] = 1.0 if nm != "teacher" else ramp(lt, i, 0.0, 0.6)
    if nm in ("teacher", "letters", "abacus", "write", "myname"): pass
    else: st["teacher"] = 0.0 if nm not in ("join1",) else 0.0
    if nm == "letters":
        u = lt; L1 = [("A", 0.3, 0.55), ("B", 0.9, 0.55), ("C", 1.5, 0.55), ("D", 2.1, 0.55), ("E", 2.7, 0.55)]
        n1 = int(clamp((lt - W_(i, 4)) / 1.6) * 5 + 0.999) if lt > W_(i, 4) else 0
        ch = L1[:n1]
        if lt > W_(i, 9): ch = ch + [("C  A  T", 0.6, 1.15)][:1] if lt > W_(i, 9) else ch
        if lt > W_(i, 13): ch = L1 + [("C + A + T = CAT", 0.25, 1.2)]
        st["chalk"] = ch
    if nm == "abacus":
        st["abacus"] = 1.0; t2 = W_(i, 6)
        st["beads"] = [int(clamp((lt - t2) / 1.5) * 2 + 0.0001), int(clamp((lt - t2 - 0.8) / 1.5) * 3 + 0.0001), 0, 0, 0] if lt < W_(i, 13) else [5, 0, 0, 0, 0]
        st["chalk"] = [("2 + 3 = 5", 0.6, 0.85)] if lt > W_(i, 9) else None
    if k > IDX["abacus"]: st["abacus"] = 1.0
    if nm in ("write", "myname"): st["chalk"] = [("A B C D E", 0.4, 0.6), ("WRITE YOUR NAME", 0.4, 1.15)]
    if nm == "teacher": st["chalk"] = None
    if nm in ("write", "myname"): st["pupils"] = 1.0; st["teacher"] = 1.0
    if nm == "write": st["writing"] = lt > W_(i, 6)
    if nm == "ring": st["swing"] = 0.55 * math.sin(lt * 5.5)
    if nm == "arrive": st["run"] = ramp(lt, i, 0.0, 1.0)
    if nm in ("sub", "grow"): st["yard"] = True
    if nm == "sick": st["sick"] = True
    if nm == "prev3": st["prevc"] = ramp(lt, i, 0.0, 1.0)
    if nm == "grow": st["comers"] = ramp(lt, i, 0.0, 0.9)
    if nm in ("teacher",): st["pupils"] = 0.0
    if nm == "ch4" or nm == "ring": st["yard"] = False
    return st

# ------------------------------------------------------------------ cameras  (target, yaw, pitch, dist);  yaw: camera sits at target + dist*(sin yaw, ., cos yaw)
SC_C = V(SX, YF + 2.0, SZ)
def cams(nm, st, lt, i):
    Vc = at(VX, VZ, 2); Bc = V(BXC, 1.5, BZ); MC = at(MKX, MKZ, 1.0); IN = V(SX, YF + 1.2, SZ - 1.0)
    d = {
        "prev1": (Vc, 0.3 + 0.03 * lt, 0.45, 150), "prev2": (MC, 0.6 + 0.03 * lt, 0.4, 70), "prev3": (on_bridge(-12, 0, 0.5), 0.55 + 0.02 * lt, 0.2, 40),
        "title": (at(30, 80, 2), 1.0 + 0.03 * lt, 0.35, 130), "join0": (at(FAM_AT[0] + 0.5, FAM_AT[1], 1.2), 1.9 + 0.02 * lt, 0.18, 12),
        "need": (at(STALL0[0], STALL0[1], 1.4), 0.25 + 0.02 * lt, 0.25, 7), "count": (at(STALL0[0], STALL0[1] + 1.0, 1.2), 0.5 + 0.02 * lt, 0.3, 6),
        "change": (at(GIRL_MK[0], GIRL_MK[1], 0.8), 1.25, 0.08, 3.3), "problem": (Vc, 0.9 + 0.03 * lt, 0.4, 120), "idea": (SC_C, 1.2 + 0.02 * lt, 0.32, 36),
        "ch1": (SC_C, 1.1, 0.35, 55), "spot": (at(36, 82, 2), 1.3 + 0.02 * lt, 0.6, 105), "found": (SC_C, 1.0 + 0.03 * lt, 0.42, 30),
        "walls": (SC_C, 1.25 + 0.03 * lt, 0.3, 28), "roof": (SC_C, 0.8 + 0.03 * lt, 0.35, 32), "bell": (V(TOWER[0], RIDGE + 0.5, TOWER[1]), 1.2 + 0.02 * lt, 0.2, 19),
        "ch2": (IN, 1.3, 0.9, 22), "desks": (IN, 1.3 + 0.02 * lt, 0.75, 13), "board": (V(SX, YF + 1.9, BOARD_Z), 0.0 + 0.02 * lt, 0.05, 6.5),
        "slate": (V(DESKS[4][0], YF + 0.8, DESKS[4][1]), 0.6, 0.6, 3.6), "stove": (V(STOVE[0], YF + 0.8, STOVE[1]), 2.0 + 0.02 * lt, 0.25, 4.5),
        "share": (SC_C, 0.7 + 0.02 * lt, 0.3, 36), "ch3": (IN, 1.3, 0.9, 22), "teacher": (V(SX + 0.5, YF + 1.6, Z0 + 2.0), 0.6 + 0.02 * lt, 0.15, 7),
        "letters": (V(SX, YF + 1.9, BOARD_Z), 0.15, 0.05, 6.0), "abacus": (V(SX + 2.0, YF + 1.5, Z0 + 0.9), 0.35, 0.05, 4.2),
        "join1": (SC_C, -0.2 + 0.02 * lt, 0.35, 40), "rules": (at(X1 + 8, SZ, 3), 1.1 + 0.02 * lt, 0.4, 40), "ch4": (SC_C, 1.0, 0.25, 40),
        "ring": (V(TOWER[0], RIDGE + 1.2, TOWER[1]), 1.3 + 0.03 * lt, 0.1, 10), "arrive": (at(40, 66, 2), 0.9 + 0.02 * lt, 0.45, 60),
        "write": (IN, 1.4 + 0.02 * lt, 0.6, 14), "myname": (V(GIRL_SEAT[0], YF + 0.8, GIRL_SEAT[1]), math.pi - 0.5, 0.62, 2.7),
        "later": (at(STALL0[0], STALL0[1] + 1.0, 1.2), 0.5 + 0.02 * lt, 0.3, 6), "right": (at(GIRL_MK[0], GIRL_MK[1], 0.8), 1.25, 0.1, 3.3),
        "end2": (SC_C, 0.9 + 0.03 * lt, 0.35, 48), "recap": (at(30, 70, 2), 0.7 + 0.02 * lt, 0.55, 170), "grow": (on_bridge(-12, 0, 0.5), 0.55 + 0.02 * lt, 0.2, 40),
        "sick": (at(xr(SZ + 28) + RW + 1, SZ + 28, 1.0), 1.2, 0.25, 9), "cta": (SC_C, 0.6, 0.3, 60), "sub": (at(X1 + 7, SZ, 1.5), 1.3 + 0.02 * lt, 0.3, 26)}
    return d.get(nm, (SC_C, 0.8, 0.3, 50))

# ------------------------------------------------------------------ overlays
def hud(c, i, lt, nm):
    if nm.startswith("ch") or nm in ("title", "end2", "cta", "sub", "prev1", "change", "myname", "right"): return
    pop = 200
    if after(i, "grow"): pop = int(lerp(200, 230, P_("grow", i, lt, 0.5, 2.0)))
    cm = 78
    if after(i, "recap"): cm = int(lerp(78, 84, P_("recap", i, lt, 0.7, 1.5)))
    rrect(c, 34, 30, 380, 140, 26, fill=hx("#0b0f1a"), lw=4, a=0.72)
    text(c, "POPULATION", 60, 68, 30, (0.8, 0.85, 0.95), anchor="l"); text(c, f"{pop}", 390, 68, 40, GOLD, font=FONT_T, anchor="r", bold=False)
    text(c, "COMFORT", 60, 120, 30, (0.8, 0.85, 0.95), anchor="l")
    rrect(c, 210, 104, 150, 30, 12, fill=hx("#2b2d42"), line=None)
    rrect(c, 210, 104, 150 * cm / 100, 30, 12, fill=lc(RED, GREEN, clamp(cm / 60)), line=None)
    text(c, f"{cm}%", 390, 120, 30, WHITE, anchor="r")
    text(c, "DAY 6", 60, 200, 34, WHITE, font=FONT_T, anchor="l", bold=False)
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
def coin2d(c, x, y, r, a=1.0, spin=0.0):
    if a <= 0: return
    sx = max(0.15, abs(math.cos(spin))); c.save(); c.translate(x, y); c.scale(sx, 1.0)
    ell(c, 0, 0, r, fill=hx("#b87333"), lw=4, a=a); ell(c, 0, 0, r * 0.8, fill=hx("#d08a4a"), line=hx("#8a5226"), lw=3, a=a)
    s = r / 60; poly(c, [(-28 * s, 12 * s), (0, -22 * s), (28 * s, 12 * s)], fill=hx("#8a5226"), line=None, a=a); rrect(c, -20 * s, 10 * s, 40 * s, 26 * s, 3, fill=hx("#8a5226"), line=None, a=a)
    c.restore()
def check_x(c, x, y, ok, a):
    if a <= 0: return
    ell(c, x, y, 40, fill=GREEN if ok else RED, lw=4, a=a); c.set_source_rgba(*WHITE, a); c.set_line_width(10); c.set_line_cap(cairo.LINE_CAP_ROUND)
    if ok: c.move_to(x - 18, y); c.line_to(x - 4, y + 15); c.line_to(x + 20, y - 15)
    else: c.move_to(x - 15, y - 15); c.line_to(x + 15, y + 15); c.move_to(x + 15, y - 15); c.line_to(x - 15, y + 15)
    c.stroke()
def slate2d(c, x, y, w, h, txt, a, T, n=None):
    if a <= 0: return
    k = pop_k(a); c.save(); c.translate(x, y); c.scale(k, k); c.rotate(-0.05)
    rrect(c, -w / 2 - 22, -h / 2 - 22, w + 44, h + 44, 18, fill=hx("#9c6b3f"), lw=5); rrect(c, -w / 2, -h / 2, w, h, 8, fill=hx("#2b3036"), line=None)
    s = txt if n is None else txt[:n]
    text(c, s, 0, 0, h * 0.32, (0.95, 0.95, 0.92), font=FONT_S)
    c.restore()

DEMO = [("Y", "Your name", "Math", (0.3, 0.55, 0.9)), ("F", "Your friend", "Drawing", (0.9, 0.45, 0.3)), ("Y", "Your name", "Reading stories", (0.35, 0.7, 0.4)), ("F", "Your friend", "Building things", (0.75, 0.4, 0.8))]
def overlays(c, T, i, lt, st, nm, Wd):
    if G.get("cover"): return
    if nm == "prev1": label(c, "PREVIOUSLY...", VW / 2, 120, 64, col=WHITE, bg=hx("#2b2d42"), pop=prog(lt, 0.1, 0.35))
    if nm == "prev2":
        term(c, "THE MARKET SQUARE", lt, W_(i, 11))
        for j in range(3): coin2d(c, VW / 2 - 120 + j * 120, 900, 50, prog(lt, W_(i, 22) + 0.15 * j, 0.3), spin=lt * 2 + j)
    if nm == "prev3": term(c, "POPULATION: 200", lt, W_(i, 6))
    if nm == "title":
        a = prog(lt, 0.1, 0.5)
        rrect(c, 0, VH / 2 - 170, VW, 340, 0, fill=(0, 0, 0), line=None, a=0.45 * a)
        title(c, "BUILD A CITY", VW / 2, VH / 2 - 50, 140, GOLD, pop=a)
        title(c, "FROM SCRATCH", VW / 2, VH / 2 + 80, 110, WHITE, pop=prog(lt, 0.4, 0.5))
        label(c, "DAY 6: THE SCHOOL", VW / 2, VH / 2 + 190, 50, col=WHITE, bg=BLUE, pop=prog(lt, 0.8, 0.4))
    if nm == "join0":
        term(c, "YOUR NAME COULD BE HERE", lt, F_(i, 0.55))
        for k_, (kk, ox, oz, s_, dr_, sh_) in enumerate(FAMILY):
            p = cam.proj(at(FAM_AT[0] + ox, FAM_AT[1] + oz, 2.4 * s_))
            if p: name_tag(c, p[0], p[1], ("YOU?", "YOUR NAME?", "YOU?")[k_], prog(lt, F_(i, 0.5) + 0.3 * k_, 0.4), bob=T + k_)
        label(c, "STAY TO THE END", VW / 2, 215, 42, col=WHITE, bg=RED, pop=prog(lt, F_(i, 0.15), 0.3))
    if nm == "need":
        if lt < W_(i, 13): term(c, "TOOLS STILL BREAK", lt, W_(i, 5), bg=hx("#2b2d42"), col=WHITE)
        else: term(c, "NOTHING WRITTEN DOWN", lt, W_(i, 15), bg=RED, col=WHITE)
        label(c, "ALL IN HIS HEAD", VW / 2, 900, 54, col=OUT, bg=CREAM, pop=prog(lt, W_(i, 22), 0.3))
    if nm == "count":
        term(c, "THEY CAN'T COUNT THE COINS", lt, W_(i, 9), bg=RED, col=WHITE)
        for j in range(4): coin2d(c, 760 + j * 130, 880, 52, prog(lt, W_(i, 11) + 0.15 * j, 0.3), spin=lt * 3 + j)
    if nm == "change":
        a = prog(lt, 0.2, 0.3); ell(c, 1250, 330, 70, fill=WHITE, lw=5, a=a); text(c, "?", 1250, 330, 100, RED, font=FONT_T, a=a, bold=False)
    if nm == "problem":
        term(c, "SHE GOT CHEATED", lt, W_(i, 0), bg=RED, col=WHITE)
        a = prog(lt, W_(i, 6), 0.4)
        if a > 0:
            rrect(c, 560, 640, 800, 280, 34, fill=hx("#0b0f1a"), lw=5, a=0.85 * a)
            for j, (w_, s_) in enumerate(((8, "READ"), (9, "WRITE"), (11, "COUNT"))):
                b = prog(lt, W_(i, w_), 0.3); x = 700 + j * 260
                text(c, s_, x, 720, 54, WHITE, font=FONT_T, a=b, bold=False); check_x(c, x, 830, False, b)
    if nm == "idea":
        term(c, "ONE PLACE TO LEARN", lt, W_(i, 4))
        label(c, "A SCHOOL", VW / 2, 900, 80, col=OUT, bg=GOLD, pop=prog(lt, W_(i, 12), 0.35))
    for k, (cn, tt) in enumerate((("ch1", "THE SCHOOLHOUSE"), ("ch2", "INSIDE THE CLASSROOM"), ("ch3", "THE LESSONS"), ("ch4", "THE FIRST DAY"))):
        if nm == cn: chapter_card(c, lt, k + 1, tt)
    if nm == "spot":
        tag3(c, "QUIET SPOT", 1400, 230, at(SX, SZ, 1.0), prog(lt, W_(i, 5), 0.4), 48)
        tag3(c, "HOUSES", 480, 230, at(VX - 20, VZ + 10, 3), prog(lt, W_(i, 8), 0.4), 44)
        tag3(c, "NOISY MARKET", 520, 860, at(MKX, MKZ, 2), prog(lt, W_(i, 14), 0.4), 44, bg=hx("#ffb4a2"))
    if nm == "found":
        tag3(c, "STONE FOUNDATION", 1400, 230, V(X0, YF - 1.0, SZ), prog(lt, W_(i, 3), 0.4), 46)
        term(c, "THE FLOOR STAYS DRY", lt, W_(i, 10), bg=BLUE, col=WHITE, y=900)
    if nm == "walls":
        tag3(c, "BRICK WALLS", 480, 230, V(X1, YF + 2.0, SZ - 6.0), prog(lt, W_(i, 4), 0.4), 46)
        tag3(c, "BIG WINDOWS", 1420, 230, V(X1, YF + 2.2, WIN_FRONT[2][0] + 0.7), prog(lt, W_(i, 8), 0.4), 46)
        term(c, "LIGHT TO READ", lt, W_(i, 13), y=900)
    if nm == "roof":
        tag3(c, "CLAY TILES", 1420, 230, V(SX + 2, YF + WH + 1.5, SZ), prog(lt, W_(i, 6), 0.4), 46)
        term(c, "ROOM FOR 30 CHILDREN", lt, W_(i, 16), bg=GREEN, col=WHITE, y=900)
    if nm == "bell":
        tag3(c, "BELL TOWER", 1420, 230, V(TOWER[0], RIDGE + 2.0, TOWER[1]), prog(lt, W_(i, 5), 0.4), 48)
    if nm == "desks": tag3(c, "BENCHES + DESKS", 1420, 230, V(DESKS[5][0], YF + 0.8, DESKS[5][1]), prog(lt, W_(i, 5), 0.4), 46)
    if nm == "board": label(c, "BLACKBOARD + CHALK", VW / 2, 140, 56, col=OUT, bg=CREAM, pop=prog(lt, W_(i, 6), 0.35))
    if nm == "slate":
        a = prog(lt, W_(i, 0), 0.3)
        if a > 0:
            label(c, "PAPER", 560, 200, 54, col=OUT, bg=CREAM, pop=a)
            for j in range(3): coin2d(c, 480 + j * 80, 320, 34, prog(lt, W_(i, 2) + 0.12 * j, 0.25), spin=lt * 3 + j)
            check_x(c, 760, 200, False, prog(lt, W_(i, 3), 0.3))
        label(c, "SLATE", 1360, 200, 54, col=WHITE, bg=hx("#2b3036"), pop=prog(lt, W_(i, 9), 0.3)); check_x(c, 1520, 200, True, prog(lt, W_(i, 14), 0.3))
    if nm == "stove": tag3(c, "STOVE", 1420, 230, V(STOVE[0], YF + 1.0, STOVE[1]), prog(lt, W_(i, 6), 0.4), 48); term(c, "WARM IN WINTER", lt, W_(i, 11), bg=hx("#fb8500"), col=WHITE, y=900)
    if nm == "share": share_btn(c, VW / 2, 860, prog(lt, W_(i, 8), 0.3), T)
    if nm == "teacher":
        tag3(c, "TEACHER", 1420, 230, V(TEACHER_AT[0], YF + 2.0, TEACHER_AT[1]), prog(lt, W_(i, 3), 0.4), 48)
    if nm == "letters": term(c, "SOUNDS GET SHAPES", lt, W_(i, 4))
    if nm == "abacus":
        tag3(c, "ABACUS", 1420, 230, V(SX + 2.6, YF + 1.5, Z0 + 0.9), prog(lt, W_(i, 5), 0.4), 48)
        term(c, "ADD + TAKE AWAY", lt, W_(i, 11), bg=GREEN, col=WHITE, y=900)
    if nm == "join1":
        label(c, "WHAT WOULD YOU LEARN?", 520, 180, 56, col=OUT, bg=GOLD, pop=prog(lt, W_(i, 10), 0.3))
        comments_panel(c, lt, W_(i, 14), T, DEMO, "YOUR NAME + FAVORITE SUBJECT")
    if nm == "rules":
        a = prog(lt, W_(i, 0), 0.4)
        if a > 0:
            label(c, "FREE FOR EVERY CHILD", VW / 2, 150, 60, col=OUT, bg=GOLD, pop=a)
            b1 = prog(lt, W_(i, 7), 0.3); b2 = prog(lt, W_(i, 13), 0.3)
            if b1 > 0:
                rrect(c, 330, 640, 560, 260, 30, fill=CREAM, lw=5, a=b1); ell(c, 440, 770, 60, fill=GOLD, lw=4, a=b1)
                text(c, "MORNING", 700, 730, 50, OUT, font=FONT_T, a=b1, bold=False); text(c, "LEARN", 700, 810, 44, BLUE, font=FONT_T, a=b1, bold=False)
            if b2 > 0:
                rrect(c, 1030, 640, 560, 260, 30, fill=CREAM, lw=5, a=b2); ell(c, 1140, 770, 60, fill=hx("#fb8500"), lw=4, a=b2)
                text(c, "AFTERNOON", 1400, 730, 50, OUT, font=FONT_T, a=b2, bold=False); text(c, "HELP AT HOME", 1400, 810, 40, GREEN, font=FONT_T, a=b2, bold=False)
    if nm == "ring":
        p = cam.proj(V(TOWER[0], RIDGE + 1.0, TOWER[1]))
        if p:
            for j in range(3):
                u = (lt * 0.9 + j / 3) % 1; c.set_source_rgba(1, 0.95, 0.6, 0.8 * (1 - u)); c.set_line_width(8)
                for sg in (-1, 1): c.arc(p[0], p[1], 120 + 260 * u, -0.5 + (math.pi if sg < 0 else 0), 0.5 + (math.pi if sg < 0 else 0)); c.stroke()
        term(c, "DING! DONG!", lt, W_(i, 1))
    if nm == "arrive": term(c, "FROM BOTH SIDES OF THE RIVER", lt, W_(i, 4))
    if nm == "write": term(c, "THEIR FIRST WORD", lt, W_(i, 10))
    if nm == "myname":
        slate2d(c, VW / 2 + 470, 470, 480, 280, "YOUR NAME?", prog(lt, 0.2, 0.4), T, n=int(clamp((lt - 0.4) / 0.9) * 10))
        label(c, "COULD BE YOUR NAME!", VW / 2 + 470, 760, 44, col=WHITE, bg=RED, pop=prog(lt, 1.2, 0.3))
    if nm == "later":
        term(c, "A FEW WEEKS LATER...", lt, 0.1, bg=hx("#2b2d42"), col=WHITE)
        for j in range(5): coin2d(c, 700 + j * 130, 880, 52, prog(lt, W_(i, 6) + 0.25 * j, 0.25), spin=lt * 2 + j)
        if lt > W_(i, 6): text(c, str(min(5, int((lt - W_(i, 6)) / 0.25) + 1)), 1420, 880, 80, GOLD, font=FONT_T, stroke=OUT, sw=10, bold=False)
    if nm == "right": check_x(c, 1250, 330, True, prog(lt, 0.3, 0.3))
    if nm == "end2": congrats(c, lt, "A SCHOOL")
    if nm == "recap":
        for j, (w_, s_) in enumerate(((10, "READ"), (11, "WRITE"), (13, "COUNT"))):
            b = prog(lt, W_(i, w_), 0.3); x = 660 + j * 300; label(c, s_, x, 300, 50, col=OUT, bg=CREAM, pop=b); check_x(c, x + 110, 300, True, b)
    if nm == "grow":
        term(c, "POPULATION: 230", lt, F_(i, 0.7))
        pts = []
        for j in range(30):
            o, z = newcomer(j, st["comers"]); p = cam.proj(on_bridge(o, z, 2.4))
            if p and 500 < p[0] < VW - 150 and 260 < p[1] < VH - 160: pts.append(p)
        pts.sort(key=lambda p: p[0]); ch = []
        for p in pts:
            if all(math.hypot(p[0] - q[0], p[1] - q[1]) > 280 for q in ch): ch.append(p)
        for k_, p in enumerate(ch[:4]): name_tag(c, p[0], p[1], ("YOUR NAME?", "YOU?")[k_ % 2], prog(lt, F_(i, 0.45) + k_ * 0.25, 0.4), bob=T + k_)
    if nm == "sick":
        term(c, "RIVER WATER MAKES THEM SICK", lt, W_(i, 7), bg=RED, col=WHITE)
        r = random.Random(2)
        for j in range(6):
            a = prog(lt, W_(i, 11) + 0.1 * j, 0.3); x = 1300 + r.uniform(-200, 300); y = 500 + r.uniform(-200, 250) + 10 * math.sin(T * 3 + j)
            ell(c, x, y, 26, fill=hx("#80b918"), lw=3, a=a)
            for q in range(6): ell(c, x + 34 * math.cos(q + T), y + 34 * math.sin(q + T), 6, fill=hx("#80b918"), line=None, a=a)
            ell(c, x - 8, y - 5, 5, fill=OUT, line=None, a=a); ell(c, x + 8, y - 5, 5, fill=OUT, line=None, a=a)
    if nm == "cta":
        cta_overlay(c, T, lt, Wd, "BLACKSMITH", "WELL", 8, 17, 14, 21, subA="iron tools", subB="clean water")
    if nm == "sub":
        pts = []
        for j in range(16):
            ang = j * 0.9 + T * 0.15 * (1 if j % 2 else -1); R_ = 2.5 + (j % 4) * 1.4
            p = cam.proj(at(X1 + 7 + R_ * math.cos(ang), SZ + R_ * math.sin(ang), 1.6))
            if p and 700 < p[0] < VW - 150 and 300 < p[1] < VH - 160: pts.append(p)
        ch = []
        for p in sorted(pts, key=lambda p: p[0]):
            if all(math.hypot(p[0] - q[0], p[1] - q[1]) > 260 for q in ch): ch.append(p)
        for k_, p in enumerate(ch[:4]): name_tag(c, p[0], p[1], ("YOUR NAME?", "YOU?")[k_ % 2], prog(lt, W_(i, 12) + k_ * 0.25, 0.4), bob=T + k_)
        like_sub(c, 330, 560, prog(lt, W_(i, 3), 0.3), prog(lt, W_(i, 4), 0.3), T)
        a = prog(lt, W_(i, 6), 0.4)
        rrect(c, VW / 2 - 470, 80, 940, 120, 36, fill=hx("#0b0f1a"), lw=5, a=0.85 * a)
        text(c, "WRITE YOUR NAME IN THE COMMENTS", VW / 2, 140, 50, GOLD, font=FONT_T, a=a, bold=False)
        label(c, "NEXT: DAY 7", VW - 230, 260, 50, col=WHITE, bg=RED, pop=prog(lt, F_(i, 0.85), 0.4))
    hud(c, i, lt, nm)
    subtitles(c, T, i, lt)

# ------------------------------------------------------------------ frame
QUICK = ("change", "myname", "right", "board", "letters", "abacus", "slate", "stove")
def school_cut(x, z): return math.hypot(x - SX, z - SZ) < 26 or (abs(x - xr(z)) < RW + 6)
def frame(c, f):
    T = f / FPS; i = line_at(T); nm = ORDER[i]; lt = T - TL[i][0]; Wd = META[i]["words"]
    st = state(i, lt); cur = cams(nm, st, lt, i); prev = None
    if i > 0:
        pi_ = i - 1; plt = TL[pi_][1] - TL[pi_][0]; prev = cams(ORDER[pi_], state(pi_, plt), plt, pi_)
        if ORDER[pi_] in QUICK or nm in QUICK: prev = None if length(V(*prev[0]) - V(*cur[0])) > 15 else prev
    t, yaw, pitch, dist = ease_cam(i, lt, cur, prev, dur=0.45 if nm in QUICK else 1.6)
    if G.get("cover"): dist /= G.get("camscale", 1.0)
    cam.orbit(t, yaw, pitch, dist)
    env = env_at(i, lt)
    sc, sun, env = world_scene(c, cam, T, env, extra_cut=lambda x, z: math.hypot(x - SX, z - SZ) < 24 or math.hypot(x - cam.p[0], z - cam.p[2]) < 16, market_crowd=14 if nm not in ("need", "count", "change", "later", "right") else 6)
    ribbon(sc, [(34, 70), (X1 + 2.0, SZ)], 2.4, DIRT)
    school(sc, st, T, night=env[0])
    people(sc, st, T, nm, i, lt)
    sc.render(c)
    sun_rays(c, cam, sun, (1 - env[0]) * (1 - env[1]) * (0.3 + 0.7 * max(env[2], env[3])), T)
    vignette(c, 0.35)
    if st["rain"] > 0:
        r = random.Random(7); c.set_line_width(2)
        for k in range(240):
            x = (r.uniform(0, 2200) - T * 300) % 2200 - 100; y = (r.uniform(0, 1080) + T * 1400 * r.uniform(0.8, 1.2)) % 1180 - 50
            c.move_to(x, y); c.line_to(x - 10, y + 34)
        c.set_source_rgba(0.75, 0.8, 0.9, 0.45 * st["rain"]); c.stroke()
    overlays(c, T, i, lt, st, nm, Wd)

if __name__ == "__main__":
    main(frame)
