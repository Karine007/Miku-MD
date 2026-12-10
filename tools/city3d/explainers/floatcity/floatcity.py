"""How to Build a Floating City - vertical 3D explainer (1080x1920).   AUDIO=<dir> python3 floatcity.py stills all 0.6 | render"""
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
AUDIO = os.environ.get("AUDIO", "/tmp/claude-0/s/512809031977/scratchpad/floatcity/audio")

NAMES = [l[2] for l in LINES]
PAD = {i: 0.45 for i in range(len(LINES))}
for nm in ("hook", "why", "boat", "storm", "rise", "outro", "cta"): PAD[NAMES.index(nm)] = 0.8
PAD[len(LINES) - 1] = 2.5
META, TL, TOTAL, ORDER = setup(LINES, os.path.join(AUDIO, "lines.json"), PAD, start=0.4)
IDX = {n: k for k, n in enumerate(ORDER)}
cam = Cam(fov=60)
SUB_Y = VH - 560

# ------------------------------------------------------------------ layout
CONC = (0.8, 0.79, 0.76); CONC_D = (0.6, 0.6, 0.6); ROCK = (0.55, 0.55, 0.56); DECK = hx("#d9d4c7"); YEL = hx("#ffc300"); PANEL = hx("#23408e")
LAND = hx("#7cbf5f"); LAND_H = hx("#5f9c4b"); BEACH = hx("#e9d6a0"); BED_Y = -18.0
PR = 30.0; PH = 9.0; DRAFT = 6.0                         # pontoon circumradius, height, draft
CITY = V(-330, 0, 0)
DOCK = (-770.0, -660.0, -45.0, 45.0); DOCK_FLOOR = -12.0; DOCK_C = V(-715, 0, 0)
def axial():
    out = []
    for q in range(-2, 3):
        for r in range(-2, 3):
            if max(abs(q), abs(r), abs(q + r)) <= 2: out.append((q, r))
    out.sort(key=lambda a: (max(abs(a[0]), abs(a[1]), abs(a[0] + a[1])), math.atan2(a[1] + a[0] / 2, a[0])))
    return out
HEX = axial()
def hex_c(q, r): return V(CITY[0] + 1.5 * PR * q * 1.03, 0, CITY[2] + math.sqrt(3) * PR * (r + q / 2) * 1.03)
HC = [hex_c(q, r) for q, r in HEX]
def r_bay(x, z): return math.hypot(x, z - 60)
def is_land(x, z):
    r = r_bay(x, z)
    if r < 640: return False
    if z > 60 and abs(x) < 330: return False                                   # bay mouth (south, +z)
    if -790 < x < -600 and abs(z) < 60: return False                          # dry dock channel
    return True
def land_h(x, z):
    r = r_bay(x, z)
    return 1.6 + min(80.0, max(0.0, r - 650) * 0.2) * (0.65 + 0.35 * math.sin(x * 0.006 + 1) * math.cos(z * 0.007))

# ------------------------------------------------------------------ static world
_S = {}
def world_static():
    if _S: return _S
    bed, sea = sea_faces(ext=1500, cell=60, bed_y=BED_Y)
    sea = [f for f in sea if not (f_ctr(f)[0] < -655 and abs(f_ctr(f)[2]) < 70 and f_ctr(f)[0] > -800)]
    L = []; cell = 40.0
    for i in range(-45, 45):
        for j in range(-45, 45):
            x0, z0 = i * cell, j * cell; xm, zm = x0 + cell / 2, z0 + cell / 2
            if not is_land(xm, zm) or r_bay(xm, zm) > 1750: continue
            P = [V(x0, land_h(x0, z0), z0), V(x0, land_h(x0, z0 + cell), z0 + cell), V(x0 + cell, land_h(x0 + cell, z0 + cell), z0 + cell), V(x0 + cell, land_h(x0 + cell, z0), z0)]
            ym = sum(p[1] for p in P) / 4
            col = BEACH if ym < 3 else lc(LAND, LAND_H, clamp(ym / 70)); col = jitter(col, i * 31 + j * 7, 0.04)
            L.append(up(Face(P, col, outline=False, bias=1500)))
    r = random.Random(4); TR = []
    for k in range(900):
        x, z = r.uniform(-1700, 1700), r.uniform(-1700, 1400)
        if not is_land(x, z) or r_bay(x, z) < 700 or r_bay(x, z) > 1600: continue
        TR.append((x, land_h(x, z), z, r.uniform(2.5, 5), k))
    houses = []
    for k in range(26):
        a = r.uniform(0.6, 2.6); rr = r.uniform(670, 760); x, z = rr * math.cos(a + math.pi), 60 + rr * math.sin(a + math.pi)
        if not is_land(x, z): continue
        houses.append((x, land_h(x, z), z, r.uniform(0, TAU), k))
    _S.update(bed=bed, sea=sea, land=L, trees=TR, houses=houses)
    # breakwater rocks along an arc across the mouth
    BW = []
    xs = [-430 + k * 12 for k in range(int((310 + 430) / 12))]
    for k, x in enumerate(xs):
        z0 = 60 + math.sqrt(max(0, 700 ** 2 - x ** 2)); z1 = 60 + math.sqrt(max(0, 700 ** 2 - (x + 12) ** 2))
        d = norm(V(12, 0, z1 - z0)); n = V(-d[2], 0, d[0])
        A = [V(x, BED_Y, z0) - n * 14, V(x + 12, BED_Y, z1) - n * 14, V(x + 12, BED_Y, z1) + n * 14, V(x, BED_Y, z0) + n * 14]
        top = 4.5 + r.uniform(-0.6, 0.6)
        B = [V(x, top, z0) - n * 6, V(x + 12, top, z1) - n * 6, V(x + 12, top, z1) + n * 6, V(x, top, z0) + n * 6]
        q = fixo(hexa(A, B, jitter(ROCK, k * 3, 0.07)))
        for f in q: f.tex = dots_tex(k, 50, (0.3, 0.3, 0.32), 0.45, 90)
        BW.append(q)
    _S["bw"] = BW
    return _S
def bay(sc, s, T):
    S = world_static(); sc.ground(S["bed"]); sc.ground(S["sea"]); sc.ground(S["land"])
    for (x, y, z, sz, k) in S["trees"]:
        d = math.hypot(x - cam.p[0], z - cam.p[2])
        if d < 260: sc.faces(tree(x, y, z, sz * 0.8, k))
        else: sc.sprite(V(x, y + sz, z), lambda c_, sx, sy, sp, sz=sz, k=k: ell(c_, sx, sy, max(1.5, sz * 0.8 * sp), max(1.5, sz * sp), fill=[hx("#3f8f3a"), hx("#2f7d3a"), hx("#4c9a3e")][k % 3], line=None), bias=-1)
    for (x, y, z, yaw, k) in S["houses"]:
        F = box(x - 5, y - 1, z - 4, x + 5, y + 5, z + 4, [hx("#f1e3c8"), hx("#e9ecef"), hx("#ffd6a5")][k % 3], tex={"f": win_tex(2, 1), "r": win_tex(2, 1)})
        F += gable(x - 5, x + 5, z - 4, z + 4, y + 5, y + 8, hx("#c0392b"), wall=hx("#f1e3c8"))
        sc.faces(rot_faces(F, V(x, y, z), yaw))
    n = int(len(S["bw"]) * s["bw"])
    for q in S["bw"][:n]: sc.faces(q)
    if 0 < s["bw"] < 1 and n < len(S["bw"]):                              # barge dropping rocks at the head of the wall
        f0 = S["bw"][max(0, n - 1)][0]; Pp = f_ctr(f0)
        tug(sc, Pp[0] - 10, Pp[2] - 30, 0.3, T, k=2, s=1.6, col=hx("#f4a261"))
        for q in range(5):
            ph = (T * 0.9 + q / 5) % 1; B = Pp + V(0, lerp(14, 0, ph * ph), -6)
            sc.sprite(B, lambda c_, sx, sy, sp: ell(c_, sx, sy, max(3, 1.6 * sp), max(2, 1.2 * sp), fill=(0.5, 0.5, 0.52), lw=1), bias=-1)
    # waves: rough outside the breakwater, calm inside
    def outside(x, z): return r_bay(x, z) > 715 and z > 60
    storm = s["storm"]
    waves(sc, T, cam, 0, 700, n=260, spread=700, storm=max(storm, 0.5 if s["bw"] < 1 else 0.3), skip=lambda x, z: not outside(x, z), a0=0.7)
    waves(sc, T, cam, -300, 0, n=90 + int(160 * (1 - s["bw"])) + int(150 * storm), spread=420, storm=storm * 0.6 + (1 - s["bw"]) * 0.4, skip=lambda x, z: outside(x, z) or is_land(x, z), a0=0.35)
    if s["bw"] > 0:                                                        # surf crashing on the wall
        r = random.Random(9)
        for q in range(30):
            x = r.uniform(-420, 300); z = 60 + math.sqrt(max(0, 700 ** 2 - x ** 2)) + 14
            if (x + 430) / 740 > s["bw"]: continue
            ph = (T * 0.7 + r.random()) % 1
            sc.sprite(V(x, 1 + 7 * math.sin(math.pi * ph), z + 6 - ph * 8), lambda c_, sx, sy, sp, ph=ph: ell(c_, sx, sy, min(80, (2 + 4 * ph) * sp), fill=WHITE, line=None, a=0.75 * (1 - ph)), bias=-3)

# ------------------------------------------------------------------ dry dock + pontoon
def pontoon_faces(C, y0, k=1.0, deck=1.0, hollow=False, inner=True):
    """k: wall growth 0..1; deck: deck closes; hollow shows the cells inside"""
    F = []; R = PR - 1.2; y1 = y0 + PH * max(0.03, k)
    outer = hexpts(C[0], C[2], R)
    F += prism(outer, y0, y1, CONC, top=(deck >= 1 and not hollow), tex=None)
    for f in F: f.tex = stripe_tex(3, (0.45, 0.45, 0.45), 0.25) if abs(f.n[1]) < 0.5 else None
    if hollow or deck < 1:
        inn = hexpts(C[0], C[2], R - 1.6)
        # inner walls (seen from above), inner floor and honeycomb cell walls
        n = 6
        for i in range(n):
            (ax, az), (bx, bz) = inn[i], inn[(i + 1) % n]
            f = Face([V(bx, y0 + 0.6, bz), V(ax, y0 + 0.6, az), V(ax, y1, az), V(bx, y1, bz)], CONC_D, double=True); F.append(f)
        F.append(up(Face([V(x, y0 + 0.6, z) for x, z in inn], (0.55, 0.55, 0.56), outline=False)))
        F.append(up(Face([V(x, y1, z) for x, z in outer], CONC, alpha=0.0)))
        for e in range(3):
            a = TAU * e / 6 + TAU / 12
            p0 = V(C[0] + (R - 1.6) * 0.86 * math.cos(a), 0, C[2] + (R - 1.6) * 0.86 * math.sin(a)); p1 = V(C[0] - (R - 1.6) * 0.86 * math.cos(a), 0, C[2] - (R - 1.6) * 0.86 * math.sin(a))
            F.append(Face([V(p0[0], y0 + 0.6, p0[2]), V(p1[0], y0 + 0.6, p1[2]), V(p1[0], y1 - 0.2, p1[2]), V(p0[0], y1 - 0.2, p0[2])], CONC, double=True))
        if deck > 0:                                                       # deck slabs sliding on
            m = int(6 * deck)
            for e in range(m):
                a0, a1 = TAU * e / 6, TAU * (e + 1) / 6
                F.append(up(Face([V(C[0], y1 + 0.05, C[2]), V(C[0] + R * math.cos(a0), y1 + 0.05, C[2] + R * math.sin(a0)), V(C[0] + R * math.cos(a1), y1 + 0.05, C[2] + R * math.sin(a1))], DECK)))
    return F
def dock(sc, s, T):
    x0, x1, z0, z1 = DOCK
    G = [up(Face([V(x0, DOCK_FLOOR, z0), V(x0, DOCK_FLOOR, z1), V(x1, DOCK_FLOOR, z1), V(x1, DOCK_FLOOR, z0)], (0.62, 0.62, 0.6), outline=False, bias=1600))]
    for x in range(int(x0) + 10, int(x1), 14): G.append(up(Face([V(x, DOCK_FLOOR + 0.05, z0), V(x, DOCK_FLOOR + 0.05, z1), V(x + 1, DOCK_FLOOR + 0.05, z1), V(x + 1, DOCK_FLOOR + 0.05, z0)], (0.5, 0.5, 0.5), outline=False, bias=1601)))
    sc.ground(G)
    W = []
    W += [Face([V(x0, DOCK_FLOOR, z0), V(x1, DOCK_FLOOR, z0), V(x1, 2, z0), V(x0, 2, z0)], CONC, tex=stripe_tex(4, (0.4, 0.4, 0.4), 0.3))]
    W += [Face([V(x1, DOCK_FLOOR, z1), V(x0, DOCK_FLOOR, z1), V(x0, 2, z1), V(x1, 2, z1)], CONC, tex=stripe_tex(4, (0.4, 0.4, 0.4), 0.3))]
    W += [Face([V(x0, DOCK_FLOOR, z1), V(x0, DOCK_FLOOR, z0), V(x0, 2, z0), V(x0, 2, z1)], CONC)]
    W += box(x0 - 12, 0, z0 - 12, x1 + 6, 2.2, z0, (0.72, 0.72, 0.7), sides="t") + box(x0 - 12, 0, z1, x1 + 6, 2.2, z1 + 12, (0.72, 0.72, 0.7), sides="t") + box(x0 - 12, 0, z0, x0, 2.2, z1, (0.72, 0.72, 0.7), sides="t")
    for f in W[3:]: f.bias = 0
    sc.faces(W)
    g = s["gate"]                                                           # gate: lowers into the floor when open
    gy1 = lerp(3, DOCK_FLOOR + 0.5, g)
    sc.faces(box(x1 - 1.5, DOCK_FLOOR, z0, x1, gy1, z1, hx("#495057"), tex={"r": stripe_tex(6, (0.25, 0.25, 0.28), 0.4), "l": stripe_tex(6, (0.25, 0.25, 0.28), 0.4)}))
    wl = s["dock_wl"]
    if wl > DOCK_FLOOR + 0.1:
        sc.faces([up(Face([V(x0, wl, z0), V(x0, wl, z1), V(x1 - 1.5, wl, z1), V(x1 - 1.5, wl, z0)], SEA, alpha=0.8, spec=0.6, outline=False, bias=-4))])
        if s["flooding"]:
            for q in range(14):
                ph = (T * 1.2 + q / 14) % 1; zz = z0 + 6 + (q % 7) * 12
                sc.sprite(V(x1 - 2 - ph * 10, gy1 + 1 - ph * 2, zz), lambda c_, sx, sy, sp, ph=ph: ell(c_, sx, sy, min(40, (1 + ph) * sp), fill=WHITE, line=None, a=0.7 * (1 - ph)), bias=-5)
    for (x, z) in ((x0 - 8, z0 - 8), (x0 - 8, z1 + 8)):                     # dock cranes
        sc.faces(box(x - 1, 2, z - 1, x + 1, 42, z + 1, YEL, sides="fklr", tex={q_: stripe_tex(10, (0.3, 0.25, 0), 0.5) for q_ in "fklr"}))
        sc.line3([V(x, 42, z), V(x + 70, 42, z * 0.3)], YEL, 1.0, 1.0)
        sc.faces(box(x - 6, 40, z - 2, x, 44, z + 2, (0.3, 0.3, 0.32)))

# ------------------------------------------------------------------ city
def bobbed(F, dy): return F if dy == 0 else xform(F, lambda p: V(p[0], p[1] + dy, p[2]))
def city(sc, s, T):
    n = int(len(HEX) * s["hexes"] + 1e-6)
    if n <= 0: return
    ytop = PH - DRAFT + s["rise"]
    for k in range(n):
        C = HC[k]; bob = 0.18 * math.sin(T * 1.1 + k) + s["rise"]
        F = pontoon_faces(C, -DRAFT, 1.0, 1.0)
        F = [f for f in F if f_ctr(f)[1] > -0.4 or abs(f.n[1]) > 0.5]
        F = xform(F, lambda p: V(p[0], max(p[1], -0.3), p[2]))
        sc.faces(bobbed(F, bob - s["rise"] + s["rise"]))
        y = PH - DRAFT + bob
        # houses
        r = random.Random(k * 7 + 1)
        spots = [(-11, -9), (10, -10), (-12, 9), (11, 9), (0, 0)]
        for j, (dx, dz) in enumerate(spots):
            if j == 4 and k % 3 == 0: continue
            g = clamp(s["bldg"] * 1.3 - (k / len(HEX)) * 0.3 - j * 0.05)
            if g <= 0: continue
            w, d = r.uniform(7, 10), r.uniform(7, 10); h = r.choice((4.0, 7.0, 10.0)) if j < 4 else 3.5
            x, z = C[0] + dx, C[2] + dz
            col = [hx("#f8f9fa"), hx("#ffe8cc"), hx("#d0ebff"), hx("#e3fafc"), hx("#fff3bf")][(k + j) % 5]
            if j == 4:                                                    # little park with trees
                if s["gardens"] > 0 or k % 2: sc.faces(tree(x - 2, y, z, 1.1, k) + tree(x + 3, y, z + 2, 0.9, k + 1))
                continue
            Fh = box(x - w / 2, y, z - d / 2, x + w / 2, y + h, z + d / 2, col, sides="tfklr", tex={q_: win_tex(3, int(h / 3.3) + 1) for q_ in "fklr"})
            roof = Fh[0]
            if s["gardens"] > 0 and (k + j) % 2 == 0: roof.col = lc(col, hx("#74c69d"), clamp(s["gardens"] * 1.5)); roof.tex = dots_tex(k * 9 + j, 30, hx("#2d6a4f"), 0.6)
            sc.faces(grow(Fh, y, g))
            if s["solar"] > 0 and (k + j) % 2 == 1 and g >= 1:
                m = int(4 * clamp(s["solar"] * 1.4 - k * 0.02))
                for q in range(m):
                    px = x - w / 2 + 1 + q * (w - 2) / 4
                    sc.faces([Face([V(px, y + h + 0.3, z - d / 2 + 1), V(px, y + h + 0.3, z + d / 2 - 1), V(px + (w - 2) / 4 - 0.3, y + h + 1.4, z + d / 2 - 1), V(px + (w - 2) / 4 - 0.3, y + h + 1.4, z - d / 2 + 1)], PANEL, spec=1.2, double=True)])
        if s["people"] and k < 7:
            for q in range(2):
                a = T * 0.15 * (1 if q else -1) + k + q * 2.5; Pp = V(C[0] + 16 * math.cos(a), y, C[2] + 16 * math.sin(a))
                human(sc, Pp, a + math.pi / 2 * (1 if q else -1), T, k=k * 3 + q, walk=1.0)
    # links + walkways between neighbours
    if s["links"] > 0:
        for a in range(n):
            for b in range(a + 1, n):
                A, B = HC[a], HC[b]
                if abs(length(B - A) - math.sqrt(3) * PR * 1.03) > 3: continue
                if (a + b) % 7 > 6 * s["links"]: continue
                M = (A + B) * 0.5; d = norm(B - A); nn = V(-d[2], 0, d[0]); yy = ytop + 0.15
                hl = s["hl_links"]
                col = lc(DECK, YEL, hl)
                sc.faces([up(Face([M - d * 2.6 - nn * 4, M + d * 2.6 - nn * 4, M + d * 2.6 + nn * 4, M - d * 2.6 + nn * 4], col, bias=-0.5))])
                if hl > 0:
                    for sg in (-1, 1): sc.faces(cyl(M[0] + nn[0] * 5 * sg, yy - 1.2, M[2] + nn[2] * 5 * sg, 1.0, 1.4, YEL, n=8))
    if s["desal"] and n >= 5:
        C = HC[4]; y = ytop
        sc.faces(cyl(C[0] - 6, y, C[2] - 4, 3, 6, hx("#4dabf7"), n=12) + cyl(C[0] + 2, y, C[2] - 4, 3, 6, hx("#4dabf7"), n=12) + box(C[0] - 9, y, C[2] + 2, C[0] + 8, y + 4, C[2] + 9, WHITE))
    if s["chains"] > 0:
        for k in range(min(n, len(HEX))):
            if max(abs(HEX[k][0]), abs(HEX[k][1]), abs(HEX[k][0] + HEX[k][1])) < 2: continue
            C = HC[k]; d = norm(C - CITY)
            for sg in (-0.35, 0.35):
                dd = rotY(d, V(0, 0, 0), sg); A = C + dd * (PR - 3) + V(0, -0.5 + s["rise"], 0); B = C + dd * (PR + 70) + V(0, BED_Y + 0.5, 0)
                pts = [A + (B - A) * (q / 8) + V(0, -6 * math.sin(math.pi * q / 8) * (1 - s["rise"] / 8), 0) for q in range(9)]
                sc.line3(pts[:1 + int(8 * clamp(s["chains"]))], (0.25, 0.27, 0.3), 0.55, 0.85, bias=-1)
                sc.faces(box(B[0] - 1.5, BED_Y, B[2] - 1.5, B[0] + 1.5, BED_Y + 1.5, B[2] + 1.5, (0.4, 0.4, 0.42)))

# ------------------------------------------------------------------ state
BUILD = ["bay", "breakwater", "pontoon", "why", "tow", "boat", "hex", "anchor", "build", "level", "power", "reef", "storm", "rise"]
def state(nm, i, lt):
    D = TL[i][1] - TL[i][0]; u = clamp(lt / max(0.5, D * 0.85))
    s = dict(bw=1, hexes=1, bldg=1, solar=1, gardens=1, links=1, hl_links=0, chains=0, desal=1, people=1, storm=0, rise=0, gold=0,
             gate=1, dock_wl=0, flooding=0, pk=1, pdeck=1, ppos=None, dock_on=1, label_why=0)
    if nm in BUILD:
        k = BUILD.index(nm)
        def done(n): return BUILD.index(n) < k
        s.update(bw=1 if done("breakwater") else 0, hexes=0, bldg=0, solar=0, gardens=0, links=0, desal=0, people=0, gate=0, dock_wl=DOCK_FLOOR, pk=0, pdeck=0)
        if nm == "breakwater": s["bw"] = u
        if nm == "pontoon": s.update(pk=clamp(u * 1.4), pdeck=clamp(u * 2.2 - 1.3))
        if nm == "why": s.update(pk=1, pdeck=1)
        if nm in ("tow", "boat"):
            s.update(pk=1, pdeck=1)
            if nm == "tow":
                f = clamp(u * 2.2); s["dock_wl"] = lerp(DOCK_FLOOR, 0, ease(f)); s["flooding"] = 1 if f < 1 else 0; s["gate"] = clamp(u * 2.2 - 1.0)
                s["ppos"] = lerp(0, 1, ease(clamp(u * 2.0 - 1.15)))
            else: s.update(dock_wl=0, gate=1, ppos=lerp(1, 1.3, u))
        if done("boat"): s.update(dock_wl=0, gate=1)
        if nm == "hex": s.update(hexes=clamp(0.25 + u * 0.9), links=1, hl_links=1)
        if done("hex"): s.update(hexes=1, links=1)
        if nm == "anchor": s.update(chains=clamp(u * 1.5), rise=1.6 * math.sin(lt * 1.2) + 1.6)
        if nm == "build": s.update(bldg=u, people=0)
        if done("build"): s.update(bldg=1, people=1)
        if done("level"): s["desal"] = 1
        if nm == "power": s.update(solar=u, desal=1)
        if done("power"): s["solar"] = 1
        if nm == "reef": s["gardens"] = u
        if done("reef"): s["gardens"] = 1
        if nm == "storm": s.update(storm=1)
        if nm == "rise": s.update(storm=1, rise=lerp(0, 4.5, ease(u)), chains=1)
    if nm in ("outro", "cta", "sub"): s["gold"] = 1
    return s

def moving_pontoon(sc, s, T):
    if s["dock_on"] == 0: return
    nm_hex = s["hexes"]
    pos = s["ppos"]
    if pos is None:
        if CUR[0] not in ("pontoon", "why", "tow", "boat"): return
        C = DOCK_C; y0 = DOCK_FLOOR + 0.6
        if s["dock_wl"] > DOCK_FLOOR: y0 = max(y0, s["dock_wl"] - DRAFT)
        sc.faces(pontoon_faces(C, y0, s["pk"], s["pdeck"], hollow=s["pdeck"] < 1))
        return
    # floating, then towed out towards the city
    dest = V(-500, 0, 0); C = lc(DOCK_C, dest, pos) if pos <= 1 else lc(dest, V(-420, 0, 30), pos - 1)
    C = V(*C); y0 = s["dock_wl"] - DRAFT + 0.15 * math.sin(T * 1.3)
    F = pontoon_faces(C, y0, 1, 1)
    F = [f for f in F if f_ctr(f)[1] > y0 + DRAFT - 0.6 or abs(f.n[1]) > 0.5]
    sc.faces(xform(F, lambda p: V(p[0], max(p[1], y0 + DRAFT - 0.3), p[2])))
    if pos > 0.02:
        tp = C + V(PR + 34, 0, 0)
        tug(sc, tp[0], tp[2], 0.0, T, k=1, s=1.4)
        sc.line3([C + V(PR - 1, PH - DRAFT + 0.5, 0), tp + V(-9, 2.0, 0)], (0.85, 0.75, 0.5), 0.25, 1.0)
        wake(sc, tp, V(1, 0, 0), T, n=8, w=0.8)
        tp2 = C + V(0, 0, PR + 22); tug(sc, tp2[0], tp2[2], -0.3, T, k=4, s=1.2, col=hx("#2a9d8f"))
CUR = [""]

# ------------------------------------------------------------------ cameras
def cams(nm, i, lt, s):
    D = TL[i][1] - TL[i][0]; u = clamp(lt / max(1.0, D))
    Cx = CITY
    C = {
        "hook": (Cx + V(0, 6, 0), 0.5 + 0.35 * u, 0.42 - 0.08 * u, 360 - 60 * u),
        "bay": (V(-150, 0, 150), 0.15 + 0.15 * u, 0.62, 1500 - 150 * u),
        "breakwater": (V(-80, 0, 700), 0.35 + 0.3 * u, 0.34, 520),
        "pontoon": (DOCK_C + V(0, -6, 0), 0.9 + 0.5 * u, 0.62, 150),
        "why": (DOCK_C + V(0, -6, 0), 1.4 + 0.2 * u, 0.5, 150),
        "tow": (V(*lc(DOCK_C, V(-560, 0, 0), ease(clamp(u * 2 - 0.9)))) + V(0, -3, 0), 0.9 + 0.5 * u, 0.42, 190 + 40 * u),
        "boat": (V(-440, 2, 10), 0.9 + 0.3 * u, 0.3, 150),
        "hex": (Cx, 0.3 + 0.3 * u, 0.85, 420),
        "anchor": (Cx + V(150, -6, 40), 1.6 + 0.3 * u, 0.14, 230),
        "build": (Cx + V(0, 4, 0), 0.9 + 0.5 * u, 0.4, 230 - 30 * u),
        "level": (Cx + V(-20, 4, 30), 2.2 + 0.2 * u, 0.35, 220),
        "power": (Cx + V(20, 8, -10), 2.6 + 0.4 * u, 0.62, 150),
        "reef": (Cx + V(-30, 8, 20), 3.3 + 0.3 * u, 0.5, 140),
        "storm": (Cx + V(0, 0, 0), 4.0 + 0.2 * u, 0.22, 330),
        "rise": (Cx + V(0, 2, 0), 4.3 + 0.2 * u, 0.18, 300),
    }
    if nm in C: return C[nm]
    tt = TL[i][0] - TL[IDX["outro"]][0] + lt
    return (Cx + V(0, 6, 0), 5.0 + 0.03 * tt, 0.36 - 0.002 * tt, 420)
PREV = {}
def cam_for(nm, i, lt, s):
    cur = cams(nm, i, lt, s)
    if i > 0 and ORDER[i - 1] in PREV and nm not in ("pontoon", "breakwater", "bay", "hook", "hex", "anchor", "cta", "sub", "outro"):
        return ease_cam(i, lt, cur, PREV[ORDER[i - 1]], 1.2)
    return cur
def _prev_end():
    for i, nm in enumerate(ORDER):
        D = TL[i][1] - TL[i][0]; PREV[nm] = cams(nm, i, D, state(nm, i, D))

# ------------------------------------------------------------------ 2D insets
def why_inset(c, lt, i, T, words):
    a = prog(lt, wat(words, "box") - 0.3, 0.4)
    if a <= 0: return
    x0, y0, w, h = 110, 860, VW - 220, 400
    panel(c, x0, y0, w, h, a)
    wy = y0 + 150
    rrect(c, x0 + 30, wy, w - 60, h - 180, 20, fill=hx("#4cc9f0"), line=None, a=a)
    c.set_source_rgba(1, 1, 1, 0.8 * a); c.set_line_width(5); c.move_to(x0 + 30, wy)
    for q in range(41): c.line_to(x0 + 30 + q * (w - 60) / 40, wy + 4 * math.sin(q * 0.9 + T * 3))
    c.stroke()
    bx, bw, bh = VW / 2 - 170, 340, 150; by = wy - 55 + 4 * math.sin(T * 1.5)
    rrect(c, bx, by, bw, bh, 10, fill=CONC, lw=6, a=a); rrect(c, bx + 22, by + 22, bw - 44, bh - 44, 6, fill=hx("#e9f5ff"), lw=4, a=a)
    text(c, "AIR", VW / 2, by + bh / 2, 52, hx("#118ab2"), font=FONT_T, bold=False, a=a)
    p = prog(lt, wat(words, "pushes") - 0.1, 0.4)
    for q in range(4):
        X = bx + 40 + q * (bw - 80) / 3; L = 60 * p
        if p > 0: arrow2d(c, X, by + bh + 70 - L * 0.3, 58 * p, GOLD, -math.pi / 2, a=a)
    if p > 0: label(c, "THE SEA PUSHES UP!", VW / 2, y0 + h - 40, 44, col=OUT, bg=GOLD, pop=p)
def tide_inset(c, lt, i, T, words):
    a = prog(lt, wat(words, "rise") - 0.2, 0.4)
    if a <= 0: return
    x0, y0, w, h = 140, 930, VW - 280, 300
    panel(c, x0, y0, w, h, a)
    lv = 0.5 + 0.5 * math.sin(lt * 1.2)
    wy = y0 + 200 - 60 * lv
    rrect(c, x0 + 30, wy, w - 60, y0 + h - 30 - wy, 14, fill=hx("#4cc9f0"), line=None, a=a)
    rrect(c, x0 + 30, y0 + h - 40, w - 60, 16, 6, fill=hx("#8d6e63"), line=None, a=a)
    bx = VW / 2 - 110; rrect(c, bx, wy - 26, 220, 46, 8, fill=CONC, lw=4, a=a)
    for q in range(3): rrect(c, bx + 20 + q * 66, wy - 76, 46, 50, 4, fill=hx("#ffe8cc"), lw=3, a=a)
    c.set_source_rgba(0.25, 0.27, 0.3, a); c.set_line_width(5)
    for sg in (-1, 1): c.move_to(VW / 2 + sg * 105, wy + 14); c.curve_to(VW / 2 + sg * 160, wy + 60, VW / 2 + sg * 230, y0 + h - 80, VW / 2 + sg * 300, y0 + h - 40)
    c.stroke()
    arrow2d(c, x0 + 80, y0 + 150, 60, GREEN, -math.pi / 2 if math.cos(lt * 1.2) > 0 else math.pi / 2, a=a)
    text(c, "TIDES", x0 + w - 110, y0 + 60, 40, OUT, font=FONT_T, bold=False, a=a)
def level_inset(c, lt, i, T):
    a = prog(lt, F_(i, 0.12), 0.4)
    if a <= 0: return
    x0, y0, w, h = 120, 900, VW - 240, 360
    panel(c, x0, y0, w, h, a)
    ph = clamp((lt - F_(i, 0.2)) / F_(i, 0.55))
    load = clamp(ph * 2.5); fix = clamp(ph * 2.5 - 1.2)
    tilt = 0.12 * load * (1 - fix)
    cx, cy = VW / 2, y0 + 190
    c.save(); c.translate(cx, cy); c.rotate(tilt)
    rrect(c, -330, -60, 660, 140, 14, fill=CONC, lw=6, a=a)
    lvl = [0.5 - 0.35 * fix, 0.5 - 0.15 * fix, 0.5 + 0.15 * fix, 0.5 + 0.35 * fix][::-1]
    for q in range(4):
        tx = -310 + q * 158
        rrect(c, tx, -40, 140, 100, 8, fill=hx("#e9f5ff"), lw=3, a=a)
        hh = 100 * lvl[q]; rrect(c, tx + 4, 60 - hh, 132, hh - 4, 6, fill=hx("#4cc9f0"), line=None, a=a)
    rrect(c, 120 - 240 * 0 + 40 * load, -150, 120, 90, 8, fill=hx("#e76f51"), lw=4, a=a)
    text(c, "HEAVY", 180 + 40 * load, -105, 30, WHITE, font=FONT_T, bold=False, a=a)
    c.restore()
    rrect(c, x0 + 30, y0 + 230 + 0, w - 60, h - 250, 10, fill=hx("#4cc9f0"), line=None, a=0.5 * a)
    if 0 < fix < 1:
        for q in range(4): arrow2d(c, cx + 140 - ((T * 160 + q * 70) % 280), cy + 10, 34, WHITE, math.pi, a=a)
    text(c, "LEVEL!" if fix >= 1 else ("PUMPING..." if fix > 0 else "TIPPING!"), VW / 2, y0 + 50, 46, GREEN if fix >= 1 else RED, font=FONT_T, bold=False, a=a)
def reef_inset(c, lt, i, T, words):
    a = prog(lt, wat(words, "under") - 0.2, 0.4)
    if a <= 0: return
    x0, y0, w, h = 110, 880, VW - 220, 380
    panel(c, x0, y0, w, h, a)
    rrect(c, x0 + 20, y0 + 20, w - 40, h - 40, 30, fill=hx("#1f6f9f"), line=None, a=a)
    rrect(c, x0 + 120, y0 + 20, w - 240, 90, 6, fill=CONC, lw=4, a=a)
    for q in range(16):
        X = x0 + 140 + q * (w - 280) / 15; L = 40 + 30 * math.sin(q * 1.7)
        c.set_source_rgba(*hx("#52b788"), a); c.set_line_width(7); c.move_to(X, y0 + 110)
        c.curve_to(X + 10 * math.sin(T * 2 + q), y0 + 110 + L * 0.4, X - 10 * math.sin(T * 2 + q), y0 + 110 + L * 0.7, X + 6 * math.sin(T * 2.4 + q), y0 + 110 + L); c.stroke()
    for q in range(7):
        r = random.Random(q); sgn = 1 if q % 2 else -1
        fx = x0 + 60 + ((T * 70 * (0.6 + r.random()) * sgn + r.uniform(0, w - 120)) % (w - 120)); fy = y0 + 200 + r.uniform(0, 130) + 8 * math.sin(T * 2 + q)
        fish2d(c, fx, fy, 22 + 8 * r.random(), [hx("#ffd166"), hx("#ff7b00"), hx("#f72585"), hx("#90e0ef")][q % 4], sgn, a)
    label(c, "A REEF FOR FISH", VW / 2, y0 + h - 30, 42, col=WHITE, bg=BLUE, pop=prog(lt, wat(words, "reef") - 0.1, 0.35))
def flood_inset(c, lt, i, T):
    a = prog(lt, F_(i, 0.35), 0.4)
    if a <= 0: return
    x0, y0, w, h = 110, 900, VW - 220, 340
    panel(c, x0, y0, w, h, a)
    rise = clamp((lt - F_(i, 0.35)) / F_(i, 0.4))
    for side in (0, 1):
        cx = x0 + w * (0.26 + 0.48 * side); base = y0 + h - 70
        wy = base - 30 - 100 * rise
        rrect(c, cx - 190, wy, 380, y0 + h - 30 - wy, 10, fill=hx("#4cc9f0"), line=None, a=0.85 * a)
        if side == 0:
            rrect(c, cx - 70, base - 110, 140, 110, 6, fill=hx("#ffe8cc"), lw=4, a=a); poly(c, [(cx - 85, base - 110), (cx, base - 170), (cx + 85, base - 110)], fill=RED, lw=4, a=a)
            rrect(c, cx - 190, wy, 380, y0 + h - 30 - wy, 10, fill=hx("#4cc9f0"), line=None, a=0.55 * a)
            text(c, "ON LAND", cx, y0 + 50, 38, OUT, font=FONT_T, bold=False, a=a); check(c, cx + 140, y0 + 50, 26, False, a)
        else:
            by = wy - 26; rrect(c, cx - 110, by, 220, 40, 6, fill=CONC, lw=4, a=a)
            rrect(c, cx - 60, by - 100, 120, 100, 6, fill=hx("#ffe8cc"), lw=4, a=a); poly(c, [(cx - 75, by - 100), (cx, by - 155), (cx + 75, by - 100)], fill=RED, lw=4, a=a)
            text(c, "FLOATING", cx, y0 + 50, 38, OUT, font=FONT_T, bold=False, a=a); check(c, cx + 150, y0 + 50, 26, True, a)

def overlays(c, T, i, lt, nm, s):
    words = META[i]["words"]
    def at(k): return words[min(k, len(words) - 1)][1]
    STEPS = {"bay": (1, "A CALM BAY"), "breakwater": (2, "A BREAKWATER"), "pontoon": (3, "CONCRETE BOXES"), "why": (3, "CONCRETE BOXES"),
             "tow": (4, "FLOAT IT OUT"), "boat": (4, "FLOAT IT OUT"), "hex": (5, "A HONEYCOMB"), "anchor": (6, "CHAIN IT DOWN"),
             "build": (7, "LIGHT BUILDINGS"), "level": (8, "STAY LEVEL"), "power": (9, "SUN + WATER"), "reef": (10, "GARDENS + REEF")}
    if nm in STEPS: stepper(c, STEPS[nm][0], STEPS[nm][1], lt if nm not in ("why", "boat") else 1.0)
    if nm == "hook":
        title(c, "HOW TO BUILD A", VW / 2, 230, 74, WHITE, pop=prog(lt, 0.0, 0.4))
        title(c, "FLOATING", VW / 2, 345, 120, GOLD, pop=prog(lt, 0.15, 0.4)); title(c, "CITY", VW / 2, 470, 130, GOLD, pop=prog(lt, 0.25, 0.4))
        p = prog(lt, wat(words, "ground"), 0.35)
        if p > 0: label(c, "NO GROUND UNDER IT!", VW / 2, 1180, 56, col=WHITE, bg=BLUE, pop=p)
    elif nm == "bay":
        p = prog(lt, wat(words, "calm"), 0.35)
        if p > 0: label(c, "CALM BAY", VW / 2, 1120, 56, col=WHITE, bg=BLUE, pop=p)
        p = prog(lt, wat(words, "deep"), 0.35)
        if p > 0: label(c, "NOT TOO DEEP", VW / 2, 1220, 52, col=OUT, bg=GOLD, pop=p)
    elif nm == "breakwater":
        p = prog(lt, wat(words, "breakwater"), 0.35)
        if p > 0: label(c, "BREAKWATER", VW / 2, 1120, 58, col=OUT, bg=GOLD, pop=p)
        p = prog(lt, wat(words, "break", 1), 0.35)
        if p > 0: label(c, "BIG WAVES STOP HERE", VW / 2, 1220, 48, col=WHITE, bg=RED, pop=p)
    elif nm == "pontoon":
        p = prog(lt, wat(words, "hollow"), 0.35)
        if p > 0: label(c, "HOLLOW CONCRETE BOX", VW / 2, 1120, 52, col=OUT, bg=GOLD, pop=p)
        p = prog(lt, wat(words, "dry"), 0.35)
        if p > 0: label(c, "BUILT IN A DRY DOCK", VW / 2, 1220, 48, col=WHITE, bg=BLUE, pop=p)
    elif nm == "why": why_inset(c, lt, i, T, words)
    elif nm == "tow":
        p = prog(lt, wat(words, "flood"), 0.35)
        if p > 0 and lt < F_(i, 0.55): label(c, "FLOOD THE DOCK", VW / 2, 1200, 56, col=WHITE, bg=BLUE, pop=p)
        p = prog(lt, wat(words, "tugboats"), 0.35)
        if p > 0: label(c, "TUGBOATS TOW IT OUT", VW / 2, 1200, 50, col=OUT, bg=GOLD, pop=p)
    elif nm == "boat":
        p = prog(lt, 0.2, 0.3)
        if p > 0: title(c, "IT FLOATS!", VW / 2, 1180, 110, GOLD, pop=p)
    elif nm == "hex":
        p = prog(lt, wat(words, "honeycomb"), 0.35)
        if p > 0: label(c, "SIX SIDES = HONEYCOMB", VW / 2, 1120, 50, col=OUT, bg=GOLD, pop=p)
        p = prog(lt, wat(words, "bendy"), 0.35)
        if p > 0: label(c, "BENDY LINKS", VW / 2, 1220, 52, col=WHITE, bg=BLUE, pop=p)
    elif nm == "anchor":
        p = prog(lt, wat(words, "chains"), 0.35)
        if p > 0: label(c, "STEEL CHAINS", VW / 2, 840, 52, col=WHITE, bg=hx("#495057"), pop=p)
        tide_inset(c, lt, i, T, words)
    elif nm == "build":
        p = prog(lt, wat(words, "few"), 0.35)
        if p > 0: label(c, "ONLY A FEW FLOORS", VW / 2, 1120, 52, col=OUT, bg=GOLD, pop=p)
        p = prog(lt, wat(words, "heavy"), 0.35)
        if p > 0: label(c, "HEAVY STUFF DOWN LOW", VW / 2, 1220, 48, col=WHITE, bg=BLUE, pop=p)
    elif nm == "level": level_inset(c, lt, i, T)
    elif nm == "power":
        p = prog(lt, wat(words, "solar"), 0.35)
        if p > 0: label(c, "SOLAR PANELS", VW / 2, 1120, 56, col=OUT, bg=GOLD, pop=p)
        p = prog(lt, wat(words, "drinking"), 0.35)
        if p > 0: label(c, "SEAWATER -> DRINKING WATER", VW / 2, 1220, 44, col=WHITE, bg=BLUE, pop=p)
    elif nm == "reef":
        p = prog(lt, wat(words, "gardens"), 0.35)
        if p > 0 and lt < wat(words, "under") - 0.2: label(c, "ROOF GARDENS", VW / 2, 1120, 56, col=WHITE, bg=GREEN, pop=p)
        reef_inset(c, lt, i, T, words)
    elif nm == "storm":
        p = prog(lt, 0.1, 0.3)
        if p > 0: title(c, "A BIG STORM?", VW / 2, 1150, 96, WHITE, pop=p)
    elif nm == "rise":
        p = prog(lt, wat(words, "rises"), 0.35)
        if p > 0: label(c, "THE CITY RISES!", VW / 2, 780, 58, col=OUT, bg=GOLD, pop=p)
        flood_inset(c, lt, i, T)
    elif nm == "outro":
        title(c, "FLOATING CITY", VW / 2, 250, 100, GOLD, pop=prog(lt, 0.0, 0.4))
        items = [("A CALM BAY", "calm"), ("FLOATING BOXES", "floating"), ("STRONG CHAINS", "strong")]
        for k, (t_, key) in enumerate(items):
            p = prog(lt, wat(words, key), 0.3)
            if p <= 0: continue
            y = 430 + k * 110; check(c, 170, y, 36 * pop_k(p), True); text(c, t_, 225, y, 58, WHITE, font=FONT_T, anchor="l", bold=False, stroke=OUT, sw=9, a=p)
    elif nm == "cta":
        cta_vertical(c, T, lt, words, "MARS BASE", "ICE HOTEL", "a base on Mars", "a hotel made of ice",
                     widx(words, "base") - 2, widx(words, "hotel") - 2, widx(words, "or"), widx(words, "tell"))
    elif nm == "sub":
        title(c, "SEE YOU IN", VW / 2, 330, 90, WHITE, pop=prog(lt, 0.0, 0.4)); title(c, "THE NEXT BUILD!", VW / 2, 450, 96, GOLD, pop=prog(lt, 0.2, 0.4))
        like_sub(c, VW / 2, 860, prog(lt, at(0), 0.35), prog(lt, at(2), 0.35), T)
    if nm != "cta": subtitles(c, T, i, lt, y=SUB_Y, size=54)

# ------------------------------------------------------------------ frame
def frame(c, f):
    if not PREV: _prev_end()
    T = f / FPS; i = line_at(T); nm = ORDER[i]; lt = T - TL[i][0]; CUR[0] = nm
    s = state(nm, i, lt)
    t, yaw, pitch_, dist = cam_for(nm, i, lt, s)
    cam.orbit(t, yaw, pitch_, dist)
    gold, storm = s["gold"], s["storm"]
    top = lc(lc((0.2, 0.45, 0.85), (0.25, 0.25, 0.5), gold), (0.32, 0.36, 0.45), storm)
    mid = lc(lc((0.5, 0.72, 0.95), (0.92, 0.55, 0.42), gold), (0.5, 0.54, 0.6), storm)
    hor = lc(lc((0.85, 0.92, 0.97), (1.0, 0.74, 0.5), gold), (0.66, 0.69, 0.73), storm)
    sun = lc((-0.5, 0.6, 0.62), (-0.75, 0.42, 0.5), gold)
    sky(c, cam, top, mid, hor, sun_dir=sun if not storm else None, sun_col=lc((1, 0.95, 0.8), (1, 0.62, 0.32), gold))
    mountains(c, cam, hor); clouds(c, cam, T, a=0.85, dark=0.6 * storm)
    sc = Scene(cam, light=sun, amb=0.5 + 0.1 * storm, fog=hor, fog_d=0.00035, sun=lc(lc((1.0, 0.97, 0.9), (1.0, 0.75, 0.55), gold), (0.75, 0.78, 0.84), storm), shadow_a=0.2 * (1 - storm))
    bay(sc, s, T); dock(sc, s, T); city(sc, s, T); moving_pontoon(sc, s, T)
    sc.render(c)
    if gold: sun_rays(c, cam, sun, 0.6, T)
    if storm:
        shade(c, (0.1, 0.12, 0.18), 0.18); rain(c, T, 0.5)
        if int(T * 1.3) % 7 == 0 and (T * 1.3) % 1 < 0.08: shade(c, (1, 1, 1), 0.35)
    vignette(c, 0.3)
    overlays(c, T, i, lt, nm, s)

if __name__ == "__main__":
    main(frame)
