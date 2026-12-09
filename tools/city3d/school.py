"""The Day 6 schoolhouse (outside, classroom, blackboard, stove, abacus). Shared by Day 6 and every later episode."""
from world import *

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


def school_done():
    """state dict of the finished school, as seen from outside in later episodes"""
    return dict(ghost=0.0, stakes=0.0, found=1.0, walls=1.0, roof=1.0, tower=1.0, swing=0.0, cut=0.0, desks=1.0, board=1.0, chalk=None, slates=1.0,
                stove=1.0, fire=0.0, abacus=1.0, beads=None)
def school_path(sc):
    ribbon(sc, [(34, 70), (X1 + 2.0, SZ)], 2.4, DIRT)
