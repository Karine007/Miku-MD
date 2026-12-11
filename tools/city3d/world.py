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
FIELDS = (-30.0, 16.0, -84.0, -40.0)
RING = 34.0                                             # palisade radius around the old village
GATES = [1.93, math.pi + 0.18, 0.05]                    # gate angles: market road, mill road, east (forest)
def gate_pt(a, r=RING + 1.0): return (VX + r * math.cos(a), VZ + r * math.sin(a))
MILL = (xr(-30) + RW + 3, -30.0)

STONE = (0.7, 0.66, 0.58); WOOD = (0.55, 0.4, 0.25); WOOD_D = (0.42, 0.3, 0.19); TILE = (0.7, 0.32, 0.22)
BRICK = (0.72, 0.36, 0.26); PLASTER = (0.93, 0.88, 0.78); THATCH = (0.78, 0.66, 0.38); PAVE = (0.74, 0.7, 0.62)
GRASS = (0.36, 0.6, 0.22); GRASS2 = (0.45, 0.68, 0.27); DIRT = (0.72, 0.64, 0.5); SAND = (0.78, 0.71, 0.55)
brick_tex = grid_tex(6, 10, a=0.22, stagger=True); tile_tex = grid_tex(10, 7, a=0.28, stagger=True); plank_tex = grid_tex(1, 6, a=0.25, vlines=False)
pave_tex = grid_tex(4, 4, a=0.18, stagger=True); stone_tex = grid_tex(3, 4, a=0.25, stagger=True)

# paths (polylines of (x,z)) drawn as dirt ribbons
PATHS = [[gate_pt(GATES[0]), (40, 52), (34, 70), (24, 98), (MK_X0 + 14, MK_Z0)],          # village -> market
         [(MK_X0, MKZ), (BXC + RAMP, BZ)],                                              # market -> bridge
         [(BXC - RAMP, BZ), (-90, 126), (CAMPFIRE[0] + 6, CAMPFIRE[1])],                 # bridge -> west camp
         [gate_pt(GATES[2]), (130, 4), (175, 10)],
         [gate_pt(GATES[1]), (6, -18), (-20, -30), (MILL[0] + 5, MILL[1])]]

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
    u = 0.5 + 0.5 * math.sin(x * 0.07 + 0.4) * math.cos(z * 0.05) * 0.8 + 0.2 * math.sin(x * 0.23 + z * 0.19)
    base = lc(GRASS, GRASS2, clamp(u))
    if math.hypot(x - VX, z - VZ) < RING - 1: base = lc(base, (0.5, 0.66, 0.33), 0.35)      # trodden green inside the wall
    if y > 30: base = lc(base, (0.36, 0.5, 0.3), clamp((y - 30) / 40))
    if y > 120: base = lc(base, (0.55, 0.56, 0.55), clamp((y - 120) / 60))
    return base
_TER = {}
def terrain(sc, cam, colmul=None, ext=520, cell=11.0):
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
    F = []; step = 5
    col = lc((0.24, 0.52, 0.78), (0.05, 0.08, 0.18), night * 0.7); sand = lc(SAND, (0.12, 0.14, 0.24), night * 0.6)
    for z in range(z0, z1, step):
        a, b = xr(z), xr(z + step); z2 = z + step
        if abs(z - cam.p[2]) > 700: continue
        for sg in (-1, 1):            # sand bank strip: from under the water to the grass edge
            pi_ = [V(a + sg * (RW - 2.5), WATER_Y + 0.02, z), V(b + sg * (RW - 2.5), WATER_Y + 0.02, z2)]
            po = [at(a + sg * (RW + 3.4 + 0.8 * math.sin(z * 0.07)), z, 0.05), at(b + sg * (RW + 3.4 + 0.8 * math.sin(z2 * 0.07)), z2, 0.05)]
            q = [pi_[0], pi_[1], po[1], po[0]] if sg > 0 else [pi_[0], po[0], po[1], pi_[1]]
            F.append(Face(q, jitter(sand, z * 7 + sg, 0.02), outline=False, bias=30, double=True))
        F.append(Face([V(a - RW + 0.4, WATER_Y, z), V(b - RW + 0.4, WATER_Y, z2), V(b + RW - 0.4, WATER_Y, z2), V(a + RW - 0.4, WATER_Y, z)],
                      jitter(col, z, 0.015), outline=False, bias=32, spec=1.2, double=True))
    sc.ground(F)
    r = random.Random(5)
    for k in range(70):                           # sparkles / flow streaks
        z = (r.uniform(z0 * 0.3, z1 * 0.4) - T * 3.0 * r.uniform(0.7, 1.3)); zz = (z - z0 * 0.3) % ((z1 - z0) * 0.35) + z0 * 0.3
        x = xr(zz) + r.uniform(-RW + 2, RW - 2)
        sc.sprite(V(x, WATER_Y + 0.02, zz), lambda c_, sx, sy, s: ell(c_, sx, sy, max(3, 1.4 * s), max(1, 0.12 * s), fill=(0.78, 0.9, 1.0), line=None, a=0.5), bias=-0.2)
    rocks_reeds(sc, cam)
_RR = None
def rocks_reeds(sc, cam):
    global _RR
    if _RR is None:
        r = random.Random(77); _RR = []
        for k in range(260):
            z = r.uniform(-300, 420); sg = r.choice((-1, 1)); x = xr(z) + sg * (RW + r.uniform(-1.5, 3.0))
            if abs(z - BZ) < 6 and abs(x - BXC) < 20: continue
            _RR.append((x, z, r.uniform(0.35, 1.1), k, r.random() < 0.3))
    for (x, z, s, k, reed) in _RR:
        dx, dz = x - cam.p[0], z - cam.p[2]; d = math.hypot(dx, dz)
        if d > 260 or dx * cam.fw[0] + dz * cam.fw[2] < -5: continue
        y = max(hfn(x, z), WATER_Y)
        if reed:
            def fn(c_, sx, sy, sp, k=k):
                h = 1.6 * sp
                if h < 2: return
                c_.set_line_width(max(1, 0.06 * sp)); c_.set_source_rgb(0.45, 0.6, 0.25)
                for j in range(5):
                    c_.move_to(sx + (j - 2) * 0.12 * sp, sy); c_.line_to(sx + (j - 2) * 0.22 * sp, sy - h * (0.7 + 0.3 * ((j * 7 + k) % 3) / 2))
                c_.stroke()
            sc.sprite(V(x, y, z), fn)
        elif d < 120:
            F = sphere(x, y, z, s, jitter((0.6, 0.6, 0.6), k, 0.05), nu=6, nv=3, sy=0.6); sc.faces(F)
        else:
            sc.sprite(V(x, y, z), lambda c_, sx, sy, sp, s=s: ell(c_, sx, sy - 0.2 * s * sp, max(1, s * sp), max(1, 0.5 * s * sp), fill=(0.62, 0.62, 0.62), line=None))
def ribbon(sc, pts, w, col, dy=0.06, bias=6.0, step=3.0):
    F = []
    for (ax, az), (bx, bz) in zip(pts, pts[1:]):
        L = math.hypot(bx - ax, bz - az); n = max(1, int(L / step)); nx, nz = -(bz - az) / L * w / 2, (bx - ax) / L * w / 2
        for i in range(n):
            x0, z0 = ax + (bx - ax) * i / n, az + (bz - az) * i / n; x1, z1 = ax + (bx - ax) * (i + 1) / n, az + (bz - az) * (i + 1) / n
            F.append(Face([at(x0 - nx, z0 - nz, dy), at(x0 + nx, z0 + nz, dy), at(x1 + nx, z1 + nz, dy), at(x1 - nx, z1 - nz, dy)], jitter(col, int(x0 * 3 + z0), 0.02), outline=False, bias=bias))
    sc.ground(F)
def paths(sc, colmul=None):
    for P in PATHS: ribbon(sc, P, 3.4, colmul(DIRT) if colmul else DIRT)

# ------------------------------------------------------------------ trees
def blocked(x, z, extra=None):
    if abs(x - xr(z)) < RW + 4: return True
    if math.hypot(x - VX, z - VZ) < RING + 9: return True
    if any(math.hypot(x - hx_, z - hz_) < 8 for hx_, hz_, _, _ in OUTSIDE): return True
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
        for k in range(24000):
            x = r.uniform(-430, 560); z = r.uniform(-420, 560)
            d = min(math.hypot(x - VX, z - VZ) - RING, math.hypot(x - MKX, z - MKZ) - 20, math.hypot(x - SCH[0], z - SCH[1]) - 14,
                    math.hypot(x - CAMPFIRE[0], z - CAMPFIRE[1]) - 18, abs(x - xr(z)) - RW)
            dens = 0.08 + 0.92 * clamp((d - 8) / 45) * (0.55 + 0.45 * math.sin(x * 0.031 + 1) * math.cos(z * 0.027))
            if r.random() > dens: continue
            if blocked(x, z): continue
            _TREES.append((x, z, r.uniform(0.85, 1.5), k, "pine" if r.random() < 0.5 else "oak"))
    return _TREES
LEAF = [(0.18, 0.42, 0.2), (0.22, 0.48, 0.2), (0.16, 0.38, 0.22), (0.26, 0.52, 0.22)]
PINE = [(0.13, 0.36, 0.22), (0.16, 0.4, 0.24), (0.11, 0.32, 0.2)]
def tree3d(sc, x, z, s, k, kind, night=0.0, shadow=True):
    y = hfn(x, z)
    F = cyl(x, y, z, 0.26 * s, 2.6 * s, WOOD_D, n=6, caps=False)
    if kind == "pine":
        col = PINE[k % 3]; h0 = 1.4 * s
        for j in range(4): F += cone(x, y + h0 + j * 1.75 * s, z, (2.5 - j * 0.52) * s, 2.9 * s, jitter(col, k + j, 0.03), n=9)
    else:
        col = LEAF[k % 4]
        F += sphere(x, y + 4.3 * s, z, 2.5 * s, col, nu=9, nv=6, sy=0.95)
        F += sphere(x + 1.2 * s, y + 3.6 * s, z + 0.7 * s, 1.6 * s, jitter(col, k, 0.04), nu=7, nv=4)
        F += sphere(x - 1.0 * s, y + 3.9 * s, z - 0.6 * s, 1.5 * s, jitter(col, k + 3, 0.04), nu=7, nv=4)
    sc.faces(F)
    if shadow: sc.cast(F[6:], y)
def tree_sprite(sc, x, z, s, k, kind):
    y = hfn(x, z)
    def fn(c_, sx, sy, sp, s=s, k=k, kind=kind):
        if kind == "pine":
            h = 9.0 * s * sp; w = 2.5 * s * sp
            if h < 2.5: return
            col = PINE[k % 3]; lit = lc(col, (0.5, 0.75, 0.4), 0.25)
            c_.set_source_rgb(*WOOD_D); c_.rectangle(sx - w * 0.08, sy - h * 0.2, w * 0.16, h * 0.2); c_.fill()
            for j in range(3):
                yb = sy - h * (0.15 + j * 0.22); yt = yb - h * 0.42; ww = w * (1 - j * 0.22)
                poly(c_, [(sx - ww, yb), (sx, yt), (sx, yb)], fill=lit, line=None)
                poly(c_, [(sx, yt), (sx + ww, yb), (sx, yb)], fill=col, line=None)
        else:
            h = 7.2 * s * sp; w = 2.6 * s * sp
            if h < 2.5: return
            col = LEAF[k % 4]
            c_.set_source_rgb(*WOOD_D); c_.rectangle(sx - w * 0.09, sy - h * 0.45, w * 0.18, h * 0.45); c_.fill()
            ell(c_, sx, sy - h * 0.62, w * 0.98, h * 0.36, fill=col, line=None)
            ell(c_, sx - w * 0.28, sy - h * 0.72, w * 0.55, h * 0.2, fill=lc(col, (0.55, 0.78, 0.42), 0.22), line=None)
    sc.sprite(V(x, y, z), fn)
def forest(sc, cam, near=95, far=520, cut=None):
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
           "sit": (-0.6, -0.6), "belly": (-0.75, -0.75), "pull": (-1.9, -1.6), "write": (-1.0, -0.4), "point": (0.0, -1.6), "cheer": (-2.8, -2.8)}.get(pose, (0, 0))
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

VILLAGE = []; OUTSIDE = [(36.0, 46.0, 2.6, 40), (84.0, 44.0, -2.9, 41), (100.0, -26.0, -1.3, 42), (16.0, 8.0, 1.6, 43)]
def _ang_d(a, b): return abs((a - b + math.pi) % TAU - math.pi)
def _village_layout():
    n = 11
    for j in range(n):
        a = j / n * TAU + 0.3
        if min(_ang_d(a, g) for g in GATES) < 0.3: continue
        R = 21.0
        VILLAGE.append((VX + R * math.cos(a), VZ + R * math.sin(a), math.atan2(VX - (VX + R * math.cos(a)), VZ - (VZ + R * math.sin(a))), j))
_village_layout()
pal_tex = grid_tex(2, 1, col=(0.15, 0.08, 0.04), a=0.5, lw=1.4)
def palisade(sc, cam, night=0.0):
    n = 170; F = []; H = 4.3
    col = lc((0.5, 0.33, 0.2), (0.1, 0.1, 0.18), night * 0.6)
    for i in range(n):
        a0, a1 = TAU * i / n, TAU * (i + 1) / n; am = (a0 + a1) / 2
        if min(_ang_d(am, g) for g in GATES) < 0.085: continue
        x0, z0 = VX + RING * math.cos(a0), VZ + RING * math.sin(a0); x1, z1 = VX + RING * math.cos(a1), VZ + RING * math.sin(a1)
        xm, zm = (x0 + x1) / 2, (z0 + z1) / 2
        if math.hypot(xm - cam.p[0], zm - cam.p[2]) > 600: continue
        y0, y1 = hfn(x0, z0) - 0.3, hfn(x1, z1) - 0.3; h = H + 0.25 * ((i * 7) % 3)
        cc = jitter(col, i, 0.05)
        F.append(Face([V(x0, y0, z0), V(x1, y1, z1), V(x1, y1 + h, z1), V(x0, y0 + h, z0)], cc, double=True, outline=True, tex=pal_tex))
        F.append(Face([V(x0, y0 + h, z0), V(x1, y1 + h, z1), V(xm, (y0 + y1) / 2 + h + 0.7, zm)], lc(cc, WHITE, 0.08), double=True, outline=False))
    sc.faces(F); sc.cast(F[::2], hfn(VX + RING, VZ))
    # gate posts + watchtower beside the market gate
    for g in GATES:
        for sg in (-1, 1):
            gx, gz = VX + RING * math.cos(g + sg * 0.09), VZ + RING * math.sin(g + sg * 0.09); y = hfn(gx, gz)
            sc.faces(cyl(gx, y, gz, 0.35, 4.6, WOOD_D, n=6))
    g = GATES[0] + 0.2; tx, tz = VX + (RING - 2.5) * math.cos(g), VZ + (RING - 2.5) * math.sin(g); y = hfn(tx, tz); F = []
    for dx, dz in ((-1.3, -1.3), (1.3, -1.3), (-1.3, 1.3), (1.3, 1.3)): F += cyl(tx + dx, y, tz + dz, 0.18, 7.6, WOOD_D, n=5, caps=False)
    F += box(tx - 1.7, y + 5.4, tz - 1.7, tx + 1.7, y + 5.7, tz + 1.7, WOOD, tex={"t": plank_tex})
    F += box(tx - 1.7, y + 5.7, tz - 1.7, tx + 1.7, y + 6.5, tz + 1.7, WOOD, sides="fklr")
    F += cone(tx, y + 7.6, tz, 2.4, 1.6, THATCH, n=4)
    sc.faces(F); sc.cast(F[:20], y)
def bonfire(sc, C, T, s=1.0, night=0.0):
    x, y, z = C
    F = []
    for j in range(9):
        a = TAU * j / 9; F += sphere(x + 1.2 * s * math.cos(a), y + 0.1, z + 1.2 * s * math.sin(a), 0.3 * s, (0.55, 0.55, 0.55), nu=5, nv=3, sy=0.6)
    for j in range(4):
        a = j * 0.8; F += cyl(x - 0.8 * s * math.cos(a), y + 0.15, z - 0.8 * s * math.sin(a), 0.12 * s, 1.6 * s, WOOD_D, n=5, axis="x" if j % 2 else "z", caps=False)
    sc.faces(F)
    def flame(c_, sx, sy, sp, T=T, s=s):
        r = 0.9 * s * sp
        if r < 1: return
        glow(c_, sx, sy - r, r * 3.2, (1.0, 0.6, 0.2), 0.35 + 0.3 * night)
        for j, (col, k) in enumerate((((0.95, 0.35, 0.1), 1.0), ((1.0, 0.65, 0.15), 0.72), ((1.0, 0.9, 0.45), 0.42))):
            fl = 1 + 0.12 * math.sin(T * 13 + j * 2)
            hh = r * 2.2 * k * fl; ww = r * 0.8 * k
            poly(c_, [(sx - ww, sy), (sx - ww * 0.5, sy - hh * 0.6), (sx + 0.15 * ww * math.sin(T * 9 + j), sy - hh), (sx + ww * 0.55, sy - hh * 0.55), (sx + ww, sy)], fill=col, line=None, a=0.95)
    sc.sprite(V(x, y + 0.2, z), flame, bias=0.5)
    for j in range(5):
        u = (T * 0.22 + j / 5) % 1
        sc.sprite(V(x + u * 1.6, y + 2.2 + u * 9, z + u * 0.8), lambda c_, sx, sy, sp, u=u: ell(c_, sx, sy, max(2, (0.5 + 1.6 * u) * sp), fill=(0.85, 0.85, 0.88), line=None, a=0.4 * (1 - u)), bias=1)
def village(sc, T, night=0.0, cam=None):
    C = at(VX, VZ)
    pv = (0.8, 0.76, 0.66)
    G_ = []
    for (x, z, yaw, k) in VILLAGE:               # pale radial paths from the fire to every door
        ax, az = VX + (x - VX) * 0.16, VZ + (z - VZ) * 0.16; bx, bz = VX + (x - VX) * 0.8, VZ + (z - VZ) * 0.8
        G_.append([(ax, az), (bx, bz)])
    for g in GATES: G_.append([(VX + 3.5 * math.cos(g), VZ + 3.5 * math.sin(g)), gate_pt(g)])
    for P in G_: ribbon(sc, P, 1.8, pv, bias=8)
    ring = [(VX + 4.2 * math.cos(TAU * i / 16), VZ + 4.2 * math.sin(TAU * i / 16)) for i in range(17)]
    ribbon(sc, ring, 3.0, pv, bias=8)
    for (x, z, yaw, k) in VILLAGE + OUTSIDE:
        if cam is not None:
            dx, dz = x - cam.p[0], z - cam.p[2]
            if dx * cam.fw[0] + dz * cam.fw[2] < -12 or math.hypot(dx, dz) > 480: continue
        brick_house(sc, at(x, z), yaw, T, k=k, night=night)
    bonfire(sc, C, T, night=night)
    if cam is not None: palisade(sc, cam, night)
def fields(sc, T, colmul=None):
    x0, x1, z0, z1 = FIELDS; F = []
    nx, nz = 3, 4
    for i in range(nx):
        for j in range(nz):
            xa = lerp(x0, x1, i / nx) + 0.9; xb = lerp(x0, x1, (i + 1) / nx) - 0.9; za = lerp(z0, z1, j / nz) + 0.9; zb = lerp(z0, z1, (j + 1) / nz) - 0.9
            soil = (0.46, 0.33, 0.22)
            crop = [(0.86, 0.66, 0.25), (0.42, 0.62, 0.22), (0.78, 0.55, 0.2), (0.5, 0.68, 0.26)][(i * nz + j) % 4]
            if colmul: soil, crop = colmul(soil), colmul(crop)
            F.append(Face([at(xa, za, 0.05), at(xa, zb, 0.05), at(xb, zb, 0.05), at(xb, za, 0.05)], soil, outline=False, bias=5))
            nr = 9
            for r_ in range(nr):          # raised crop rows
                u0 = (r_ + 0.18) / nr; u1 = (r_ + 0.72) / nr
                xr0, xr1 = lerp(xa, xb, u0), lerp(xa, xb, u1)
                F.append(Face([at(xr0, za + 0.3, 0.18), at(xr0, zb - 0.3, 0.18), at(xr1, zb - 0.3, 0.18), at(xr1, za + 0.3, 0.18)], jitter(crop, r_ + i * 9 + j, 0.04), outline=False, bias=5.5,
                              tex=grid_tex(1, 12, a=0.3, vlines=False)))
    sc.ground(F)
    wc = (0.3, 0.58, 0.82) if colmul is None else colmul((0.3, 0.58, 0.82))
    ribbon(sc, [(xr(z1 + 3) + RW - 1, z1 + 3), (x1 + 1, z1 + 3)], 1.0, wc, bias=6.5)              # irrigation ditch along the fields
    ribbon(sc, [((x0 + x1) / 2, z1 + 3), ((x0 + x1) / 2, z0)], 0.8, wc, bias=6.5)
def watermill(sc, T):
    x, z = MILL; C = at(x, z)
    beams = grid_tex(3, 3, col=(0.3, 0.2, 0.12), a=0.85, lw=2.4)
    F = box(x - 3, C[1] - 1, z - 3, x + 3, C[1] + 0.4, z + 3, STONE, tex={s_: stone_tex for s_ in "fklr"})
    F += box(x - 3, C[1] + 0.4, z - 3, x + 3, C[1] + 4.2, z + 3, PLASTER, sides="fklr", tex={s_: beams for s_ in "fklr"})
    F += gable(x - 3, x + 3, z - 3, z + 3, C[1] + 4.2, C[1] + 7, TILE, wall=PLASTER, tex=tile_tex, over=0.5)
    sc.faces(F); sc.cast(F, C[1])
    D = []                                  # wooden dock into the river
    dz = z + 9; dx0 = x - 2; dx1 = xr(dz) + RW - 5
    for k in range(6):
        u = k / 5; px = lerp(dx0, dx1, u)
        for sz in (-1.1, 1.1): D += cyl(px, WATER_Y - 1, dz + sz, 0.14, 2.3, WOOD_D, n=5, caps=False)
    D += box(dx1, 0.9, dz - 1.3, dx0, 1.1, dz + 1.3, WOOD, tex={"t": grid_tex(10, 1, a=0.3)})
    sc.faces(D)
    for k in range(5):                      # logs drying on the bank
        sc.faces(cyl(x + 6, hfn(x + 6, z - 8) + 0.35 + 0.0, z - 10 + k * 0.75, 0.35, 5.0, WOOD, n=6, axis="x"))
    wx = x - 3.6; a0 = T * 0.9
    for k in range(8):
        a = a0 + k * TAU / 8
        sc.faces(box(wx - 0.25, C[1] + 1 + 2.6 * math.sin(a) - 0.12, z + 2.6 * math.cos(a) - 0.5, wx + 0.25, C[1] + 1 + 2.6 * math.sin(a) + 0.12, z + 2.6 * math.cos(a) + 0.5, WOOD))
    sc.faces(cyl(wx - 0.3, C[1] + 1, z, 2.7, 0.6, WOOD_D, n=16, axis="x", caps=False))
LOG = (0.5, 0.35, 0.22); log_tex = grid_tex(1, 7, col=(0.18, 0.1, 0.05), a=0.55, vlines=False, lw=1.6)
def log_cabin(sc, C, yaw, T, k=0, w=6.5, d=5.0, h=2.7, smoke=True, night=0.0):
    x, y, z = C; col = jitter(LOG, k, 0.04)
    F = box(x - w / 2, y - 0.5, z - d / 2, x + w / 2, y + 0.2, z + d / 2, (0.55, 0.55, 0.55), tex={s_: stone_tex for s_ in "fklr"})
    F += box(x - w / 2, y + 0.2, z - d / 2, x + w / 2, y + h, z + d / 2, col, sides="fklr", tex={s_: log_tex for s_ in "fklr"})
    F += gable(x - w / 2, x + w / 2, z - d / 2, z + d / 2, y + h, y + h + 2.1, jitter(THATCH, k, 0.04), wall=col, over=0.7, tex=grid_tex(1, 6, a=0.18, vlines=False))
    for cx in (x - w / 2, x + w / 2):            # log ends sticking out at the corners
        for cz in (z - d / 2, z + d / 2):
            for j in range(4):
                F += cyl(cx - 0.35, y + 0.45 + j * 0.65, cz, 0.22, 0.7, lc(col, (0.75, 0.6, 0.4), 0.3), n=6, axis="x")
    zf = z + d / 2 + 0.02
    F.append(Face([V(x - 0.55, y + 0.2, zf), V(x + 0.55, y + 0.2, zf), V(x + 0.55, y + 2.0, zf), V(x - 0.55, y + 2.0, zf)], (0.28, 0.19, 0.12), bias=0.05))
    lit = (1.0, 0.82, 0.45) if night > 0.4 else (0.25, 0.22, 0.2)
    F.append(Face([V(x + 1.6, y + 1.1, zf), V(x + 2.4, y + 1.1, zf), V(x + 2.4, y + 1.8, zf), V(x + 1.6, y + 1.8, zf)], lit, emis=night, bias=0.05))
    F = rot_faces(F, C, yaw); sc.faces(F); sc.cast(F[6:16], y)
    if smoke:
        top = rotY(V(x - w / 2 + 1.2, y + h + 1.9, z), C, yaw)
        for j in range(4):
            u = (T * 0.25 + j / 4 + k * 0.17) % 1
            sc.sprite(top + V(u * 1.2, u * 6, u * 0.6), lambda c_, sx, sy, s, u=u: ell(c_, sx, sy, max(2, (0.4 + 1.2 * u) * s), fill=(0.85, 0.85, 0.88), line=None, a=0.4 * (1 - u)), bias=1)
def west_camp(sc, T, night=0.0):
    for (x, z, _) in CAMP: log_cabin(sc, at(x, z), math.atan2(CAMPFIRE[0] - x, CAMPFIRE[1] - z), T, k=int(-x), night=night)
    bonfire(sc, at(*CAMPFIRE), T, s=0.75, night=night)
    for j in range(3):                            # barrels + wood pile
        bx, bz = CAMPFIRE[0] + 5 + j * 0.9, CAMPFIRE[1] - 4
        sc.faces(cyl(bx, hfn(bx, bz), bz, 0.4, 0.9, (0.45, 0.3, 0.18), n=8))

# ------------------------------------------------------------------ stone bridge (Day 4)
ARCHES = [(-13.6, -6.0), (-3.8, 3.8), (6.0, 13.6)]; PIERS = (-4.9, 4.9); SPRING = 0.2; DY = 5.2; BEND = 15.5
def deck_y(o):
    if abs(o) <= BEND: return DY
    return lerp(DY, hfn(BXC + o, BZ) + 0.15, clamp((abs(o) - BEND) / (RAMP - BEND)))
def on_bridge(o, z=0.0, dy=0.0): return V(BXC + o, deck_y(o) + dy, BZ + z) if abs(o) <= RAMP else at(BXC + o, BZ + z, dy)
def stone_bridge(sc, T):
    F = []; col = STONE; zA, zB = BZ - BW - 0.3, BZ + BW + 0.3
    under = lc(col, (0.25, 0.25, 0.28), 0.45)
    # piers with pointed cutwaters on both faces
    for o in PIERS:
        F += box(BXC + o - 1.1, -2.0, zA, BXC + o + 1.1, SPRING + 0.4, zB, jitter(col, int(o), 0.03), tex={s_: stone_tex for s_ in "fklr"})
        for zz, sg in ((zA, -1), (zB, 1)):
            tip = V(BXC + o, -2.0, zz + sg * 1.8); tipt = V(BXC + o, SPRING + 0.9, zz + sg * 1.8)
            l0, l1 = V(BXC + o - 1.1, -2.0, zz), V(BXC + o + 1.1, -2.0, zz)
            L0, L1 = V(BXC + o - 1.1, SPRING + 0.4, zz), V(BXC + o + 1.1, SPRING + 0.4, zz)
            F.append(Face([l0, tip, tipt, L0] if sg < 0 else [L0, tipt, tip, l0], jitter(col, 3, 0.03), double=True, tex=stone_tex))
            F.append(Face([tip, l1, L1, tipt] if sg < 0 else [tipt, L1, l1, tip], jitter(col, 5, 0.03), double=True, tex=stone_tex))
            F.append(Face([L0, tipt, L1], lc(col, WHITE, 0.08), double=True))
    # spandrel walls with semicircular arch openings, arch rings and dark undersides
    n = 12
    for (a, b) in ARCHES:
        m, r = (a + b) / 2, (b - a) / 2
        for i in range(n):
            t0, t1 = math.pi * i / n, math.pi * (i + 1) / n
            xa, xb = m - r * math.cos(t0), m - r * math.cos(t1)
            ya, yb = SPRING + r * math.sin(t0), SPRING + r * math.sin(t1)
            for zz, sg in ((zB, 1), (zA, -1)):
                pts = [V(BXC + xa, ya, zz), V(BXC + xb, yb, zz), V(BXC + xb, DY, zz), V(BXC + xa, DY, zz)]
                F.append(Face(pts if sg > 0 else pts[::-1], jitter(col, i + int(a), 0.03), tex=stone_tex))
                # voussoir ring (slightly proud, lighter)
                ra, rb = r + 0.55, r + 0.55
                ring = [V(BXC + xa, ya, zz + sg * 0.06), V(BXC + xb, yb, zz + sg * 0.06), V(BXC + m - rb * math.cos(t1), SPRING + rb * math.sin(t1), zz + sg * 0.06), V(BXC + m - ra * math.cos(t0), SPRING + ra * math.sin(t0), zz + sg * 0.06)]
                F.append(Face(ring if sg > 0 else ring[::-1], lc(col, WHITE, 0.1), bias=0.05))
            F.append(Face([V(BXC + xa, ya, zA), V(BXC + xb, yb, zA), V(BXC + xb, yb, zB), V(BXC + xa, ya, zB)], under, double=True))
        # vertical faces from spring down to the water on the pier sides
    for zz, sg in ((zB, 1), (zA, -1)):
        for (xa, xb) in ((-15.5, -13.6), (13.6, 15.5)):        # abutment walls into the banks
            pts = [V(BXC + xa, -1.5, zz), V(BXC + xb, -1.5, zz), V(BXC + xb, DY, zz), V(BXC + xa, DY, zz)]
            F.append(Face(pts if sg > 0 else pts[::-1], jitter(col, 9, 0.03), tex=stone_tex))
    # deck + ramps + parapets
    os_ = [-RAMP + 2.5 * i for i in range(33)]
    for oa, ob in zip(os_, os_[1:]):
        ya, yb = deck_y(oa), deck_y(ob)
        F.append(Face([V(BXC + oa, ya, BZ - BW), V(BXC + oa, ya, BZ + BW), V(BXC + ob, yb, BZ + BW), V(BXC + ob, yb, BZ - BW)], PAVE, tex=pave_tex))
        for zz in (zA, zB):
            F += hexa([V(BXC + oa, ya - 0.2, zz - 0.3), V(BXC + ob, yb - 0.2, zz - 0.3), V(BXC + ob, yb - 0.2, zz + 0.3), V(BXC + oa, ya - 0.2, zz + 0.3)],
                      [V(BXC + oa, ya + 1.0, zz - 0.3), V(BXC + ob, yb + 1.0, zz - 0.3), V(BXC + ob, yb + 1.0, zz + 0.3), V(BXC + oa, ya + 1.0, zz + 0.3)], jitter(col, int(oa), 0.03), tex=stone_tex)
            if abs(oa) >= 15.5:     # ramp side walls down to the ground
                ga, gb = hfn(BXC + oa, BZ) - 0.5, hfn(BXC + ob, BZ) - 0.5
                q = [V(BXC + oa, ga, zz), V(BXC + ob, gb, zz), V(BXC + ob, yb, zz), V(BXC + oa, ya, zz)]
                F.append(Face(q if zz > BZ else q[::-1], jitter(col, int(oa) + 2, 0.03), tex=stone_tex))
    sc.faces(F); sc.cast(F[:40], WATER_Y)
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
def vignette(c, a=0.5):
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
    def cm(col): return lc(lc(col, (0.95, 0.97, 1.0), winter * 0.85), (0.12, 0.14, 0.24), night * 0.6)
    terrain(sc, cam, colmul=cm if night > 0 or winter > 0 else None)
    river(sc, T, cam, night)
    paths(sc)
    fields(sc, T, colmul=cm if winter > 0 else None)
    forest(sc, cam, cut=extra_cut)
    village(sc, T, night, cam)
    watermill(sc, T); west_camp(sc, T, night); stone_bridge(sc, T)
    if show_market: market(sc, T, crowd=market_crowd, cam=cam)
    birds(sc, T, V(VX - 20, 45, 40))
    return sc, sun, (night, storm, gold, dawn, winter)
