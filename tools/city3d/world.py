"""The 'Build a City' valley: terrain, river, sky, forest, villagers, brick village, fields, mill,
stone bridge, west camp and the Day 5 market square.  World units = metres, y up."""
from engine import *

# ------------------------------------------------------------------ layout
VX, VZ = 60.0, 0.0                       # village centre
def xr(z): return -48 + 9 * math.sin(z * 0.011) + 4 * math.sin(z * 0.031)       # river centre line (x as function of z)
RW = 13.0                                # river half width
WATER_Y = -0.6
def _noise(x, z): return 0.6 * math.sin(x * 0.05 + 1.3) * math.cos(z * 0.043) + 0.35 * math.sin(x * 0.11 + z * 0.07) + 0.2 * math.cos(x * 0.21 - z * 0.17)
def hfn(x, z):
    d = abs(x - xr(z))
    if d < RW: return -1.9 * (1 - (d / RW) ** 2) + 0.0
    k = d - RW
    h = 0.42 * k ** 0.62 + 0.0009 * k * k * (1 if x > xr(z) else 1.4) + _noise(x, z) * clamp(k / 20)
    if k > 260: h += (k - 260) * 0.35
    return h
def gy(x, z): return hfn(x, z)
def at(x, z, dy=0.0): return V(x, hfn(x, z) + dy, z)

BZ = 120.0; BXC = xr(BZ); BW = 2.6; RAMP = 40.0      # bridge
MKX, MKZ = 12.0, 121.0; MHX, MHZ = 19.0, 16.0          # market
MK_X0, MK_X1, MK_Z0, MK_Z1 = MKX - MHX, MKX + MHX, MKZ - MHZ, MKZ + MHZ
SCH = (22.0, 64.0)                                      # school site (Day 6)
CAMP = [(-104, 108, 0.4), (-114, 124, 1.2), (-100, 138, 2.6), (-116, 146, 2.0), (-94, 152, 3.4), (-122, 108, 0.9)]
CAMPFIRE = (-106, 128)
FIELDS = (92.0, 150.0, -45.0, 40.0)
MILL = (xr(-30) + RW + 3, -30.0)

STONE = (0.7, 0.66, 0.58); WOOD = (0.55, 0.4, 0.25); WOOD_D = (0.42, 0.3, 0.19); TILE = (0.7, 0.32, 0.22)
BRICK = (0.72, 0.36, 0.26); PLASTER = (0.93, 0.88, 0.78); THATCH = (0.78, 0.66, 0.38); PAVE = (0.74, 0.7, 0.62)
GRASS = (0.42, 0.62, 0.3); GRASS2 = (0.5, 0.68, 0.32); DIRT = (0.66, 0.55, 0.4); SAND = (0.8, 0.74, 0.58)
brick_tex = grid_tex(6, 10, a=0.22, stagger=True); tile_tex = grid_tex(10, 7, a=0.28, stagger=True); plank_tex = grid_tex(1, 6, a=0.25, vlines=False)
pave_tex = grid_tex(4, 4, a=0.18, stagger=True); stone_tex = grid_tex(3, 4, a=0.25, stagger=True)

# paths (polylines of (x,z)) drawn as dirt ribbons
PATHS = [[(VX - 18, VZ + 8), (44, 40), (34, 70), (24, 98), (MK_X0 + 14, MK_Z0)],          # village -> market
         [(MK_X0, MKZ), (BXC + RAMP, BZ)],                                              # market -> bridge
         [(BXC - RAMP, BZ), (-80, 124), (CAMPFIRE[0] + 6, CAMPFIRE[1])],                 # bridge -> west camp
         [(VX + 18, VZ), (FIELDS[0], 0)], [(VX - 20, VZ - 6), (MILL[0] + 4, MILL[1])]]

def seg_dist(px, pz, a, b):
    ax, az = a; bx, bz = b; dx, dz = bx - ax, bz - az; L = dx * dx + dz * dz
    t = clamp(((px - ax) * dx + (pz - az) * dz) / L) if L > 0 else 0
    return math.hypot(px - ax - dx * t, pz - az - dz * t)
def near_path(x, z, w=3.0):
    for P in PATHS:
        for a, b in zip(P, P[1:]):
            if seg_dist(x, z, a, b) < w: return True
    return False

# ------------------------------------------------------------------ sky / far
def sky(c, cam, top, mid, hor, sun_dir=None, sun_col=(1, 0.95, 0.8)):
    # horizon height on screen for the current pitch
    pc = cam.to_cam(cam.p + V(cam.fw[0], 0, cam.fw[2]) * 1000)
    hy = cam.proj_c(pc)[1] if pc[2] > 1 else -2000
    g = cairo.LinearGradient(0, hy - 900, 0, hy + 40)
    g.add_color_stop_rgb(0, *top); g.add_color_stop_rgb(0.65, *mid); g.add_color_stop_rgb(1, *hor)
    c.set_source(g); c.paint()
    if sun_dir:
        p = cam.proj(cam.p + norm(V(*sun_dir)) * 900)
        if p: glow(c, p[0], p[1], 260, sun_col, 0.55); ell(c, p[0], p[1], 38, fill=lc(sun_col, WHITE, 0.6), line=None, a=0.9)
    return hy
_MT = None
def mountains(c, cam, fogc, night=0.0):
    global _MT
    if _MT is None:
        r = random.Random(4); _MT = []
        for layer, (R, hmin, hmax, n) in enumerate(((900, 60, 170, 70), (700, 30, 90, 90))):
            pts = []
            for i in range(n + 1):
                a = TAU * i / n; h = r.uniform(hmin, hmax) * (0.6 + 0.4 * math.sin(a * 3 + layer))
                pts.append((a, R, h))
            _MT.append(pts)
    cols = [lc((0.55, 0.62, 0.72), fogc, 0.45), lc((0.42, 0.52, 0.48), fogc, 0.3)]
    for layer, pts in enumerate(_MT):
        S = []
        for a, R, h in pts:
            P = V(cam.p[0] + R * math.cos(a), h, cam.p[2] + R * math.sin(a)); pc = cam.to_cam(P)
            S.append(cam.proj_c(pc) if pc[2] > 5 else None)
        col = lc(cols[layer], (0.05, 0.07, 0.15), night * 0.8)
        run = []
        for s in S + [None]:
            if s is not None and -400 < s[0] < VW + 400: run.append(s)
            else:
                if len(run) > 1:
                    poly(c, run + [(run[-1][0], VH + 400), (run[0][0], VH + 400)], fill=col, line=None)
                run = []
def clouds(c, cam, T, n=10, a=0.85, dark=0.0):
    r = random.Random(31)
    for k in range(n):
        ang = r.uniform(0, TAU); R = r.uniform(500, 800); h = r.uniform(140, 260)
        P = V(R * math.cos(ang) + T * 2.0, h, R * math.sin(ang)); p = cam.proj(P)
        if not p: continue
        s = p[2] * r.uniform(40, 70)
        col = lc(WHITE, (0.55, 0.58, 0.65), dark)
        for j in range(5):
            ell(c, p[0] + (j - 2) * s * 0.55, p[1] - abs(j - 2) * -s * 0.08 - (s * 0.25 if j == 2 else 0), s * (0.55 if j in (1, 2, 3) else 0.4), s * 0.32, fill=col, line=None, a=a * 0.9)

# ------------------------------------------------------------------ terrain / river
def ground_col(x, z, y):
    d = abs(x - xr(z)) - RW
    if d < 2.5: return SAND
    base = lc(GRASS, GRASS2, 0.5 + 0.5 * math.sin(x * 0.07) * math.cos(z * 0.05))
    if y > 30: base = lc(base, (0.45, 0.5, 0.42), clamp((y - 30) / 30))
    return base
_TER = {}
def terrain(sc, cam, colmul=None, ext=520, cell=16.0):
    key = (ext, cell)
    if key not in _TER:
        F = []; n = int(2 * ext / cell)
        xs = [-ext + VX + cell * i for i in range(n + 1)]; zs = [-ext + 60 + cell * j for j in range(n + 1)]
        H = [[hfn(x, z) for z in zs] for x in xs]
        for i in range(n):
            for j in range(n):
                a = V(xs[i], H[i][j], zs[j]); b = V(xs[i + 1], H[i + 1][j], zs[j]); cc = V(xs[i + 1], H[i + 1][j + 1], zs[j + 1]); d = V(xs[i], H[i][j + 1], zs[j + 1])
                ctr = (a + cc) * 0.5
                F.append(Face([a, d, cc, b], jitter(ground_col(ctr[0], ctr[2], ctr[1]), i * 131 + j, 0.012), outline=False))
        _TER[key] = F
    F = _TER[key]
    if colmul:
        F = [Face(f.V, colmul(f.col), outline=False) for f in F]
    sc.ground(F)
    # fine strip along the river banks so the water edge is smooth
def river(sc, T, cam, night=0.0, z0=-500, z1=600):
    F = []; step = 10
    col = lc((0.25, 0.55, 0.78), (0.05, 0.08, 0.18), night * 0.7)
    for z in range(z0, z1, step):
        a, b = xr(z), xr(z + step)
        F.append(Face([V(a - RW + 0.6, WATER_Y, z), V(b - RW + 0.6, WATER_Y, z + step), V(b + RW - 0.6, WATER_Y, z + step), V(a + RW - 0.6, WATER_Y, z)], jitter(col, z, 0.02), outline=False, bias=-0.5, spec=1.5))
    sc.ground(F)
    r = random.Random(5)
    for k in range(60):                           # sparkles / flow streaks
        z = (r.uniform(z0 * 0.3, z1 * 0.4) - T * 3.0 * r.uniform(0.7, 1.3)); zz = (z - z0 * 0.3) % ((z1 - z0) * 0.35) + z0 * 0.3
        x = xr(zz) + r.uniform(-RW + 2, RW - 2)
        sc.sprite(V(x, WATER_Y + 0.02, zz), lambda c_, sx, sy, s: ell(c_, sx, sy, max(3, 1.2 * s), max(1, 0.12 * s), fill=(0.8, 0.92, 1.0), line=None, a=0.55), bias=-0.2)
def ribbon(sc, pts, w, col, dy=0.06, bias=6.0, step=3.0):
    F = []
    for (ax, az), (bx, bz) in zip(pts, pts[1:]):
        L = math.hypot(bx - ax, bz - az); n = max(1, int(L / step)); nx, nz = -(bz - az) / L * w / 2, (bx - ax) / L * w / 2
        for i in range(n):
            x0, z0 = ax + (bx - ax) * i / n, az + (bz - az) * i / n; x1, z1 = ax + (bx - ax) * (i + 1) / n, az + (bz - az) * (i + 1) / n
            F.append(Face([at(x0 - nx, z0 - nz, dy), at(x0 + nx, z0 + nz, dy), at(x1 + nx, z1 + nz, dy), at(x1 - nx, z1 - nz, dy)], jitter(col, int(x0 * 3 + z0), 0.02), outline=False, bias=bias))
    sc.ground(F)
def paths(sc, colmul=None):
    for P in PATHS: ribbon(sc, P, 3.0, colmul(DIRT) if colmul else DIRT)

# ------------------------------------------------------------------ trees
def blocked(x, z, extra=None):
    if abs(x - xr(z)) < RW + 4: return True
    if math.hypot(x - VX, z - VZ) < 40: return True
    if FIELDS[0] - 4 < x < FIELDS[1] + 4 and FIELDS[2] - 4 < z < FIELDS[3] + 4: return True
    if MK_X0 - 12 < x < MK_X1 + 12 and MK_Z0 - 12 < z < MK_Z1 + 12: return True
    if abs(z - BZ) < 14 and abs(x - BXC) < RAMP + 10: return True
    if math.hypot(x - SCH[0], z - SCH[1]) < 26: return True
    if any(math.hypot(x - cx, z - cz) < 10 for cx, cz, _ in CAMP) or math.hypot(x - CAMPFIRE[0], z - CAMPFIRE[1]) < 8: return True
    if math.hypot(x - MILL[0], z - MILL[1]) < 14: return True
    if near_path(x, z, 4.5): return True
    if extra and extra(x, z): return True
    return False
_TREES = None
def trees_list():
    global _TREES
    if _TREES is None:
        r = random.Random(17); _TREES = []
        for k in range(2600):
            x = r.uniform(-420, 520); z = r.uniform(-400, 520)
            d = min(math.hypot(x - VX, z - VZ), math.hypot(x - MKX, z - MKZ), math.hypot(x - SCH[0], z - SCH[1]))
            if r.random() > clamp((d - 30) / 120) * 0.9 + 0.08: continue
            if blocked(x, z): continue
            _TREES.append((x, z, r.uniform(0.8, 1.35), k, "pine" if r.random() < 0.45 else "oak"))
    return _TREES
LEAF = [(0.25, 0.5, 0.25), (0.3, 0.56, 0.24), (0.22, 0.45, 0.28), (0.36, 0.6, 0.26)]
def tree3d(sc, x, z, s, k, kind, night=0.0, shadow=True):
    y = hfn(x, z); col = LEAF[k % 4]
    F = cyl(x, y, z, 0.28 * s, 2.2 * s, WOOD_D, n=6, caps=False)
    if kind == "pine":
        for j in range(3): F += cone(x, y + (1.6 + j * 1.7) * s, z, (2.4 - j * 0.6) * s, 2.6 * s, jitter(col, k + j, 0.03), n=8)
    else:
        F += sphere(x, y + 3.8 * s, z, 2.3 * s, col, nu=8, nv=5, sy=0.9)
        F += sphere(x + 1.1 * s, y + 3.2 * s, z + 0.6 * s, 1.5 * s, jitter(col, k, 0.04), nu=7, nv=4)
    sc.faces(F)
    if shadow: sc.cast(F[:6] + F[-10:], y)
def tree_sprite(sc, x, z, s, k, kind):
    y = hfn(x, z); col = LEAF[k % 4]
    def fn(c_, sx, sy, sp, s=s, col=col, kind=kind):
        h = 7.5 * s * sp; w = 2.6 * s * sp
        if h < 2: return
        c_.set_source_rgb(*WOOD_D); c_.rectangle(sx - w * 0.08, sy - h * 0.3, w * 0.16, h * 0.3); c_.fill()
        if kind == "pine": poly(c_, [(sx - w, sy - h * 0.22), (sx, sy - h), (sx + w, sy - h * 0.22)], fill=col, line=None)
        else: ell(c_, sx, sy - h * 0.6, w * 0.95, h * 0.38, fill=col, line=None)
    sc.sprite(V(x, y, z), fn)
def forest(sc, cam, near=110, far=420, cut=None):
    for (x, z, s, k, kind) in trees_list():
        dx, dz = x - cam.p[0], z - cam.p[2]; d = math.hypot(dx, dz)
        if d > far or d < 5 + 3 * s: continue
        if (dx * cam.fw[0] + dz * cam.fw[2]) < -10: continue
        if cut and cut(x, z): continue
        if d < near: tree3d(sc, x, z, s, k, kind, shadow=d < 80)
        else: tree_sprite(sc, x, z, s, k, kind)

# ------------------------------------------------------------------ people
SHIRTS = [(0.25, 0.42, 0.72), (0.75, 0.3, 0.28), (0.32, 0.6, 0.38), (0.85, 0.7, 0.3), (0.55, 0.35, 0.6), (0.3, 0.55, 0.6), (0.82, 0.5, 0.25)]
SKINS = [(0.96, 0.8, 0.66), (0.86, 0.65, 0.48), (0.6, 0.42, 0.3), (0.42, 0.28, 0.2), (0.92, 0.74, 0.6)]
HAIRS = [(0.2, 0.14, 0.1), (0.45, 0.3, 0.15), (0.1, 0.08, 0.08), (0.75, 0.6, 0.3), (0.35, 0.22, 0.12)]
def _pbox(C, yaw, x0, y0, z0, x1, y1, z1, col, **kw):
    return rot_faces(box(C[0] + x0, C[1] + y0, C[2] + z0, C[0] + x1, C[1] + y1, C[2] + z1, col, **kw), C, yaw)
def human(sc, P, yaw, T, k=0, s=1.0, walk=0.0, shirt=None, pants=(0.35, 0.3, 0.25), skin=None, hair=None, pose="stand",
          dress=False, cast=False, carry=False, pack=False, night=0.0, hold=None):
    cam = sc.cam; d = length(P - cam.p)
    shirt = shirt or SHIRTS[k % len(SHIRTS)]; skin = skin or SKINS[k % len(SKINS)]; hair = hair or HAIRS[(k // 2) % len(HAIRS)]
    if d > 70 * s:
        def fn(c_, sx, sy, sp, sh=shirt, sk=skin):
            h = 1.75 * s * sp
            if h < 1.5: return
            c_.set_source_rgb(*sh); c_.rectangle(sx - h * 0.12, sy - h * 0.78, h * 0.24, h * 0.45); c_.fill()
            c_.set_source_rgb(*pants); c_.rectangle(sx - h * 0.1, sy - h * 0.35, h * 0.2, h * 0.35); c_.fill()
            ell(c_, sx, sy - h * 0.88, h * 0.1, fill=sk, line=None)
        sc.sprite(P, fn); return
    r = random.Random(k); ph = T * 7 * (0.9 + 0.2 * r.random()) + k
    sw = math.sin(ph) * 0.5 * walk
    C = V(P[0], P[1], P[2]); S = s
    F = []
    def B(x0, y0, z0, x1, y1, z1, col, rx=0.0, pivot_y=None, cx=0.0):
        Fb = box(x0 * S, y0 * S, z0 * S, x1 * S, y1 * S, z1 * S, col)
        if rx:
            py = (pivot_y or y1) * S
            Fb = xform(Fb, lambda p: V(p[0], py + (p[1] - py) * math.cos(rx) - p[2] * math.sin(rx), (p[1] - py) * math.sin(rx) + p[2] * math.cos(rx)))
        return Fb
    bob = abs(math.sin(ph)) * 0.04 * walk
    if pose == "sit":
        F += B(-0.17, 0.0, 0.0, -0.02, 0.45, 0.45, pants) + B(0.02, 0.0, 0.0, 0.17, 0.45, 0.45, pants)
        base = 0.45
    else:
        F += B(-0.17, 0, -0.08, -0.02, 0.85, 0.08, pants, rx=sw, pivot_y=0.85) + B(0.02, 0, -0.08, 0.17, 0.85, 0.08, pants, rx=-sw, pivot_y=0.85)
        base = 0.85
    if dress: F += B(-0.24, base - 0.35 if pose != "sit" else 0.2, -0.16, 0.24, base + 0.2, 0.16, shirt)
    F += B(-0.21, base, -0.11, 0.21, base + 0.62, 0.11, shirt)
    arm = {"stand": (sw * 0.8, -sw * 0.8), "wave": (0.3, -2.7 + 0.35 * math.sin(T * 9)), "carry": (-1.3, -1.3), "chop": (-2.2 + 1.2 * abs(math.sin(T * 4)), -2.2 + 1.2 * abs(math.sin(T * 4))),
           "sit": (-0.6, -0.6), "write": (-1.0, -0.4), "point": (0.0, -1.6), "cheer": (-2.8, -2.8)}.get(pose, (0, 0))
    F += B(-0.31, base + 0.02, -0.07, -0.21, base + 0.6, 0.07, shirt, rx=arm[0], pivot_y=base + 0.58)
    F += B(0.21, base + 0.02, -0.07, 0.31, base + 0.6, 0.07, shirt, rx=arm[1], pivot_y=base + 0.58)
    hy = base + 0.64
    F += B(-0.13, hy, -0.12, 0.13, hy + 0.3, 0.12, skin)
    F += B(-0.145, hy + 0.2, -0.135, 0.145, hy + 0.36, 0.135, hair)
    if dress: F += B(-0.145, hy - 0.05, -0.15, 0.145, hy + 0.22, -0.11, hair)     # long hair at the back
    if pack: F += B(-0.16, base + 0.15, -0.26, 0.16, base + 0.55, -0.11, (0.5, 0.36, 0.22))
    if carry: F += B(-0.2, base + 0.25, 0.14, 0.2, base + 0.55, 0.42, (0.62, 0.46, 0.28))
    if hold == "slate": F += B(-0.18, base + 0.25, 0.16, 0.18, base + 0.27, 0.42, (0.2, 0.22, 0.24))
    # face: two eyes as tiny dark boxes on the +z side
    F += B(-0.07, hy + 0.15, 0.12, -0.03, hy + 0.2, 0.125, (0.1, 0.08, 0.08)) + B(0.03, hy + 0.15, 0.12, 0.07, hy + 0.2, 0.125, (0.1, 0.08, 0.08))
    F = xform(F, lambda p: rotY(V(p[0] + C[0], p[1] + C[1] + bob, p[2] + C[2]), C, yaw))
    for f in F: f.outline = d < 25
    sc.faces(F)
    if cast: sc.cast(F[:12], P[1])

def name_tag(c, x, y, s, a, bob=0.0):
    if a <= 0: return
    k = pop_k(a); y = y - 18 * math.sin(bob * 2.2) * 0.3
    c.save(); c.translate(x, y - 40); c.scale(k, k)
    w = text_w(c, s, 30, FONT_T) + 34
    rrect(c, -w / 2, -26, w, 52, 18, fill=CREAM, lw=4); poly(c, [(-10, 24), (10, 24), (0, 40)], fill=CREAM, lw=4)
    rrect(c, -w / 2 + 4, 20, w - 8, 6, 3, fill=CREAM, line=None)
    text(c, s, 0, 2, 30, OUT, font=FONT_T, bold=False); c.restore()

# ------------------------------------------------------------------ buildings
def brick_house(sc, C, yaw, T, k=0, w=7.0, d=5.5, h=3.2, smoke=True, night=0.0, cast=True):
    x, y, z = C; r = random.Random(k)
    F = box(x - w / 2, y - 0.6, z - d / 2, x + w / 2, y + 0.25, z + d / 2, STONE, tex={"f": stone_tex, "k": stone_tex, "l": stone_tex, "r": stone_tex})
    wall = jitter(BRICK, k, 0.04)
    F += box(x - w / 2 + 0.15, y + 0.25, z - d / 2 + 0.15, x + w / 2 - 0.15, y + h, z + d / 2 - 0.15, wall, sides="fklr", tex={s_: brick_tex for s_ in "fklr"})
    F += gable(x - w / 2 + 0.15, x + w / 2 - 0.15, z - d / 2 + 0.15, z + d / 2 - 0.15, y + h, y + h + 2.3, jitter(TILE, k, 0.04), wall=wall, tex=tile_tex, over=0.45)
    # door + windows on the front (+z)
    zf = z + d / 2 - 0.13
    F.append(Face([V(x - 0.5, y + 0.25, zf), V(x + 0.5, y + 0.25, zf), V(x + 0.5, y + 2.2, zf), V(x - 0.5, y + 2.2, zf)], WOOD_D, bias=0.05))
    lit = (1.0, 0.82, 0.45) if night > 0.4 else (0.35, 0.45, 0.55)
    for sx in (-2.2, 2.2):
        F.append(Face([V(x + sx - 0.5, y + 1.2, zf), V(x + sx + 0.5, y + 1.2, zf), V(x + sx + 0.5, y + 2.1, zf), V(x + sx - 0.5, y + 2.1, zf)], lit, emis=night, bias=0.05, outline=False))
    cx = x + w / 2 - 1.4
    F += box(cx - 0.35, y + h + 0.6, z - 0.35, cx + 0.35, y + h + 3.0, z + 0.35, wall, tex={s_: brick_tex for s_ in "fklr"})
    F = rot_faces(F, C, yaw); sc.faces(F)
    if cast: sc.cast(F[6:16], y)
    if smoke:
        top = rotY(V(cx, y + h + 3.2, z), C, yaw)
        for j in range(5):
            u = (T * 0.25 + j / 5 + k * 0.13) % 1
            sc.sprite(top + V(u * 1.5, u * 6, u * 0.8), lambda c_, sx, sy, s, u=u: ell(c_, sx, sy, max(2, (0.4 + 1.2 * u) * s), fill=(0.85, 0.85, 0.88), line=None, a=0.45 * (1 - u)), bias=1)
def hut(sc, C, yaw, k=0, s=1.0):
    x, y, z = C; F = cyl(x, y, z, 2.4 * s, 1.9 * s, jitter(WOOD, k, 0.04), n=10, caps=False) + cone(x, y + 1.9 * s, z, 3.0 * s, 2.6 * s, jitter(THATCH, k, 0.04), n=10)
    F.append(Face([V(x - 0.5 * s, y, z + 2.42 * s), V(x + 0.5 * s, y, z + 2.42 * s), V(x + 0.5 * s, y + 1.5 * s, z + 2.42 * s), V(x - 0.5 * s, y + 1.5 * s, z + 2.42 * s)], WOOD_D, bias=0.05))
    F = rot_faces(F, C, yaw); sc.faces(F); sc.cast(F[:10], y)

VILLAGE = []
def _village_layout():
    r = random.Random(3)
    for j in range(14):
        a = j / 14 * TAU + 0.2; R = 22 + (j % 3) * 4.5
        x, z = VX + R * math.cos(a), VZ + R * math.sin(a)
        if abs(math.atan2(z - VZ, x - VX) - math.atan2(40 - VZ, 44 - VX)) < 0.18: continue   # keep the road free
        VILLAGE.append((x, z, math.atan2(VX - x, VZ - z), j))
    for j in range(6):
        a = j / 6 * TAU + 0.5; R = 40
        VILLAGE.append((VX + R * math.cos(a), VZ + R * math.sin(a), math.atan2(-math.cos(a), -math.sin(a)), 20 + j))
_village_layout()
def village(sc, T, night=0.0, cam=None):
    for (x, z, yaw, k) in VILLAGE:
        if cam is not None:
            dx, dz = x - cam.p[0], z - cam.p[2]
            if dx * cam.fw[0] + dz * cam.fw[2] < -12 or math.hypot(dx, dz) > 420: continue
        brick_house(sc, at(x, z), yaw, T, k=k, night=night)
    # village green with the old campfire / oven
    C = at(VX, VZ); sc.faces(cyl(C[0], C[1], C[2], 1.6, 0.4, STONE, n=10))
    sc.faces(box(VX + 6, C[1], VZ - 2, VX + 9, C[1] + 1.6, VZ + 1, STONE) + cyl(VX + 7.5, C[1] + 1.6, VZ - 0.5, 1.4, 0.9, (0.75, 0.6, 0.45), n=8, r2=0.4))
def fields(sc, T, colmul=None):
    x0, x1, z0, z1 = FIELDS; F = []
    for i in range(6):
        for j in range(3):
            xa = lerp(x0, x1, i / 6) + 0.6; xb = lerp(x0, x1, (i + 1) / 6) - 0.6; za = lerp(z0, z1, j / 3) + 0.6; zb = lerp(z0, z1, (j + 1) / 3) - 0.6
            col = [(0.86, 0.74, 0.35), (0.55, 0.7, 0.3), (0.62, 0.48, 0.32), (0.8, 0.68, 0.32)][(i * 3 + j) % 4]
            if colmul: col = colmul(col)
            F.append(Face([at(xa, za, 0.05), at(xa, zb, 0.05), at(xb, zb, 0.05), at(xb, za, 0.05)], col, outline=False, bias=5, tex=grid_tex(1, 10, a=0.18, vlines=False)))
    sc.ground(F)
def watermill(sc, T):
    x, z = MILL; C = at(x, z)
    F = box(x - 3, C[1] - 1, z - 3, x + 3, C[1] + 3.5, z + 3, PLASTER, tex={"f": grid_tex(3, 3, a=0.3), "k": grid_tex(3, 3, a=0.3)})
    F += gable(x - 3, x + 3, z - 3, z + 3, C[1] + 3.5, C[1] + 6, THATCH, wall=PLASTER)
    sc.faces(F); sc.cast(F, C[1])
    wx = x - 3.6; a0 = T * 0.9
    for k in range(8):
        a = a0 + k * TAU / 8
        sc.faces(box(wx - 0.25, C[1] + 1 + 2.6 * math.sin(a) - 0.12, z + 2.6 * math.cos(a) - 0.5, wx + 0.25, C[1] + 1 + 2.6 * math.sin(a) + 0.12, z + 2.6 * math.cos(a) + 0.5, WOOD))
    sc.faces(cyl(wx - 0.3, C[1] + 1, z, 2.7, 0.6, WOOD_D, n=16, axis="x", caps=False))
def west_camp(sc, T):
    for (x, z, yaw) in CAMP: hut(sc, at(x, z), yaw, k=int(x))
    C = at(*CAMPFIRE); sc.faces(cyl(C[0], C[1], C[2], 1.0, 0.25, STONE, n=8))
    for j in range(3):
        u = (T * 0.4 + j / 3) % 1; sc.sprite(C + V(0, 0.4 + u * 4, 0), lambda c_, sx, sy, s, u=u: ell(c_, sx, sy, max(2, (0.3 + u) * s), fill=(0.8, 0.8, 0.82), line=None, a=0.4 * (1 - u)))

# ------------------------------------------------------------------ stone bridge (Day 4)
PIERS = (-6.5, 6.5); DY = 3.6
def deck_y(o):
    if abs(o) <= 15: return DY
    return lerp(DY, hfn(BXC + o * (1 if o > 0 else 1), BZ) + 0.15, clamp((abs(o) - 15) / (RAMP - 15)))
def on_bridge(o, z=0.0, dy=0.0): return V(BXC + o, deck_y(o) + dy, BZ + z) if abs(o) <= RAMP else at(BXC + o, BZ + z, dy)
def stone_bridge(sc, T):
    F = []; col = STONE
    # piers + arches: 3 arches (spans between -15..-6.5, -6.5..6.5, 6.5..15)
    spans = [(-15, -6.5), (-6.5, 6.5), (6.5, 15)]
    for o in PIERS: F += box(BXC + o - 1.2, -2.0, BZ - BW - 0.3, BXC + o + 1.2, DY - 1.3, BZ + BW + 0.3, jitter(col, int(o), 0.03), tex={"f": stone_tex, "k": stone_tex})
    for (a, b) in spans:
        m, r = (a + b) / 2, (b - a) / 2; n = 9
        for i in range(n):
            t0, t1 = math.pi * i / n, math.pi * (i + 1) / n
            xa, xb = m - r * math.cos(t0), m - r * math.cos(t1)
            ya, yb = (DY - 1.3) - (r * 0.55) + r * 0.55 * math.sin(t0) + 0.0, (DY - 1.3) - (r * 0.55) + r * 0.55 * math.sin(t1)
            for zz, sgn in ((BZ + BW + 0.3, 1), (BZ - BW - 0.3, -1)):
                pts = [V(BXC + xa, ya, zz), V(BXC + xb, yb, zz), V(BXC + xb, DY, zz), V(BXC + xa, DY, zz)]
                F.append(Face(pts if sgn > 0 else pts[::-1], jitter(col, i + int(a), 0.03)))
            F.append(Face([V(BXC + xa, ya, BZ - BW - 0.3), V(BXC + xb, yb, BZ - BW - 0.3), V(BXC + xb, yb, BZ + BW + 0.3), V(BXC + xa, ya, BZ + BW + 0.3)], lc(col, (0.3, 0.3, 0.3), 0.3), double=True))
    # deck + ramps + parapets
    os_ = [-RAMP + 4 * i for i in range(21)]
    for oa, ob in zip(os_, os_[1:]):
        ya, yb = deck_y(oa), deck_y(ob)
        F.append(Face([V(BXC + oa, ya, BZ - BW), V(BXC + oa, ya, BZ + BW), V(BXC + ob, yb, BZ + BW), V(BXC + ob, yb, BZ - BW)], PAVE, tex=pave_tex))
        for zz in (BZ - BW - 0.3, BZ + BW + 0.3):
            F += hexa([V(BXC + oa, ya - 0.2, zz - 0.25), V(BXC + ob, yb - 0.2, zz - 0.25), V(BXC + ob, yb - 0.2, zz + 0.25), V(BXC + oa, ya - 0.2, zz + 0.25)],
                      [V(BXC + oa, ya + 0.9, zz - 0.25), V(BXC + ob, yb + 0.9, zz - 0.25), V(BXC + ob, yb + 0.9, zz + 0.25), V(BXC + oa, ya + 0.9, zz + 0.25)], jitter(col, int(oa), 0.03))
            if abs(oa) < 15:
                F.append(Face([V(BXC + oa, ya - 0.2, zz), V(BXC + ob, yb - 0.2, zz), V(BXC + ob, DY - 1.3, zz), V(BXC + oa, DY - 1.3, zz)][::(1 if zz > BZ else -1)], col, tex=stone_tex))
    sc.faces(F); sc.cast(F[:12], WATER_Y)
    # plaque at the east end: "NAME THIS BRIDGE?" (no names yet)
    x, z = BXC + RAMP + 1.6, BZ + BW + 1.6; y = hfn(x, z)
    sc.faces(box(x - 0.45, y, z - 0.2, x + 0.45, y + 1.2, z + 0.2, STONE, tex={"f": stone_tex}))
PLAQUE = (BXC + RAMP + 1.6, BZ + BW + 1.6)

# ------------------------------------------------------------------ market square (Day 5)
CLOTHS = [(0.86, 0.27, 0.3), (0.95, 0.78, 0.25), (0.2, 0.5, 0.82), (0.3, 0.65, 0.4), (0.8, 0.45, 0.75)]
ROWZ = (MKZ - 9.0, MKZ + 9.0)
STALLS = [(MKX - 15 + j * 5.6, ROWZ[r], r, r * 5 + j) for r in (0, 1) for j in range(5)]
KINDS = ["fish", "bread", "veg", "bowls", "grain", "bricks", "veg", "fish", "honey", "tools"]
HALL = (24.5, 31.0, MKZ - 11.0, MKZ + 11.0)
FLAGP = (MKX + 16.5, MKZ - 14.0)
def mk_y(x, z): return hfn(x, z) + 0.08
def market_ground(sc):
    nu, nv = 12, 10; F = []
    for i in range(nu):
        for j in range(nv):
            x0 = lerp(MK_X0, MK_X1, i / nu); x1 = lerp(MK_X0, MK_X1, (i + 1) / nu); z0 = lerp(MK_Z0, MK_Z1, j / nv); z1 = lerp(MK_Z0, MK_Z1, (j + 1) / nv)
            F.append(Face([V(x0, mk_y(x0, z0), z0), V(x0, mk_y(x0, z1), z1), V(x1, mk_y(x1, z1), z1), V(x1, mk_y(x1, z0), z0)], jitter(PAVE, i * 13 + j, 0.04), tex=pave_tex, outline=False, bias=40))
    sc.ground(F)
    edge = [(MK_X0 - 0.6, MK_Z1 + 0.6), (MK_X1 + 0.6, MK_Z1 + 0.6), (MK_X1 + 0.6, MK_Z0 - 0.6), (MK_X0 - 0.6, MK_Z0 - 0.6), (MK_X0 - 0.6, MK_Z1 + 0.6)]
    pts = []
    for (xa, za), (xb, zb) in zip(edge, edge[1:]):
        for u in [i / 8 for i in range(8)]: pts.append(V(lerp(xa, xb, u), mk_y(lerp(xa, xb, u), lerp(za, zb, u)) + 0.04, lerp(za, zb, u)))
    G_ = []
    for p, q in zip(pts, pts[1:]):
        dx, dz = q[0] - p[0], q[2] - p[2]; L = math.hypot(dx, dz) or 1; nx, nz = -dz / L * 0.35, dx / L * 0.35
        G_.append(Face([V(p[0] - nx, p[1] + 0.02, p[2] - nz), V(p[0] + nx, p[1] + 0.02, p[2] + nz), V(q[0] + nx, q[1] + 0.02, q[2] + nz), V(q[0] - nx, q[1] + 0.02, q[2] - nz)], (0.45, 0.45, 0.48), outline=False, bias=42, double=True))
    sc.ground(G_)
def _goods(sc, C, kind, k):
    x, y, z = C
    for j in range(5):
        px = x - 1.3 + j * 0.65; pz = z + 0.1 * (j % 2)
        if kind == "fish": sc.faces(box(px - 0.25, y, pz - 0.1, px + 0.25, y + 0.12, pz + 0.1, (0.72, 0.76, 0.8), spec=1.0))
        elif kind == "bread": sc.faces(sphere(px, y + 0.1, pz, 0.24, (0.85, 0.62, 0.32), nu=6, nv=3, sy=0.6))
        elif kind == "veg": sc.faces(sphere(px, y + 0.15, pz, 0.18, ((0.95, 0.55, 0.15), (0.35, 0.65, 0.25), (0.85, 0.2, 0.2))[j % 3], nu=6, nv=3))
        elif kind == "bowls": sc.faces(cyl(px, y, pz, 0.24, 0.16, (0.75, 0.45, 0.28), n=8, r2=0.14))
        elif kind == "grain": sc.faces(cyl(px, y, pz, 0.26, 0.45, (0.88, 0.8, 0.6), n=7, r2=0.18))
        elif kind == "bricks": sc.faces(box(px - 0.25, y, pz - 0.12, px + 0.25, y + 0.15 * (1 + j % 2), pz + 0.12, BRICK))
        elif kind == "honey": sc.faces(cyl(px, y, pz, 0.16, 0.3, (0.95, 0.68, 0.15), n=7, spec=1.0))
        else: sc.faces(box(px - 0.12, y, pz - 0.35, px + 0.12, y + 0.1, pz - 0.15, (0.55, 0.55, 0.58)))
def stall(sc, C, front, k, goods=True):
    x, y, z = C; F = []
    for (dx, dz) in ((-1.8, -0.8), (1.8, -0.8), (-1.8, 0.8), (1.8, 0.8)):
        F += cyl(x + dx, y, z + dz, 0.09, 2.6 if dz * front < 0 else 2.15, WOOD, n=5, caps=False)
    F += box(x - 1.8, y + 0.9, z - 0.8, x + 1.8, y + 1.0, z + 0.8, (0.62, 0.45, 0.28), tex={"t": plank_tex})
    F += box(x - 1.8, y, z + front * 0.7, x + 1.8, y + 0.9, z + front * 0.8, (0.55, 0.4, 0.25), sides="fk", tex={"f": plank_tex, "k": plank_tex})
    col = CLOTHS[k % len(CLOTHS)]; yb = y + 2.6; yf = y + 2.13; zb = z - front * 0.95; zf = z + front * 1.45
    for j in range(6):
        xa = x - 2.0 + 4.0 * j / 6; xb = x - 2.0 + 4.0 * (j + 1) / 6
        F.append(Face([V(xa, yb, zb), V(xb, yb, zb), V(xb, yf, zf), V(xa, yf, zf)], col if j % 2 == 0 else (0.96, 0.95, 0.92), double=True, outline=False))
    F.append(Face([V(x - 2.0, yf, zf), V(x + 2.0, yf, zf), V(x + 2.0, yf - 0.25, zf), V(x - 2.0, yf - 0.25, zf)], col, double=True, outline=False))
    sc.faces(F); sc.cast(F[-7:], y)
    if goods: _goods(sc, V(x, y + 1.0, z + front * 0.15), KINDS[k % len(KINDS)], k)
def market(sc, T, goods=True, crowd=0, cam=None):
    market_ground(sc)
    for (sx, sz, r, k) in STALLS: stall(sc, V(sx, mk_y(sx, sz), sz), -1 if r == 1 else 1, k, goods)
    # fountain
    y = mk_y(MKX, MKZ); F = cyl(MKX, y, MKZ, 2.8, 0.85, STONE, n=12) + cyl(MKX, y, MKZ, 0.42, 3.2, STONE, n=8) + cyl(MKX, y + 3.2, MKZ, 1.05, 0.3, STONE, n=10)
    sc.faces(F); sc.cast(F[:12], y)
    sc.faces([Face([V(MKX + 2.45 * math.cos(TAU * i / 12), y + 0.8, MKZ + 2.45 * math.sin(TAU * i / 12)) for i in range(12)][::-1], (0.35, 0.6, 0.8), spec=1.4, bias=0.1)])
    for kk in range(8):
        ang = kk * TAU / 8
        for j in range(4):
            u = (T * 1.2 + j / 4) % 1
            P = V(MKX + math.cos(ang) * (0.9 + 1.4 * u), y + 3.5 + 0.6 * math.sin(u * math.pi) - 2.6 * u * u, MKZ + math.sin(ang) * (0.9 + 1.4 * u))
            sc.sprite(P, lambda c_, sx, sy, s: ell(c_, sx, sy, max(1.5, 0.09 * s), fill=(0.75, 0.9, 1.0), line=None, a=0.85), bias=2)
    # market hall
    x0, x1, z0, z1 = HALL; yb = min(mk_y(x0, z0), mk_y(x1, z1)); H = 3.6; F = []
    for i in range(7):
        zz = lerp(z0, z1, i / 6)
        for xx in (x0, x1): F += cyl(xx, mk_y(xx, zz) - 0.2, zz, 0.22, H + 0.2 + (yb - mk_y(xx, zz)), WOOD, n=6, caps=False)
    F += box(x0 - 0.1, yb - 0.3, z0 - 0.3, x1 + 0.1, yb + 0.12, z1 + 0.3, STONE, tex={"t": pave_tex})
    F += gable(x0, x1, z0, z1, yb + H + 0.3, yb + H + 2.9, TILE, wall=(0.62, 0.45, 0.28), tex=tile_tex, over=1.0, axis="z")
    sc.faces(F); sc.cast(F[-4:], yb)
    # flag
    x, z = FLAGP; y = mk_y(x, z); sc.faces(cyl(x, y, z, 0.14, 9.0, (0.75, 0.72, 0.68), n=6))
    for kk in range(6):
        u0, u1 = kk / 6, (kk + 1) / 6; w0 = math.sin(T * 5 - u0 * 4) * 0.35 * u0; w1 = math.sin(T * 5 - u1 * 4) * 0.35 * u1
        sc.face(Face([V(x + u0 * 3, y + 7.4, z + w0), V(x + u1 * 3, y + 7.4, z + w1), V(x + u1 * 3, y + 9.0, z + w1), V(x + u0 * 3, y + 9.0, z + w0)], (0.95, 0.75, 0.2) if kk % 2 == 0 else (0.86, 0.27, 0.3), double=True, outline=False))
    # traders + shoppers
    for (sx, sz, r, k) in STALLS:
        front = -1 if r == 1 else 1
        human(sc, at(sx + 0.3, sz - front * 1.4), 0.0 if front > 0 else math.pi, T, k=130 + k, shirt=CLOTHS[(k + 2) % 5], dress=k % 3 == 0)
    for j in range(crowd):
        rr = random.Random(j + 900); lane = j % 3
        if lane == 0:
            u = (T * 0.03 * rr.uniform(0.6, 1.2) + rr.random()) % 1; dirn = 1 if j % 2 else -1
            x = lerp(MK_X0 + 2, MK_X1 - 9, u if dirn > 0 else 1 - u); z = MKZ + rr.uniform(-3.5, 3.5)
            if abs(x - MKX) < 4 and abs(z - MKZ) < 4: z = MKZ + 4.2 * (1 if z > MKZ else -1)
            P, yaw, wk = at(x, z), math.pi / 2 * dirn, 1.0
        elif lane == 1:
            ang = T * 0.05 * (1 if j % 2 else -1) + rr.uniform(0, TAU); R_ = rr.uniform(4.5, 6.0)
            P, yaw, wk = at(MKX + R_ * math.cos(ang), MKZ + R_ * math.sin(ang)), -ang, 1.0
        else:
            sx, sz, r, kk = STALLS[j % len(STALLS)]; front = -1 if r == 1 else 1
            P, yaw, wk = at(sx + rr.uniform(-1.2, 1.2), sz + front * rr.uniform(1.8, 2.6)), math.pi if front > 0 else 0.0, 0.0
        if cam is not None and math.hypot(P[0] - cam.p[0], P[2] - cam.p[2]) < 3.2: continue
        human(sc, P, yaw, T, k=200 + j, walk=wk, dress=rr.random() < 0.4, s=rr.uniform(0.85, 1.05))

# ------------------------------------------------------------------ birds / fx
def birds(sc, T, C, n=6):
    for j in range(n):
        a = T * 0.3 + j * 1.1; P = C + V(30 * math.cos(a), 4 * math.sin(a * 1.7) + j, 30 * math.sin(a))
        fl = math.sin(T * 9 + j)
        sc.sprite(P, lambda c_, sx, sy, s, fl=fl: (c_.set_source_rgba(0.12, 0.12, 0.15, 0.9), c_.set_line_width(2), c_.move_to(sx - 7, sy - 3 * fl), c_.line_to(sx, sy), c_.line_to(sx + 7, sy - 3 * fl), c_.stroke()))
def vignette(c, a=0.35):
    g = cairo.RadialGradient(VW / 2, VH / 2, VH * 0.45, VW / 2, VH / 2, VH * 1.05); g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0.05, a)
    c.set_source(g); c.paint()
def sun_rays(c, cam, sun_dir, a, T=0.0):
    if a <= 0.02: return
    p = cam.proj(cam.p + norm(V(*sun_dir)) * 900)
    if not p: return
    for k in range(7):
        ang = 1.9 + k * 0.17 + 0.03 * math.sin(T * 0.5 + k)
        poly(c, [(p[0], p[1]), (p[0] + 2400 * math.cos(ang - 0.03), p[1] + 2400 * math.sin(ang - 0.03)), (p[0] + 2400 * math.cos(ang + 0.03), p[1] + 2400 * math.sin(ang + 0.03))], fill=(1, 0.95, 0.8), line=None, a=0.05 * a)

# ------------------------------------------------------------------ one-call world frame setup
def world_scene(c, cam, T, env=(0, 0, 0, 0, 0), extra_cut=None, market_crowd=12, show_market=True):
    """draws sky + far stuff, returns a Scene already filled with terrain, river, forest, village, bridge, market"""
    night, storm, gold, dawn, winter = env
    top = lc(lc(lc((0.22, 0.45, 0.85), (0.35, 0.3, 0.6), dawn), (0.25, 0.25, 0.5), gold), (0.4, 0.45, 0.55), storm)
    mid = lc(lc(lc((0.52, 0.72, 0.94), (0.95, 0.6, 0.55), dawn), (0.9, 0.55, 0.42), gold), (0.65, 0.68, 0.72), storm)
    hor = lc(lc(lc((0.86, 0.91, 0.95), (1.0, 0.8, 0.6), dawn), (1.0, 0.74, 0.48), gold), (0.82, 0.84, 0.86), storm)
    top, mid, hor = [lc(x, (0.03, 0.04, 0.1), night) for x in (top, mid, hor)]
    sun = lc(lc((-0.5, 0.62, 0.6), (-0.85, 0.18, 0.4), dawn), (0.9, 0.22, 0.3), gold)
    sky(c, cam, top, mid, hor, sun_dir=sun if storm < 0.4 and night < 0.4 else None, sun_col=lc((1, 0.95, 0.8), (1, 0.62, 0.32), max(dawn, gold)))
    mountains(c, cam, hor, night)
    clouds(c, cam, T, a=0.85 * (1 - 0.6 * night), dark=storm * 0.6)
    sc = Scene(cam, light=sun, amb=lerp(lerp(0.5, 0.45, storm), 0.3, night), fog=hor, fog_d=0.001,
               sun=lc(lc((1.0, 0.97, 0.9), (1.0, 0.72, 0.5), max(gold, dawn)), (0.45, 0.5, 0.75), night), shadow_a=0.28 * (1 - storm) * (1 - night))
    def cm(col): return lc(col, (0.12, 0.14, 0.24), night * 0.6)
    terrain(sc, cam, colmul=cm if night > 0 else None)
    river(sc, T, cam, night)
    paths(sc)
    fields(sc, T)
    forest(sc, cam, cut=extra_cut)
    village(sc, T, night, cam)
    watermill(sc, T); west_camp(sc, T); stone_bridge(sc, T)
    if show_market: market(sc, T, crowd=market_crowd, cam=cam)
    birds(sc, T, V(VX - 20, 45, 40))
    return sc, sun, (night, storm, gold, dawn, winter)
