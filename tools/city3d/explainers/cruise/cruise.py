"""How to Build a Giant Cruise Ship - vertical 3D explainer (1080x1920).   AUDIO=<dir> python3 cruise.py stills all 0.6 | render
   Sets: the shipyard (block hall + dry dock) and the open sea (quay, sailing).  1 unit = 1 m; the ship lies along x, bow at +x."""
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
AUDIO = os.environ.get("AUDIO", "/tmp/claude-0/s/512809031977/scratchpad/cruise/audio")

NAMES = [l[2] for l in LINES]
PAD = {i: 0.45 for i in range(len(LINES))}
for nm in ("hook", "float", "park", "flood", "city", "outro", "cta"): PAD[NAMES.index(nm)] = 0.8
PAD[len(LINES) - 1] = 2.5
META, TL, TOTAL, ORDER = setup(LINES, os.path.join(AUDIO, "lines.json"), PAD, start=0.4)
IDX = {n: k for k, n in enumerate(ORDER)}
cam = Cam(fov=60)
SUB_Y = VH - 560

NAVY = hx("#1d3557"); HULL_R = hx("#c0392b"); WHITE_ = hx("#f8f9fa"); STEEL = (0.62, 0.64, 0.68); STEEL_P = hx("#9aa5b1"); PRIMER = hx("#c1666b")
YEL = hx("#ffc300"); ORANGE = hx("#ff7b00"); POOL = hx("#48cae4"); DECKW = hx("#d9a066"); CONC = (0.78, 0.77, 0.74); GLASSB = hx("#7fb3d5")
KEEL, MAIN = -9.0, 14.0; L0, L1, BEAM = -160.0, 170.0, 20.0
NBLK = 12
DOCK = (-210.0, 230.0, -42.0, 42.0); DOCK_FLOOR = -14.0
HALL = V(0, 0, -260)
YARD = {"blocks", "fitted", "crane", "hull", "float", "engines", "thrusters", "cabins", "fun", "fins", "lifeboats", "flood"}
SEA_SET = {"hook", "park", "city", "outro", "cta", "sub"}

def plan(inset=0.0, x0=L0, x1=L1):
    """hull outline seen from above (bow tapers to a point)"""
    pts = []
    for q in range(9):
        u = q / 8; x = lerp(100, x1, u); w = (BEAM - inset) * math.cos(u * math.pi / 2) ** 0.8
        pts.append((x, w))
    side = [(x0 + inset * 0.5, BEAM - inset)] + pts
    return [(x, -z) for x, z in side] + [(x, z) for x, z in side[::-1]]
def clip_plan(pts, xa, xb):
    """polygon slice between xa and xb (convex-ish hull outline)"""
    out = []
    n = len(pts)
    for lim, keep in ((xa, lambda x: x >= xa), (xb, lambda x: x <= xb)):
        res = []
        for i in range(len(pts)):
            a, b = pts[i], pts[(i + 1) % len(pts)]
            ka, kb = keep(a[0]), keep(b[0])
            if ka: res.append(a)
            if ka != kb:
                t = (lim - a[0]) / (b[0] - a[0]); res.append((lim, a[1] + (b[1] - a[1]) * t))
        pts = res
        if len(pts) < 3: return []
    return pts

# ------------------------------------------------------------------ the ship
def ship_faces(s, T):
    F = []; P = plan()
    nb = s["hull_n"]; segs = [(L0 + (L1 - L0) * k / NBLK, L0 + (L1 - L0) * (k + 1) / NBLK) for k in range(NBLK)]
    order = [5, 6, 4, 7, 3, 8, 2, 9, 1, 10, 0, 11]
    painted = s["paint"]
    for j, k in enumerate(order):
        if j >= int(nb): break
        xa, xb = segs[k]
        poly2 = clip_plan(P, xa, xb)
        if not poly2: continue
        lo = prism(poly2, KEEL, 0.0, HULL_R if painted else PRIMER, top=False)
        hi = prism(poly2, 0.0, MAIN, NAVY if painted else STEEL, top=True)
        for f in hi:
            if abs(f.n[1]) < 0.5: f.tex = stripe_tex(3, (0, 0, 0), 0.15)
            else: f.col = DECKW if s["decks"] <= 0 else (0.55, 0.56, 0.6)
        F += lo + hi
    # superstructure decks (setbacks toward bow and stern)
    nd = s["decks"]
    for d in range(int(math.ceil(nd))):
        y0 = MAIN + d * 3.2; h = 3.2 * min(1.0, nd - d)
        if h <= 0.05: break
        xa = L0 + 12 + d * 1.2; xb = 110 - d * 2.2; w = BEAM - 1.5
        pts = clip_plan(plan(1.5), xa, xb)
        if not pts: continue
        G = prism(pts, y0, y0 + h, WHITE_, top=(d == int(math.ceil(nd)) - 1))
        for f in G:
            if abs(f.n[1]) < 0.5 and abs(f.n[2]) > 0.6: f.tex = win_tex(int((xb - xa) / 4), 1, col=(0.25, 0.42, 0.62), a=0.8, lit=s["night"] and d % 2 == 0)
            elif f.n[1] > 0.5: f.col = DECKW if d >= 13 else (0.85, 0.85, 0.87)
        F += G
        if d == 3 and nd > 4:                                     # long band of lifeboat recesses
            pass
    return F
def ship(sc, s, T, dy=0.0, dz=0.0, roll=0.0):
    F = ship_faces(s, T)
    def X(p):
        y, z = p[1], p[2]
        if roll: y, z = y * math.cos(roll) - z * math.sin(roll), y * math.sin(roll) + z * math.cos(roll)
        return V(p[0], y + dy, z + dz)
    sc.faces(xform(F, X))
    top = MAIN + 3.2 * s["decks"] + dy
    if s["fun"] > 0 and s["decks"] >= 14:
        k = s["fun"]
        G = []
        G += box(-40, top, -9, -10, top + 0.4, 9, POOL, emis=0.2)
        G += box(10, top, -7, 30, top + 0.4, 7, POOL, emis=0.2)
        G += box(-80, top, -13, -55, top + 6, 13, WHITE_, tex={"f": win_tex(6, 1), "k": win_tex(6, 1)})
        G += cyl(-110, top, 0, 6, 12, WHITE_, n=12) + cyl(-110, top + 12, 0, 6.3, 3, HULL_R, n=12)
        sc.faces([Face([V(p[0], p[1], p[2] + dz) for p in f.V], f.col, f.emis, f.double, f.tex, f.alpha, f.outline, f.bias, f.spec) for f in G])
        if k > 0.3:
            for q, col in enumerate((YEL, hx("#f72585"), hx("#4cc9f0"))):
                pts = [V(-70 + 10 * q + 14 * math.sin(t * 0.9 + q), top + 14 - t * 0.9, dz + 10 * math.cos(t * 0.9 + q) * (1 if q % 2 else -1)) for t in [j * 0.6 for j in range(int(26 * clamp(k * 1.5 - 0.4)))]]
                if len(pts) > 1: sc.line3(pts, col, 1.3, 1.0)
            for q in range(int(10 * clamp(k * 2 - 1))):
                sc.faces(tree(60 + q * 4.5, top, dz + (6 if q % 2 else -6), 1.0, q))
    if s["lifeboats"] > 0:
        n = int(18 * s["lifeboats"])
        for q in range(n):
            x = -120 + q * 11
            for sg in (-1, 1):
                z = sg * (BEAM + 0.8) + dz; y = MAIN + 3.2 * 3 + 1 + dy
                F = box(x - 4, y, z - 1.4, x + 4, y + 2.2, z + 1.4, ORANGE) + box(x - 2.5, y + 2.2, z - 1.1, x + 2.5, y + 3.0, z + 1.1, WHITE_)
                sc.faces(F)
    if s["pods"] > 0:
        for sg in (-1, 1):
            a = s["pod_rot"] * sg
            C = V(L0 + 18, KEEL - 2.5 + dy, sg * 8 + dz)
            pod = cyl(C[0] - 6, C[1], C[2], 2.2, 12, (0.45, 0.47, 0.52), n=12, axis="x") + box(C[0] - 1, C[1] + 1, C[2] - 0.6, C[0] + 2, KEEL + dy, C[2] + 0.6, (0.45, 0.47, 0.52))
            sc.faces(rot_faces(pod, C, a))
            pa = T * 6
            for b in range(4):
                bb = pa + TAU * b / 4; tip = rotY(V(C[0] - 6.6, C[1] + 4 * math.cos(bb), C[2] + 4 * math.sin(bb)), C, a)
                sc.line3([rotY(V(C[0] - 6.6, C[1], C[2]), C, a), tip], hx("#c9a227"), 1.0, 1.0, bias=-1)
    if s["thr"] > 0:
        for q in range(3):
            x = 135 + q * 7; y = KEEL + 3 + dy
            sc.faces([Face([V(x - 2, y - 2, BEAM * 0.55 + dz), V(x + 2, y - 2, BEAM * 0.55 + dz), V(x + 2, y + 2, BEAM * 0.55 + dz), V(x - 2, y + 2, BEAM * 0.55 + dz)], (0.1, 0.1, 0.12), bias=-0.5)])
            if s["jets"] > 0:
                for j in range(6):
                    ph = (T * 1.4 + j / 6) % 1
                    sc.sprite(V(x, y, BEAM * 0.6 + 2 + ph * 18 + dz), lambda c_, sx, sy, sp, ph=ph: ell(c_, sx, sy, min(80, (1 + 2 * ph) * sp), fill=WHITE, line=None, a=0.7 * (1 - ph)), bias=-2)
    if s["fins"] > 0:
        for sg in (-1, 1):
            ext = 6 * s["fins"]
            sc.faces(box(-10, KEEL + 3.5 + dy, sg * BEAM - (ext if sg < 0 else 0) + dz, 0, KEEL + 4.2 + dy, sg * BEAM + (ext if sg > 0 else 0) + dz, (0.5, 0.5, 0.55)))
    if s["night"]:
        for q in range(26):
            r = random.Random(q); x = r.uniform(L0 + 20, 100); y = MAIN + r.uniform(2, 3.2 * s["decks"] - 2) + dy
            sc.sprite(V(x, y, BEAM + 0.2 + dz), lambda c_, sx, sy, sp: glow(c_, sx, sy, min(40, 2 * sp), (1, 0.85, 0.5), 0.5), bias=-1)

# ------------------------------------------------------------------ shipyard
_S = {}
def yard_static():
    if _S: return _S
    G = []
    x0, x1, z0, z1 = DOCK
    for i in range(-14, 14):
        for j in range(-14, 14):
            xa, za = i * 50, j * 50
            if x0 <= xa + 25 <= x1 and z0 <= za + 25 <= z1: continue
            G.append(up(Face([V(xa, 0, za), V(xa, 0, za + 50), V(xa + 50, 0, za + 50), V(xa + 50, 0, za)], jitter((0.66, 0.66, 0.64), i * 5 + j, 0.03), outline=False)))
    G.append(Face([V(-9000, -0.5, -9000), V(-9000, -0.5, 9000), V(9000, -0.5, 9000), V(9000, -0.5, -9000)], hx("#3a7fa8"), outline=False, bias=-50))
    G.append(up(Face([V(x0, DOCK_FLOOR, z0), V(x0, DOCK_FLOOR, z1), V(x1, DOCK_FLOOR, z1), V(x1, DOCK_FLOOR, z0)], (0.55, 0.55, 0.53), outline=False, bias=-5)))
    W = [Face([V(x0, DOCK_FLOOR, z0), V(x1, DOCK_FLOOR, z0), V(x1, 0, z0), V(x0, 0, z0)], CONC, tex=stripe_tex(4, (0.4, 0.4, 0.4), 0.3)),
         Face([V(x1, DOCK_FLOOR, z1), V(x0, DOCK_FLOOR, z1), V(x0, 0, z1), V(x1, 0, z1)], CONC, tex=stripe_tex(4, (0.4, 0.4, 0.4), 0.3)),
         Face([V(x0, DOCK_FLOOR, z1), V(x0, DOCK_FLOOR, z0), V(x0, 0, z0), V(x0, 0, z1)], CONC)]
    W = fixo(W, V((x0 + x1) / 2, -30, 0))
    for f in W: f.V = f.V[::-1]; f.n = -f.n
    _S.update(G=G, W=W)
    return _S
def yard(sc, s, T):
    S = yard_static(); sc.ground(S["G"]); sc.faces(S["W"])
    x0, x1, z0, z1 = DOCK
    for k in range(18):                                               # keel blocks
        x = L0 + 10 + k * 18; sc.faces(box(x - 1.5, DOCK_FLOOR, -4, x + 1.5, DOCK_FLOOR + 1.0, 4, (0.45, 0.35, 0.25)))
    sc.faces(box(x1, DOCK_FLOOR, z0, x1 + 3, 1 if s["gate"] < 1 else DOCK_FLOOR + 1, z1, (0.4, 0.42, 0.46)))
    # gantry crane straddling the dock
    gx = s["gantry_x"]
    for sg in (-1, 1):
        sc.faces(box(gx - 2, 0, sg * 52 - 2, gx + 2, 90, sg * 52 + 2, YEL, sides="fklr", tex={q: stripe_tex(12, (0.3, 0.25, 0), 0.4) for q in "fklr"}))
    sc.faces(box(gx - 4, 90, -56, gx + 4, 96, 56, YEL, tex={"f": stripe_tex(10, (0.3, 0.25, 0), 0.4), "k": stripe_tex(10, (0.3, 0.25, 0), 0.4)}))
    wl = s["wl"]
    if wl > DOCK_FLOOR + 0.1:
        sc.faces([up(Face([V(x0, wl, z0), V(x0, wl, z1), V(x1, wl, z1), V(x1, wl, z0)], SEA, alpha=0.82, spec=0.6, outline=False, bias=-2))])
        if s["flooding"]:
            for q in range(16):
                ph = (T * 1.2 + q / 16) % 1; zz = z0 + 5 + (q % 8) * 10
                sc.sprite(V(x1 - ph * 12, 0 - ph * 4, zz), lambda c_, sx, sy, sp, ph=ph: ell(c_, sx, sy, min(60, (1 + ph) * sp), fill=WHITE, line=None, a=0.7 * (1 - ph)), bias=-5)
    for q in range(6): human(sc, V(-60 + q * 25, 0, z1 + 4), math.pi, T, k=q, shirt=ORANGE, pants=NAVY)
    if s["hanging"]:
        hb = s["hang_k"]; xa, xb = s["hang_seg"]
        y = lerp(60, 0.0, ease(hb)) + KEEL - 4.5
        poly2 = clip_plan(plan(), xa, xb)
        if poly2:
            F = prism(poly2, y, y + (MAIN - KEEL), STEEL, top=True)
            sc.faces(F)
            sc.line3([V((xa + xb) / 2, 90, 0), V((xa + xb) / 2, y + MAIN - KEEL, 0)], (0.2, 0.2, 0.22), 0.4, 1.0)
    if s["sparks"]:
        for q in range(14):
            r = random.Random(q + int(T * 8)); x = s["spark_x"] + r.uniform(-1, 1)
            sc.sprite(V(x, r.uniform(-12, 5), r.uniform(-20, 20)), lambda c_, sx, sy, sp: (glow(c_, sx, sy, 18, (1, 0.8, 0.3), 0.9), ell(c_, sx, sy, 2, fill=WHITE, line=None)), bias=-3)

def hall(sc, s, T, nm, lt):
    C = HALL; W, Dp, H = 90.0, 60.0, 40.0
    G = [up(Face([V(C[0] - W, 0.02, C[2] - Dp), V(C[0] - W, 0.02, C[2] + Dp), V(C[0] + W, 0.02, C[2] + Dp), V(C[0] + W, 0.02, C[2] - Dp)], hx("#5c7a99"), outline=False, bias=2))]
    sc.ground(G)
    sc.faces([Face([V(C[0] - W, 0, C[2] - Dp), V(C[0] + W, 0, C[2] - Dp), V(C[0] + W, H, C[2] - Dp), V(C[0] - W, H, C[2] - Dp)], (0.8, 0.82, 0.86), tex=stripe_tex(10, (0.5, 0.52, 0.56), 0.3, vert=True))])
    for sg in (-1, 1): sc.faces([Face([V(C[0] + sg * W, 0, C[2] - Dp), V(C[0] + sg * W, 0, C[2] + Dp), V(C[0] + sg * W, H, C[2] + Dp), V(C[0] + sg * W, H, C[2] - Dp)], (0.75, 0.77, 0.8), double=True)])
    sc.faces(box(C[0] - W, H - 4, C[2] - 4, C[0] + W, H - 2, C[2] + 4, YEL))
    for k in range(5):                                               # blocks being built
        x = C[0] - 70 + k * 34; z = C[2] - 10 + (k % 2) * 4
        bw, bd, bh = 13, 18, 11
        F = box(x - bw, 0, z - bd, x + bw, bh, z + bd, [PRIMER, STEEL_P, hx("#e9c46a"), PRIMER, STEEL_P][k], tex={q: grid_lines(4, 3, (0.2, 0.2, 0.25), 0.35) for q in "tfklr"})
        if nm == "fitted" and k == 2:
            F = box(x - bw, 0, z - bd, x + bw, bh, z - bd + 0.5, STEEL) + box(x - bw, 0, z - bd, x - bw + 0.5, bh, z + bd, STEEL) + box(x - bw, 0, z - bd, x + bw, 0.6, z + bd, STEEL)
            sc.faces(F)
            u = clamp(lt / max(1, F_(IDX["fitted"], 0.8)))
            for q, col in enumerate((hx("#4895ef"), hx("#e63946"), YEL, hx("#2a9d8f"))):
                if u < q / 4: continue
                yy = 9.5 - q * 0.9
                sc.line3([V(x - bw + 1, yy, z - bd + 1 + q), V(x + bw - 1, yy, z - bd + 1 + q)], col, 0.4, 1.0)
                sc.line3([V(x - bw + 1 + q * 2, yy, z - bd + 1), V(x - bw + 1 + q * 2, yy, z + bd - 1)], col, 0.4, 1.0)
            for q in range(int(4 * clamp(u * 2 - 0.8))):
                sc.faces(box(x - bw + 1, 0.6, z - bd + 6 + q * 7, x + bw - 1, 8, z - bd + 6.3 + q * 7, (0.93, 0.92, 0.88)))
            continue
        sc.faces(F)
    for q in range(3): human(sc, V(C[0] - 40 + q * 22, 0, C[2] + 14), math.pi, T, k=q + 2, shirt=ORANGE, pants=NAVY, pose="point" if q == 1 else "stand")
    for q in range(12):
        r = random.Random(q + int(T * 8)); x = C[0] - 36 + r.uniform(-1, 1)
        sc.sprite(V(x, r.uniform(1, 9), C[2] + 8), lambda c_, sx, sy, sp: (glow(c_, sx, sy, 16, (1, 0.8, 0.3), 0.9), ell(c_, sx, sy, 2, fill=WHITE, line=None)), bias=-3)

# ------------------------------------------------------------------ sea set
_SS = {}
def sea_static():
    if _SS: return _SS
    bed, sea = sea_faces(ext=900, cell=75, bed_y=-30)
    Q = box(-260, -6, -140, 260, 3, -105, CONC, sides="tfkr")
    for f in Q: f.bias = 0
    _SS.update(bed=bed, sea=sea, quay=Q)
    r = random.Random(2); B = []
    for k in range(40):
        x = r.uniform(-500, 500); z = -r.uniform(180, 420); w = r.uniform(20, 50); h = r.uniform(12, 60)
        B.append((x, z, w, h, k))
    _SS["town"] = B
    return _SS
def sea_scene(sc, s, T):
    S = sea_static(); sc.ground(S["bed"]); sc.ground(S["sea"])
    land = [up(Face([V(-3000, 3, -105), V(-3000, 3, -3000), V(3000, 3, -3000), V(3000, 3, -105)], (0.62, 0.66, 0.6), outline=False, bias=1500))]
    sc.ground(land)
    sc.faces(S["quay"])
    for (x, z, w, h, k) in S["town"]:
        sc.faces(box(x - w / 2, 3, z - w / 2, x + w / 2, 3 + h, z + w / 2, [hx("#f1e3c8"), hx("#e9ecef"), hx("#ffd6a5")][k % 3], sides="tfklr", tex={q: win_tex(3, max(1, int(h / 8)), lit=s["night"] > 0) for q in "fklr"}))
    dz = s["ship_z"]; dx = s["ship_x"]
    waves(sc, T, cam, dx, dz, n=180, spread=500, skip=lambda x, z: z < -100 or (L0 - 5 + dx < x < L1 + 5 + dx and abs(z - dz) < BEAM + 3))
    return dx, dz

# ------------------------------------------------------------------ state
def state(nm, i, lt):
    D = TL[i][1] - TL[i][0]; u = clamp(lt / max(0.5, D * 0.85))
    s = dict(hull_n=NBLK, paint=1, decks=14, fun=1, lifeboats=1, pods=1, pod_rot=0.0, thr=1, jets=0, fins=0, night=0, gold=0,
             wl=DOCK_FLOOR, gate=0, flooding=0, gantry_x=40.0, hanging=0, hang_k=0, hang_seg=(0, 0), sparks=0, spark_x=0, ship_z=0.0, ship_x=0.0, roll=0.0)
    seq = ["crane", "hull", "float", "engines", "thrusters", "cabins", "fun", "fins", "lifeboats", "flood"]
    if nm in seq:
        k = seq.index(nm)
        def done(n): return seq.index(n) < k
        s.update(hull_n=6, paint=0, decks=0, fun=0, lifeboats=0, pods=0, thr=0, fins=0)
        if nm == "crane":
            n = 4 + int(u * 3); s.update(hull_n=n, hanging=1, hang_k=(u * 3) % 1)
            order = [5, 6, 4, 7, 3, 8, 2, 9, 1, 10, 0, 11]; kk = order[min(11, n)]
            s["hang_seg"] = (L0 + (L1 - L0) * kk / NBLK, L0 + (L1 - L0) * (kk + 1) / NBLK); s["gantry_x"] = (s["hang_seg"][0] + s["hang_seg"][1]) / 2
            s.update(sparks=1, spark_x=L0 + (L1 - L0) * order[n - 1] / NBLK)
        if nm == "hull": s.update(hull_n=lerp(7, NBLK, u))
        if done("hull"): s.update(hull_n=NBLK, gantry_x=205.0)
        if nm == "float": s.update(paint=clamp(u * 2))
        if done("float"): s["paint"] = 1
        if nm == "engines": s.update(pods=1, pod_rot=0.6 * math.sin(lt * 0.8))
        if done("engines"): s["pods"] = 1
        if nm == "thrusters": s.update(thr=1, jets=1)
        if done("thrusters"): s["thr"] = 1
        if nm == "cabins": s["decks"] = 14 * clamp(u * 1.1)
        if done("cabins"): s["decks"] = 14
        if nm == "fun": s["fun"] = clamp(u * 1.2)
        if done("fun"): s["fun"] = 1
        if nm == "fins": s["fins"] = clamp(u * 2)
        if done("fins"): s["fins"] = 1
        if nm == "lifeboats": s["lifeboats"] = clamp(u * 1.3)
        if done("lifeboats"): s["lifeboats"] = 1
        if nm == "flood": s.update(wl=lerp(DOCK_FLOOR, -1.0, ease(clamp(u * 1.3))), flooding=1 if u < 0.75 else 0, gate=0)
    if nm in ("blocks", "fitted"): pass
    if nm == "park": s.update(ship_z=lerp(-20, -127 + BEAM, ease(u)), jets=1, ship_x=-20)
    if nm == "hook": s.update(ship_z=40, ship_x=lerp(-60, 20, u))
    if nm == "city": s.update(ship_z=60, ship_x=lerp(-20, 40, u), night=0.6, gold=1)
    if nm in ("outro", "cta", "sub"): s.update(gold=1, ship_z=60, ship_x=40 + (TL[i][0] - TL[IDX["outro"]][0] + lt) * 1.2, night=0.6)
    return s

# ------------------------------------------------------------------ cameras
def cams(nm, i, lt, s):
    D = TL[i][1] - TL[i][0]; u = clamp(lt / max(1.0, D))
    C = {
        "hook": (V(0, 20, 40), 0.65 + 0.35 * u, 0.2, 360 - 40 * u),
        "blocks": (HALL + V(0, 6, -10), 0.25 + 0.3 * u, 0.42, 95),
        "fitted": (HALL + V(-2, 4, -10), 2.4 + 0.3 * u, 0.85, 52),
        "crane": (V(0, 10, 0), 0.6 + 0.3 * u, 0.5, 330),
        "hull": (V(0, -4, 0), 1.0 + 0.3 * u, 0.4, 290),
        "float": (V(0, 0, 0), 1.3 + 0.2 * u, 0.3, 300),
        "engines": (V(L0 + 18, KEEL - 6, 0), -1.0 - 0.3 * u, 0.12, 60),
        "thrusters": (V(140, KEEL - 2, 10), 0.4 + 0.2 * u, 0.05, 70),
        "cabins": (V(-20, 20, 0), 0.6 + 0.3 * u, 0.35, 300),
        "fun": (V(-20, MAIN + 46, 0), 0.9 + 0.4 * u, 0.6, 150),
        "fins": (V(-5, KEEL, 0), 0.25 + 0.2 * u, 0.08, 75),
        "lifeboats": (V(-10, MAIN + 12, BEAM), 0.15 + 0.25 * u, 0.15, 110),
        "flood": (V(0, 5, 0), 0.4 + 0.4 * u, 0.35, 360),
        "park": (V(0, 10, -60), 0.9 + 0.2 * u, 0.35, 330),
        "city": (V(0, 20, 60), 0.5 + 0.2 * u, 0.15, 380),
    }
    if nm in C:
        t, y, p, d = C[nm]
        if nm in SEA_SET: t = t + V(s["ship_x"], 0, 0)
        if nm in ("blocks", "fitted"): return (t, y, p, d)
        return (t - V(0, 0.12 * d, 0), y, p, d)
    tt = TL[i][0] - TL[IDX["outro"]][0] + lt
    return (V(s["ship_x"], 20 - 0.12 * 400, 60), 0.4 + 0.02 * tt, 0.15, 400)

# ------------------------------------------------------------------ 2D insets
def hull_inset(c, lt, i, T, words):
    a = prog(lt, wat(words, "double") - 0.2, 0.4)
    if a <= 0: return
    x0, y0, w, h = 140, 900, VW - 280, 330
    panel(c, x0, y0, w, h, a)
    cx, cy = VW / 2, y0 + 150
    c.set_source_rgba(*NAVY, a); c.set_line_width(14); c.move_to(cx - 260, cy - 90); c.line_to(cx - 260, cy + 40); c.curve_to(cx - 260, cy + 90, cx - 200, cy + 100, cx, cy + 100); c.curve_to(cx + 200, cy + 100, cx + 260, cy + 90, cx + 260, cy + 40); c.line_to(cx + 260, cy - 90); c.stroke()
    c.set_source_rgba(*STEEL_P, a); c.set_line_width(10); c.move_to(cx - 225, cy - 90); c.line_to(cx - 225, cy + 30); c.curve_to(cx - 225, cy + 60, cx - 180, cy + 68, cx, cy + 68); c.curve_to(cx + 180, cy + 68, cx + 225, cy + 60, cx + 225, cy + 30); c.line_to(cx + 225, cy - 90); c.stroke()
    p = prog(lt, wat(words, "hole") - 0.1, 0.4)
    if p > 0:
        ell(c, cx + 120, cy + 98, 14, fill=OUT, line=None, a=a)
        for q in range(3): ell(c, cx + 120 + q * 8, cy + 82 - ((T * 40 + q * 8) % 18), 5, fill=hx("#4cc9f0"), line=None, a=a)
        check(c, cx + 240, y0 + 50, 30, True, a); text(c, "STILL DRY INSIDE", cx, y0 + h - 30, 34, OUT, font=FONT_T, bold=False, a=a)
def float_inset(c, lt, i, T, words):
    a = prog(lt, wat(words, "weighs") - 0.2, 0.4)
    if a <= 0: return
    x0, y0, w, h = 110, 860, VW - 220, 400
    panel(c, x0, y0, w, h, a)
    wy = y0 + 190
    rrect(c, x0 + 30, wy, w - 60, h - 220, 20, fill=hx("#4cc9f0"), line=None, a=a)
    bx = VW / 2; by = wy + 4 * math.sin(T * 1.5)
    poly(c, [(bx - 260, by - 60), (bx + 300, by - 60), (bx + 220, by + 50), (bx - 250, by + 50)], fill=NAVY, lw=5, a=a)
    for q in range(4): rrect(c, bx - 200 + q * 10, by - 110 - q * 26, 380 - q * 40, 26, 4, fill=WHITE, lw=3, a=a)
    p = prog(lt, wat(words, "weighs"), 0.4)
    if p > 0:
        arrow2d(c, bx - 330, by - 40, 70 * p, RED, math.pi / 2, a=a); text(c, "WEIGHT", bx - 330, y0 + 50, 34, RED, font=FONT_T, bold=False, a=a)
    p = prog(lt, wat(words, "pushes") - 0.1, 0.4)
    for q in range(4):
        if p > 0: arrow2d(c, bx - 180 + q * 120, by + 110, 56 * p, GOLD, -math.pi / 2, a=a)
    if p > 0: label(c, "THE SEA PUSHES UP", VW / 2, y0 + h - 34, 42, col=OUT, bg=GOLD, pop=p)
def fins_inset(c, lt, i, T):
    a = prog(lt, F_(i, 0.35), 0.4)
    if a <= 0: return
    x0, y0, w, h = 140, 900, VW - 280, 330
    panel(c, x0, y0, w, h, a)
    for side in (0, 1):
        cx = x0 + w * (0.27 + 0.46 * side); cy = y0 + 170
        rr = (0.35 if side == 0 else 0.06) * math.sin(T * 2)
        rrect(c, cx - 170, cy, 340, 110, 10, fill=hx("#4cc9f0"), line=None, a=a)
        c.save(); c.translate(cx, cy); c.rotate(rr)
        poly(c, [(-60, -10), (60, -10), (45, 40), (-45, 40)], fill=NAVY, lw=4, a=a); rrect(c, -40, -70, 80, 60, 4, fill=WHITE, lw=3, a=a)
        if side: rrect(c, -110, 22, 50, 10, 3, fill=(0.5, 0.5, 0.55), lw=2, a=a); rrect(c, 60, 22, 50, 10, 3, fill=(0.5, 0.5, 0.55), lw=2, a=a)
        c.restore()
        text(c, "NO FINS" if side == 0 else "FINS", cx, y0 + 50, 36, OUT, font=FONT_T, bold=False, a=a); check(c, cx + 120, y0 + 50, 24, side == 1, a)
def overlays(c, T, i, lt, nm, s):
    words = META[i]["words"]
    def at(k): return words[min(k, len(words) - 1)][1]
    STEPS = {"blocks": (1, "GIANT STEEL BLOCKS"), "fitted": (2, "FILL THEM UP"), "crane": (3, "STACK THEM UP"), "hull": (4, "A DOUBLE HULL"), "float": (4, "A DOUBLE HULL"),
             "engines": (5, "SPINNING PROPELLERS"), "thrusters": (6, "SIDE PROPELLERS"), "park": (6, "SIDE PROPELLERS"), "cabins": (7, "THOUSANDS OF CABINS"),
             "fun": (8, "THE FUN DECK"), "fins": (9, "ANTI-ROLL FINS"), "lifeboats": (10, "LIFEBOATS"), "flood": (11, "FLOAT IT!")}
    if nm in STEPS: stepper(c, STEPS[nm][0], STEPS[nm][1], lt if nm not in ("float", "park") else 1.0)
    if nm == "hook":
        title(c, "HOW TO BUILD A", VW / 2, 230, 74, WHITE, pop=prog(lt, 0.0, 0.4))
        title(c, "GIANT", VW / 2, 345, 120, GOLD, pop=prog(lt, 0.15, 0.4)); title(c, "CRUISE SHIP", VW / 2, 465, 110, GOLD, pop=prog(lt, 0.25, 0.4))
        p = prog(lt, wat(words, "three"), 0.35)
        if p > 0: label(c, "= 3 FOOTBALL FIELDS", VW / 2, 1120, 54, col=WHITE, bg=BLUE, pop=p)
        p = prog(lt, wat(words, "slides"), 0.35)
        if p > 0: label(c, "WATER SLIDES + A PARK", VW / 2, 1220, 50, col=OUT, bg=GOLD, pop=p)
    elif nm == "blocks":
        p = prog(lt, wat(words, "house"), 0.35)
        if p > 0: label(c, "EACH BLOCK = A HOUSE", VW / 2, 1150, 54, col=OUT, bg=GOLD, pop=p)
    elif nm == "fitted":
        for k, (key, txt, col) in enumerate((("pipes", "PIPES", hx("#4895ef")), ("wires", "WIRES", RED), ("walls", "WALLS", OUT))):
            p = prog(lt, wat(words, key), 0.3)
            if p > 0: label(c, txt, 280 + k * 260, 1150, 50, col=WHITE, bg=col, pop=p)
    elif nm == "crane":
        p = prog(lt, wat(words, "cranes"), 0.35)
        if p > 0: label(c, "GIANT CRANES", VW / 2, 1120, 56, col=OUT, bg=GOLD, pop=p)
        p = prog(lt, wat(words, "welders"), 0.35)
        if p > 0: label(c, "WELDERS JOIN THEM", VW / 2, 1220, 52, col=WHITE, bg=BLUE, pop=p)
    elif nm == "hull": hull_inset(c, lt, i, T, words)
    elif nm == "float": float_inset(c, lt, i, T, words)
    elif nm == "engines":
        p = prog(lt, wat(words, "electricity"), 0.35)
        if p > 0: label(c, "ENGINES -> ELECTRICITY", VW / 2, 1120, 50, col=WHITE, bg=BLUE, pop=p)
        p = prog(lt, wat(words, "spin"), 0.35)
        if p > 0: label(c, "PODS SPIN ALL AROUND", VW / 2, 1220, 50, col=OUT, bg=GOLD, pop=p)
    elif nm == "thrusters":
        p = prog(lt, wat(words, "sideways"), 0.35)
        if p > 0: label(c, "PUSH SIDEWAYS", VW / 2, 1150, 58, col=OUT, bg=GOLD, pop=p)
    elif nm == "park":
        p = prog(lt, 0.2, 0.3)
        if p > 0: title(c, "NO TUGBOATS!", VW / 2, 1180, 100, GOLD, pop=p)
    elif nm == "cabins":
        p = prog(lt, wat(words, "eighteen"), 0.35)
        if p > 0: label(c, "UP TO 18 FLOORS", VW / 2, 1120, 56, col=OUT, bg=GOLD, pop=p)
        p = prog(lt, wat(words, "ready"), 0.35)
        if p > 0: label(c, "READY-MADE CABINS", VW / 2, 1220, 52, col=WHITE, bg=BLUE, pop=p)
    elif nm == "fun":
        for k, (key, txt) in enumerate((("pools", "POOLS"), ("slides", "SLIDES"), ("park", "A PARK!"))):
            p = prog(lt, wat(words, key), 0.3)
            if p > 0: label(c, txt, 250 + k * 290, 1150, 52, col=WHITE if k != 1 else OUT, bg=[BLUE, GOLD, GREEN][k], pop=p)
    elif nm == "fins": fins_inset(c, lt, i, T)
    elif nm == "lifeboats":
        p = prog(lt, wat(words, "enough"), 0.35)
        if p > 0: label(c, "A SEAT FOR EVERYONE", VW / 2, 1150, 54, col=WHITE, bg=ORANGE, pop=p)
    elif nm == "flood":
        p = prog(lt, wat(words, "floats"), 0.35)
        if p > 0: title(c, "IT FLOATS!", VW / 2, 1180, 110, GOLD, pop=p)
    elif nm == "city":
        p = prog(lt, 0.2, 0.3)
        if p > 0: title(c, "A CITY ON THE SEA!", VW / 2, 1150, 84, GOLD, pop=p)
    elif nm == "outro":
        title(c, "CRUISE SHIP", VW / 2, 250, 104, GOLD, pop=prog(lt, 0.0, 0.4))
        items = [("STEEL BLOCKS", "steel"), ("A DOUBLE HULL", "double"), ("SPINNING PROPELLERS", "propellers")]
        for k, (t_, key) in enumerate(items):
            p = prog(lt, wat(words, key), 0.3)
            if p <= 0: continue
            y = 430 + k * 110; check(c, 140, y, 36 * pop_k(p), True); text(c, t_, 195, y, 56, WHITE, font=FONT_T, anchor="l", bold=False, stroke=OUT, sw=9, a=p)
    elif nm == "cta":
        cta_vertical(c, T, lt, words, "RUNWAY", "LAUNCH PAD", "an airport runway", "a launch pad for rockets",
                     widx(words, "airport") - 2, widx(words, "launch") - 2, widx(words, "or"), widx(words, "tell"))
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
    top = lc((0.2, 0.45, 0.85), (0.25, 0.25, 0.5), gold); mid = lc((0.5, 0.72, 0.95), (0.92, 0.55, 0.42), gold); hor = lc((0.85, 0.92, 0.97), (1.0, 0.74, 0.5), gold)
    sun = lc((-0.45, 0.62, 0.62), (-0.75, 0.38, 0.55), gold)
    if nm in ("blocks", "fitted"):
        g = cairo.LinearGradient(0, 0, 0, VH); g.add_color_stop_rgb(0, 0.32, 0.34, 0.4); g.add_color_stop_rgb(1, 0.62, 0.64, 0.7); c.set_source(g); c.paint()
        sc = Scene(cam, light=(-0.3, 0.9, 0.4), amb=0.62, fog=(0.6, 0.62, 0.68), fog_d=0.002, shadow_a=0.2)
        hall(sc, s, T, nm, lt); sc.render(c)
    else:
        sky(c, cam, top, mid, hor, sun_dir=sun, sun_col=lc((1, 0.95, 0.8), (1, 0.62, 0.32), gold)); mountains(c, cam, hor); clouds(c, cam, T, a=0.8)
        sc = Scene(cam, light=sun, amb=0.55, fog=hor, fog_d=0.0004, sun=lc((1.0, 0.97, 0.9), (1.0, 0.75, 0.55), gold), shadow_a=0.18)
        if nm in YARD:
            yard(sc, s, T)
            dy = max(DOCK_FLOOR + 0.6 - KEEL, s["wl"]) if s["wl"] > DOCK_FLOOR + 0.1 else DOCK_FLOOR + 0.6 - KEEL
            ship(sc, s, T, dy=dy)
        else:
            dx, dz = sea_scene(sc, s, T)
            F = ship_faces(s, T)
            bob = 0.3 * math.sin(T * 0.9)
            G = [f for f in F if f_ctr(f)[1] > -0.5 or abs(f.n[1]) > 0.5]
            sc.faces(xform(G, lambda p: V(p[0] + dx, max(p[1], -0.3) + bob, p[2] + dz)))
            s2 = dict(s); s2.update(pods=0, fins=0, thr=0 if not s["jets"] else 1)
            sc_ship_extras(sc, s2, T, dx, dz, bob)
            if nm in ("hook", "city", "outro", "cta", "sub"): wake(sc, V(L0 + dx, 0, dz), V(1, 0, 0), T, n=10, w=1.6)
        sc.render(c)
        if gold: sun_rays(c, cam, sun, 0.55, T)
    vignette(c, 0.3)
    overlays(c, T, i, lt, nm, s)
def sc_ship_extras(sc, s, T, dx, dz, bob):
    """deck extras and lifeboats at sea: reuse ship() geometry, shifted"""
    tmp = Scene(cam)
    s3 = dict(s); s3["night"] = s["night"]
    ship_ex = []
    ship(tmp, dict(s3, hull_n=0, decks=s["decks"]), T, dy=bob, dz=dz)
    for kind, it in tmp.items:
        if kind == 0: sc.faces([Face([V(p[0] + dx, p[1], p[2]) for p in it.V], it.col, it.emis, it.double, it.tex, it.alpha, it.outline, it.bias, it.spec)])
        elif kind == 1: sc.sprite(it[0] + V(dx, 0, 0), it[1], it[2])
        else: sc.line3([p + V(dx, 0, 0) for p in it[0]], it[1], it[2], it[3], it[4])

if __name__ == "__main__":
    main(frame)
