"""How to Build a Giant Telescope - vertical 3D explainer (1080x1920).   AUDIO=<dir> python3 telescope.py stills all 0.6 | render"""
import os, sys
os.environ.setdefault("ENGINE_SIZE", "1080x1920")
HERE = os.path.dirname(os.path.abspath(__file__)); EXPL = os.path.dirname(HERE); ROOT = os.path.dirname(EXPL)
sys.path.insert(0, ROOT); sys.path.insert(0, EXPL); sys.path.insert(0, HERE)
from engine import *
from engine import _bil
from world import sky, clouds, vignette, sun_rays
from cta import like_sub
from common2d import stepper, check, bolt, panel, cta_vertical, widx, wat
from script import LINES
AUDIO = os.environ.get("AUDIO", "/tmp/claude-0/s/512809031977/scratchpad/telescope/audio")

NAMES = [l[2] for l in LINES]
PAD = {i: 0.45 for i in range(len(LINES))}
for nm in ("hook", "cast", "shiny", "dome", "wiggle", "galaxies", "outro", "cta"): PAD[NAMES.index(nm)] = 0.8
PAD[len(LINES) - 1] = 2.5
META, TL, TOTAL, ORDER = setup(LINES, os.path.join(AUDIO, "lines.json"), PAD, start=0.4)
IDX = {n: k for k, n in enumerate(ORDER)}
cam = Cam(fov=60)
SUB_Y = VH - 560

# ------------------------------------------------------------------ palette
DESERT = hx("#c98b5a"); DESERT2 = hx("#b0744a"); ROCKC = hx("#8c6a55"); DOME = hx("#f1f3f5"); STEEL = (0.86, 0.87, 0.9); STEEL_D = (0.42, 0.45, 0.5)
GLASS = hx("#9fb8c8"); MIRROR = hx("#dfe9f2"); YEL = hx("#ffc300"); RED = hx("#e63946"); LASER = hx("#ffb000"); ORANGE = hx("#ff7b00")
SUMMIT = 200.0
FAC = V(0, 0, 0)                                      # factory set is drawn instead of the mountain in factory lines
FACTORY_LINES = ("cast", "cool", "polish", "coat", "shiny")
NIGHT_LINES = ("hook", "laser", "adaptive", "wiggle", "galaxies", "outro", "cta", "sub")

def f_ctr(f): return V(*(sum(p[k] for p in f.V) / len(f.V) for k in range(3)))
def _fixo(F, C=None):
    C = C or V(*(sum(f_ctr(f)[k] for f in F) / len(F) for k in range(3)))
    for f in F:
        if dot(f.n, f_ctr(f) - C) < 0: f.V = f.V[::-1]; f.n = -f.n
    return F

# ------------------------------------------------------------------ textures
def stripe_tex(n, col, a=0.3, lw=0.06, vert=False):
    def fn(c, S, f, depth):
        size = max(abs(S[0][0] - S[2][0]), abs(S[0][1] - S[2][1]))
        if size < 14: return
        c.set_source_rgba(*col, a); c.set_line_width(max(0.8, size / n * lw * 4))
        for j in range(1, n):
            if vert: c.move_to(*_bil(S, j / n, 0)); c.line_to(*_bil(S, j / n, 1))
            else: c.move_to(*_bil(S, 0, j / n)); c.line_to(*_bil(S, 1, j / n))
        c.stroke()
    return fn
def win_tex(nu, nv, col=(0.2, 0.35, 0.55), a=0.55, lit=0.0):
    def fn(c, S, f, depth):
        size = max(abs(S[0][0] - S[2][0]), abs(S[0][1] - S[2][1]))
        if size < 10: return
        c.set_source_rgba(*((1, 0.8, 0.45) if lit else col), a if not lit else 0.85)
        for j in range(nu):
            for k in range(nv):
                q = [_bil(S, (j + 0.2) / nu, (k + 0.25) / nv), _bil(S, (j + 0.8) / nu, (k + 0.25) / nv), _bil(S, (j + 0.8) / nu, (k + 0.7) / nv), _bil(S, (j + 0.2) / nu, (k + 0.7) / nv)]
                c.move_to(*q[0]); [c.line_to(*p) for p in q[1:]]; c.close_path()
        c.fill()
    return fn
def dots_tex(seed, n, col, a=0.5, rmax=90):
    def fn(c, S, f, depth):
        size = max(abs(S[0][0] - S[2][0]), abs(S[0][1] - S[2][1]))
        if size < 12: return
        r = random.Random(seed); rad = min(4.0, max(0.8, size / rmax)); c.set_source_rgba(*col, a)
        for k in range(int(min(n, size * 0.6))):
            x, y = _bil(S, r.random(), r.random()); c.arc(x, y, rad * r.uniform(0.6, 1.3), 0, TAU); c.fill()
    return fn

# ------------------------------------------------------------------ mountain
def hgt(x, z):
    r = math.hypot(x, z)
    base = SUMMIT * math.exp(-max(0.0, r - 70) ** 2 / (2 * 330 ** 2))
    ridge = 18 * math.sin(x * 0.011 + 1.2) * math.cos(z * 0.009) * clamp((r - 90) / 200) + 9 * math.sin(x * 0.03 + z * 0.021) * clamp((r - 90) / 120)
    return max(0.0, base + ridge) if r > 70 else SUMMIT
_S = {}
def mountain_static():
    if _S: return _S
    G = []; cell = 70.0; N = 22
    for i in range(-N, N):
        for j in range(-N, N):
            x0, z0 = i * cell, j * cell; x1, z1 = x0 + cell, z0 + cell
            P = [V(x0, hgt(x0, z0), z0), V(x0, hgt(x0, z1), z1), V(x1, hgt(x1, z1), z1), V(x1, hgt(x1, z0), z0)]
            ym = sum(p[1] for p in P) / 4
            col = lc(hx("#d9a066"), hx("#a0613f"), clamp(ym / SUMMIT)); col = jitter(col, i * 31 + j * 7, 0.04)
            G.append(Face(P, col, outline=False, tex=dots_tex(i * 13 + j, 30, (0.45, 0.3, 0.2), 0.35)))
    G.append(Face([V(-6000, -2, -6000), V(-6000, -2, 6000), V(6000, -2, 6000), V(6000, -2, -6000)], hx("#d9a066"), outline=False, bias=-50))
    # switchback road: spiral from the plain up to the summit
    road = []
    for k in range(260):
        u = k / 259; ang = -2.4 + u * TAU * 2.1; r = lerp(1450, 60, u)
        x, z = r * math.cos(ang), r * math.sin(ang); road.append(V(x, hgt(x, z) + 0.6, z))
    R = []
    for a, b in zip(road, road[1:]):
        d = norm(b - a); n = V(-d[2], 0, d[0]) * 4.0
        R.append(Face([a - n, b - n, b + n, a + n], (0.32, 0.31, 0.33), outline=False, bias=8, double=True))
    _S.update(G=G, road=road, R=R)
    rr = random.Random(9); CL = []
    for k in range(50):                                # cloud sea below the summit
        a = rr.uniform(0, TAU); r = rr.uniform(420, 1500); CL.append((r * math.cos(a), 125 + rr.uniform(-10, 10), r * math.sin(a), rr.uniform(60, 140)))
    _S["CL"] = CL
    return _S
def mountain(sc, T, s):
    S = mountain_static(); sc.ground(S["G"]); sc.ground(S["R"])
    if s["clouds"]:
        for x, y, z, rad in S["CL"]:
            sc.sprite(V(x, y, z), lambda c_, sx, sy, sp, rad=rad: ell(c_, sx, sy, min(900, rad * sp), min(300, rad * sp * 0.33), fill=(1, 1, 1) if not s["night"] else (0.35, 0.38, 0.5), line=None, a=0.75), bias=-20)
    if s["trucks"]:
        road = S["road"]
        for q in range(3):
            u = (T * 0.012 + q * 0.12) % 1; k = int(u * (len(road) - 2)); a, b = road[k], road[k + 1]
            d = norm(b - a); yaw = math.atan2(d[0], d[2]) - math.pi / 2
            F = box(a[0] - 8, a[1], a[2] - 2.2, a[0] + 6, a[1] + 1.4, a[2] + 2.2, (0.25, 0.25, 0.28)) + box(a[0] + 6, a[1], a[2] - 2.2, a[0] + 10, a[1] + 4, a[2] + 2.2, YEL, tex={"r": win_tex(1, 1)})
            F += cyl(a[0] - 1, a[1] + 1.4, a[2], 4.2, 2.6, hx("#e9ecef"), n=12)
            sc.faces(rot_faces(F, a, yaw))
            for w in range(4): sc.sprite(a + V(-10 - w * 4, 1, 0), lambda c_, sx, sy, sp, w=w: ell(c_, sx, sy, min(40, (1.5 + w) * sp), fill=(0.85, 0.7, 0.55), line=None, a=0.3 / (1 + w)), bias=-1)
    if s["city"]:                                     # far city glow (a dark site is far away from it)
        for k in range(160):
            rr = random.Random(k); P = V(3600 + rr.uniform(-500, 500), 0, -2600 + rr.uniform(-500, 500))
            sc.sprite(P, lambda c_, sx, sy, sp: ell(c_, sx, sy, 1.6, fill=(1, 0.85, 0.5), line=None, a=0.8), bias=-50)

# ------------------------------------------------------------------ the telescope (on the summit)
def hexes():
    out = []
    for q in range(-3, 4):
        for r in range(-3, 4):
            s_ = -q - r
            if max(abs(q), abs(r), abs(s_)) <= 3: out.append((q, r))
    out.sort(key=lambda a: (max(abs(a[0]), abs(a[1]), abs(a[0] + a[1])), math.atan2(a[1], a[0])))
    return out
HEX = hexes()
def tel_xform(p, alt, az, base):
    # local: mirror centre at origin, optical axis +y; tilt about x by alt, then azimuth about y, raise to base
    y, z = p[1] * math.cos(alt) - p[2] * math.sin(alt), p[1] * math.sin(alt) + p[2] * math.cos(alt)
    x = p[0]; X = x * math.cos(az) + z * math.sin(az); Z = -x * math.sin(az) + z * math.cos(az)
    return V(base[0] + X, base[1] + y, base[2] + Z)
def telescope(sc, s, T):
    if s["tel"] <= 0: return
    base = V(0, SUMMIT + 16, 0); alt, az = s["alt"], s["az"]
    F = []
    # azimuth platform floating on oil + fork arms
    F += cyl(0, SUMMIT + 3, 0, 17, 3, STEEL_D, n=24)
    F += rot_faces(box(-15, SUMMIT + 6, -4, -12, SUMMIT + 22, 4, hx("#1d3557")) + box(12, SUMMIT + 6, -4, 15, SUMMIT + 22, 4, hx("#1d3557")) + box(-15, SUMMIT + 6, -6, 15, SUMMIT + 9, 6, hx("#1d3557")), V(0, 0, 0), az)
    sc.faces(F)
    if s["oil"]:
        for q in range(24):
            a = TAU * q / 24 + T * 0.4
            sc.sprite(V(17.3 * math.cos(a), SUMMIT + 3.1, 17.3 * math.sin(a)), lambda c_, sx, sy, sp: ell(c_, sx, sy, min(10, max(2, 0.5 * sp)), fill=GOLD, line=None, a=0.9), bias=-2)
    # mirror cell and segmented primary mirror
    G = []
    cellF = cyl(0, -3.5, 0, 13.5, 3, STEEL_D, n=20, caps=False)
    G += [Face([tel_xform(p, alt, az, base) for p in f.V], f.col) for f in cellF]
    n = int(len(HEX) * s["segs"] + 0.001); sz = 2.05
    for k, (q, r) in enumerate(HEX[:n]):
        cx = sz * 1.5 * q * 1.0; cz = sz * math.sqrt(3) * (r + q / 2)
        pts = []
        for e in range(6):
            a = TAU * e / 6; x = cx + sz * 0.96 * math.cos(a); z = cz + sz * 0.96 * math.sin(a); y = (x * x + z * z) / 140
            pts.append(tel_xform(V(x, y, z), alt, az, base))
        col = MIRROR if s["coated"] else GLASS
        f = Face(pts, lc(col, (1, 1, 1), 0.15 * math.sin(T * 2 + k) ** 2), spec=1.5, emis=0.25 if s["night"] else 0.1)
        if dot(f.n, tel_xform(V(0, 1, 0), alt, az, V(0, 0, 0))) < 0: f.V = f.V[::-1]; f.n = -f.n
        G.append(f)
    sc.faces(G)
    # open truss tube up to the secondary mirror
    if s["truss"]:
        top_r, h = 8.0, 23
        bot = [tel_xform(V(13 * math.cos(TAU * q / 8), 0, 13 * math.sin(TAU * q / 8)), alt, az, base) for q in range(8)]
        topp = [tel_xform(V(top_r * math.cos(TAU * q / 8), h, top_r * math.sin(TAU * q / 8)), alt, az, base) for q in range(8)]
        for q in range(8):
            sc.line3([bot[q], topp[q]], hx("#e9ecef"), 0.55, 1.0); sc.line3([bot[q], topp[(q + 1) % 8]], hx("#adb5bd"), 0.3, 1.0)
            sc.line3([topp[q], topp[(q + 1) % 8]], hx("#e9ecef"), 0.6, 1.0); sc.line3([bot[q], bot[(q + 1) % 8]], hx("#e9ecef"), 0.6, 1.0)
        ctr = tel_xform(V(0, h, 0), alt, az, base)
        for q in range(4): sc.line3([topp[q * 2], ctr], hx("#adb5bd"), 0.2, 1.0)
        sec = cyl(0, h - 1.5, 0, 2.6, 2.2, hx("#343a40"), n=10)
        sc.faces([Face([tel_xform(p, alt, az, base) for p in f.V], f.col) for f in sec])
    if s["laser"]:
        a0 = tel_xform(V(8.5, 24, 0), alt, az, base); d = norm(tel_xform(V(0, 1, 0), alt, az, V(0, 0, 0)))
        for q in range(28):
            L0, L1 = 3500 * (q / 28) ** 2, 3500 * ((q + 1) / 28) ** 2
            sc.line3([a0 + d * L0, a0 + d * L1], LASER, 1.4, 0.5, bias=-5); sc.line3([a0 + d * L0, a0 + d * L1], (1, 0.95, 0.7), 0.4, 0.9, bias=-6)
        sc.sprite(a0 + d * 3500, lambda c_, sx, sy, sp: (glow(c_, sx, sy, 40, LASER, 0.9), ell(c_, sx, sy, 6, fill=(1, 0.95, 0.75), line=None)), bias=-6)
def dome(sc, s, T):
    k = s["dome"]
    if k <= 0: return
    R = 26.0; cy = SUMMIT + 16; rot = s["dome_rot"]; slit = s["slit"]
    F = cyl(0, SUMMIT, 0, R, 16, hx("#e9ecef"), n=32, caps=False, tex=None)
    for f in F: f.tex = stripe_tex(3, (0.5, 0.5, 0.55), 0.3)
    door = box(R - 1, SUMMIT, -3, R + 0.5, SUMMIT + 5, 3, hx("#495057"), sides="r")
    sc.faces(F + door)
    nlon, nlat = 28, 7; built = int(nlat * clamp(k * 1.3)); G = []
    for j in range(nlat):
        if j >= built: break
        t0, t1 = (math.pi / 2) * j / nlat, (math.pi / 2) * (j + 1) / nlat
        for i in range(nlon):
            a0, a1 = TAU * i / nlon + rot, TAU * (i + 1) / nlon + rot
            mid = ((i + 0.5) / nlon) % 1
            if slit > 0 and (mid < 0.06 * slit or mid > 1 - 0.06 * slit) and j >= 1: continue
            def P(a, t): return V(R * math.cos(t) * math.cos(a), cy + R * math.sin(t), R * math.cos(t) * math.sin(a))
            pts = [P(a0, t0), P(a1, t0), P(a1, t1), P(a0, t1)] if j < nlat - 1 else [P(a0, t0), P(a1, t0), V(0, cy + R, 0)]
            f = Face(pts, jitter(DOME, i * 3 + j, 0.015), spec=0.6)
            if dot(f.n, f_ctr(f) - V(0, cy, 0)) < 0: f.V = f.V[::-1]; f.n = -f.n
            G.append(f)
    if slit > 0 and built >= nlat:                    # the shutter rails either side of the slit
        for sg in (-1, 1):
            a = rot + sg * TAU * 0.06 * slit
            sc.line3([V(R * 1.01 * math.cos(t) * math.cos(a), cy + R * 1.01 * math.sin(t), R * 1.01 * math.cos(t) * math.sin(a)) for t in [math.pi / 2 * q / 10 for q in range(1, 11)]], hx("#adb5bd"), 0.8, 1.0)
    sc.faces(G)
    if s["chill"]:
        for q in range(14):
            rr = random.Random(q); ph = (T * 0.4 + rr.random()) % 1; a = rr.uniform(0, TAU)
            Pp = V(20 * math.cos(a), SUMMIT + 2 + ph * 4, 20 * math.sin(a))
            sc.sprite(Pp, lambda c_, sx, sy, sp, ph=ph: ell(c_, sx, sy, min(30, (1 + 3 * ph) * sp), fill=hx("#bde0fe"), line=None, a=0.5 * (1 - ph)), bias=-2)
def summit_buildings(sc, s, T):
    if s["site"] <= 0: return
    n = s["night"]; F = []
    F += box(-90, SUMMIT, 40, -50, SUMMIT + 8, 70, hx("#f8f9fa"), sides="tfklr", tex={"f": win_tex(6, 1, lit=n), "r": win_tex(4, 1, lit=n)})
    F += box(50, SUMMIT, -80, 80, SUMMIT + 6, -55, hx("#e9ecef"), sides="tfklr", tex={"f": win_tex(4, 1, lit=n), "l": win_tex(3, 1, lit=n)})
    for (x, z) in ((-70, -60), (70, 50)):              # two smaller domes
        F += cyl(x, SUMMIT, z, 8, 7, hx("#e9ecef"), n=16) + sphere(x, SUMMIT + 7, z, 8.3, DOME, nu=16, nv=6)
    sc.faces(grow(F, SUMMIT, s["site"]))
    G = [Face([V(-100, SUMMIT + 0.05, -100), V(-100, SUMMIT + 0.05, 100), V(100, SUMMIT + 0.05, 100), V(100, SUMMIT + 0.05, -100)], hx("#b5a28f"), outline=False, bias=5)]
    sc.ground(G)
def grow(F, base_y, k):
    if k >= 1: return F
    return xform(F, lambda p: V(p[0], base_y + (p[1] - base_y) * max(0.02, k), p[2]))
def crane_seg(sc, s, T):
    if not s["crane"]: return
    x, z, h = -60, 30, 70
    sc.faces(box(x - 1.3, SUMMIT, z - 1.3, x + 1.3, SUMMIT + h, z + 1.3, YEL, sides="fklr", tex={q: stripe_tex(14, (0.3, 0.25, 0), 0.5) for q in "fklr"}))
    hx_, hz_ = 0, 0; sc.line3([V(x, SUMMIT + h, z), V(14, SUMMIT + h, -4)], YEL, 1.1, 1.0)
    yb = SUMMIT + 40 - 18 * ((T * 0.25) % 1)
    sc.line3([V(6, SUMMIT + h, -2), V(6, yb, -2)], (0.2, 0.2, 0.22), 0.12, 1.0)
    sc.faces(_fixo([Face([V(6 + 2 * math.cos(TAU * e / 6), yb, -2 + 2 * math.sin(TAU * e / 6)) for e in range(6)], GLASS, double=True)]))

# ------------------------------------------------------------------ factory set
def factory(sc, s, T, nm, lt):
    G = []
    for i in range(-6, 6):
        for j in range(-6, 6):
            x0, z0 = i * 12, j * 12
            G.append(Face([V(x0, 0, z0), V(x0, 0, z0 + 12), V(x0 + 12, 0, z0 + 12), V(x0 + 12, 0, z0)], jitter((0.62, 0.63, 0.66), i * 7 + j, 0.02), outline=False))
    for (x0, z0, x1, z1) in ((-72, -72, 72, -71), (-72, 71, 72, 72), (-72, -72, -71, 72), (71, -72, 72, 72)):
        G += box(x0, 0, z0, x1, 34, z1, (0.8, 0.82, 0.86), sides="fklr", tex={q: stripe_tex(10, (0.5, 0.52, 0.56), 0.3, vert=True) for q in "fklr"})
    sc.ground(G)
    sc.faces(box(-72, 28, -6, 72, 30.5, 6, YEL) + box(-72, 28, -72, -68, 30.5, 72, (0.5, 0.5, 0.55)) + box(68, 28, -72, 72, 30.5, 72, (0.5, 0.5, 0.55)))
    if nm in ("cast", "cool"):
        # the spinning furnace: a round oven, glowing glass inside, lid lifted in "cast"
        spin = T * (1.4 if nm == "cast" else 0.08)
        F = cyl(0, 0, 0, 13, 6, hx("#6c757d"), n=28, caps=False)
        for f in F: f.tex = stripe_tex(2, (0.25, 0.25, 0.28), 0.4)
        sc.faces(F)
        for q in range(12):                            # bolts that show the rotation
            a = spin + TAU * q / 12; sc.faces(box(13.1 * math.cos(a) - 0.6, 2, 13.1 * math.sin(a) - 0.6, 13.1 * math.cos(a) + 0.6, 4, 13.1 * math.sin(a) + 0.6, YEL))
        heat = 1.0 if nm == "cast" else clamp(1 - lt / 6)
        glass = lc(hx("#ffb347"), GLASS, 1 - heat) if nm == "cast" else lc(hx("#ff9a3c"), GLASS, clamp(lt / 7))
        rings = []
        for rr_ in range(5):
            r0, r1 = 11 * rr_ / 5, 11 * (rr_ + 1) / 5
            for q in range(24):
                a0, a1 = TAU * q / 24 + spin, TAU * (q + 1) / 24 + spin
                y0, y1 = 6.2 + r0 * r0 / 60, 6.2 + r1 * r1 / 60
                pts = [V(r0 * math.cos(a0), y0, r0 * math.sin(a0)), V(r1 * math.cos(a0), y1, r1 * math.sin(a0)), V(r1 * math.cos(a1), y1, r1 * math.sin(a1)), V(r0 * math.cos(a1), y0, r0 * math.sin(a1))]
                f = Face(pts if r0 > 0 else [pts[0], pts[1], pts[2]], jitter(glass, q + rr_ * 5, 0.03), emis=0.75 * heat + 0.1, outline=False)
                if f.n[1] < 0: f.V = f.V[::-1]; f.n = -f.n
                rings.append(f)
        sc.faces(rings)
        lid_y = 30 if nm == "cast" else 7.5
        sc.faces(cyl(0, lid_y, 0, 13.5, 2.5, hx("#495057"), n=28))
        sc.line3([V(0, lid_y + 2.5, 0), V(0, 30, 0)], (0.2, 0.2, 0.22), 0.3, 1.0)
        if heat > 0.05:
            sc.sprite(V(0, 9, 0), lambda c_, sx, sy, sp: glow(c_, sx, sy, min(500, 14 * sp), hx("#ff8c00"), 0.55 * heat), bias=-3)
    else:
        coated = s["coated"]
        # finished mirror on its cell; honeycomb back visible from the side
        R = 11; F = cyl(0, 0, 0, 12, 4, hx("#495057"), n=28, caps=False) + cyl(0, 4, 0, R + 0.3, 2, lc(GLASS, MIRROR, coated), n=28, caps=False)
        sc.faces(F)
        M = []
        for rr_ in range(6):
            r0, r1 = R * rr_ / 6, R * (rr_ + 1) / 6
            for q in range(28):
                a0, a1 = TAU * q / 28, TAU * (q + 1) / 28
                y0, y1 = 6 + r0 * r0 / 70, 6 + r1 * r1 / 70
                pts = [V(r0 * math.cos(a0), y0, r0 * math.sin(a0)), V(r1 * math.cos(a0), y1, r1 * math.sin(a0)), V(r1 * math.cos(a1), y1, r1 * math.sin(a1)), V(r0 * math.cos(a1), y0, r0 * math.sin(a1))]
                if coated:                             # mirror: reflect the hall (bright band) + sky glint
                    ref = 0.5 + 0.5 * math.sin(a0 * 2 + T * 0.6); col = lc((0.72, 0.78, 0.86), (0.98, 0.99, 1.0), ref * (r0 / R))
                else: col = jitter(GLASS, q + rr_ * 3, 0.03)
                f = Face(pts if r0 > 0 else [pts[0], pts[1], pts[2]], col, spec=1.6 if coated else 0.4, emis=0.35 if coated else 0.0, outline=not coated)
                if f.n[1] < 0: f.V = f.V[::-1]; f.n = -f.n
                M.append(f)
        sc.faces(M)
        if nm == "polish":
            a = T * 0.9; px, pz = 7 * math.cos(a), 7 * math.sin(a * 1.3)
            sc.faces(box(-20, 0, -2, -17, 24, 2, YEL) + box(17, 0, -2, 20, 24, 2, YEL) + box(-20, 24, -2, 20, 27, 2, YEL))
            sc.line3([V(px, 24, pz * 0.2), V(px, 9, pz)], STEEL, 0.6, 1.0)
            sc.faces(cyl(px, 6.4 + (px * px + pz * pz) / 70, pz, 2.4, 1.2, hx("#2a9d8f"), n=12))
            for q in range(5):                           # laser measuring beams from the test tower
                rr = random.Random(q + int(T * 3)); tx, tz = rr.uniform(-9, 9), rr.uniform(-9, 9)
                sc.line3([V(0, 33, 0), V(tx, 6.3 + (tx * tx + tz * tz) / 70, tz)], RED, 0.12, 0.85, bias=-2)
            sc.faces(box(-1.5, 31, -1.5, 1.5, 34, 1.5, (0.2, 0.2, 0.25)))
        if nm == "coat":
            k = clamp(lt / 2.0)
            bell = sphere(0, 4, 0, 14, (0.7, 0.72, 0.78), nu=20, nv=10, sy=0.9)
            bell = [f for f in bell if f_ctr(f)[1] > 4]
            for f in bell: f.alpha = 0.45; f.V = [V(p[0], p[1] + 18 * (1 - k), p[2]) for p in f.V]
            sc.faces(bell)
            if k >= 1:
                for q in range(18):
                    rr = random.Random(q); ph = (T * 0.8 + rr.random()) % 1; a = rr.uniform(0, TAU); r = rr.uniform(0, 10)
                    sc.sprite(V(r * math.cos(a), 16 - ph * 9, r * math.sin(a)), lambda c_, sx, sy, sp: ell(c_, sx, sy, min(12, max(2, 0.5 * sp)), fill=hx("#c77dff"), line=None, a=0.8), bias=-1)
        if nm == "shiny":
            for q in range(6):
                rr = random.Random(q); ph = (T * 0.9 + rr.random()) % 1; a = rr.uniform(0, TAU); r = rr.uniform(2, 10)
                sc.sprite(V(r * math.cos(a), 6.5 + r * r / 70, r * math.sin(a)), lambda c_, sx, sy, sp, ph=ph: sparkle(c_, sx, sy, min(40, 3 * sp) * math.sin(math.pi * ph)), bias=-2)
def sparkle(c, x, y, s):
    if s <= 1: return
    c.set_source_rgba(1, 1, 1, 0.95)
    c.move_to(x, y - s); c.line_to(x + s * 0.18, y - s * 0.18); c.line_to(x + s, y); c.line_to(x + s * 0.18, y + s * 0.18); c.line_to(x, y + s)
    c.line_to(x - s * 0.18, y + s * 0.18); c.line_to(x - s, y); c.line_to(x - s * 0.18, y - s * 0.18); c.close_path(); c.fill()

# ------------------------------------------------------------------ night sky
STARS = [(random.Random(k).uniform(0, TAU), math.asin(random.Random(k * 7 + 1).uniform(0.02, 1)), random.Random(k * 3).uniform(0.6, 2.4)) for k in range(700)]
def night_sky(c, T, a=1.0):
    g = cairo.LinearGradient(0, 0, 0, VH); g.add_color_stop_rgb(0, 0.02, 0.03, 0.09); g.add_color_stop_rgb(0.55, 0.05, 0.07, 0.18); g.add_color_stop_rgb(1, 0.18, 0.12, 0.26)
    c.set_source(g); c.paint()
    for k, (az, el, sz) in enumerate(STARS):
        d = V(math.cos(el) * math.cos(az), math.sin(el), math.cos(el) * math.sin(az))
        p = cam.proj(cam.p + d * 8000)
        if not p: continue
        tw = 0.65 + 0.35 * math.sin(T * 3 + k)
        c.set_source_rgba(1, 1, 0.95, a * tw); c.arc(p[0], p[1], sz, 0, TAU); c.fill()
    for q in range(90):                                 # milky way band
        u = q / 89; az = 0.6 + u * 2.6; el = 0.35 + 0.6 * math.sin(u * math.pi)
        d = V(math.cos(el) * math.cos(az), math.sin(el), math.cos(el) * math.sin(az)); p = cam.proj(cam.p + d * 8000)
        if p: glow(c, p[0], p[1], 90, (0.65, 0.6, 0.9), 0.06 * a)
def galaxy(c, x, y, s, rot, col=(0.85, 0.8, 1.0), a=1.0):
    glow(c, x, y, s * 1.6, col, 0.35 * a)
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(1, 0.45)
    for arm in range(2):
        for k in range(60):
            t = k / 60 * 3.2; r = s * (0.1 + t / 3.2); ang = t * 1.9 + arm * math.pi
            c.set_source_rgba(*col, a * (1 - k / 70)); c.arc(r * math.cos(ang), r * math.sin(ang), max(1, s * 0.07 * (1 - k / 80)), 0, TAU); c.fill()
    c.restore(); ell(c, x, y, s * 0.18, fill=(1, 0.95, 0.8), line=None, a=a)

# ------------------------------------------------------------------ state
BUILD = ["mountain", "road", "cast", "cool", "polish", "coat", "shiny", "segments", "mount", "dome", "chill", "laser", "adaptive", "wiggle", "galaxies"]
def state(nm, i, lt):
    D = TL[i][1] - TL[i][0]; u = clamp(lt / max(0.5, D * 0.85))
    s = dict(site=1, tel=1, segs=1, coated=1, truss=1, alt=0.55, az=0.6, oil=0, dome=1, dome_rot=math.pi / 2 - 0.6, slit=1, laser=0, chill=0, night=0,
             clouds=1, trucks=0, city=0, crane=0, gold=0)
    if nm in BUILD:
        k = BUILD.index(nm)
        if k <= BUILD.index("segments"): s.update(dome=0, truss=0, tel=0, segs=0)
        if nm == "mountain": s.update(site=0, city=1)
        if nm == "road": s.update(site=0, trucks=1)
        if nm in FACTORY_LINES: s["coated"] = 1 if nm == "shiny" else 0
        if nm == "coat": s["coated"] = clamp((lt - 3.0) / 1.0)
        if nm == "segments": s.update(tel=1, segs=clamp(u * 1.1), crane=1, alt=0.0, az=0.0)
        if nm == "mount": s.update(dome=0, oil=1, alt=lerp(0.0, 0.7, ease(u)), az=lerp(0, 1.6, ease(u)))
        if nm == "dome": s.update(dome=clamp(u * 1.2), slit=ease(clamp(u * 2 - 1)), alt=0.7, dome_rot=math.pi / 2 - 1.6 + 0.3 * (1 - u), az=1.6 - 0.3 * (1 - u))
        if nm == "chill": s.update(slit=0, chill=1, alt=0.0, az=1.6)
        if nm in ("laser", "adaptive", "wiggle", "galaxies"): s.update(night=1, laser=1 if nm != "galaxies" else 0.0, alt=0.35, az=1.6, dome_rot=math.pi / 2 - 1.6, clouds=1)
    if nm in ("hook", "outro", "cta", "sub"):
        s.update(night=1, laser=1, alt=0.35, az=1.6, dome_rot=math.pi / 2 - 1.6)
    if nm in ("galaxies",): s["laser"] = 1
    return s

# ------------------------------------------------------------------ cameras
def cams(nm, i, lt, s):
    D = TL[i][1] - TL[i][0]; u = clamp(lt / max(1.0, D))
    S0 = SUMMIT
    C = {
        "hook": (V(0, S0 + 10, 0), 1.6 + 0.4 * u, 0.12 + 0.04 * u, 150 - 20 * u),
        "mountain": (V(0, S0 * 0.4, 0), 0.6 + 0.3 * u, 0.18, 1500 - 300 * u),
        "road": (V(300, 80, 300), 0.9 + 0.2 * u, 0.45, 800),
        "cast": (V(0, -2, 0), 0.5 + 0.4 * u, 0.62, 52),
        "cool": (V(0, -4, 0), 1.2 + 0.2 * u, 0.6, 50),
        "polish": (V(0, 0, 0), 2.0 + 0.4 * u, 0.55, 50),
        "coat": (V(0, 2, 0), 2.8 + 0.3 * u, 0.4, 56),
        "shiny": (V(0, 4, 0), 3.4 + 0.3 * u, 0.85, 34),
        "segments": (V(0, S0 + 6, 0), 0.4 + 0.4 * u, 0.62, 80),
        "mount": (V(0, S0 + 10, 0), 2.2 + 0.4 * u, 0.25, 85),
        "dome": (V(0, S0 + 2, 0), 3.0 + 0.5 * u, 0.3, 140),
        "chill": (V(0, S0, 0), 4.0 + 0.2 * u, 0.3, 120),
        "laser": (V(0, S0 + 70, 0), 0.2 + 0.2 * u, -0.28, 170),
        "adaptive": (V(0, S0 + 10, 0), 2.3 + 0.2 * u, 0.1, 130),
        "wiggle": (V(0, S0 + 10, 0), 2.5 + 0.2 * u, 0.1, 130),
        "galaxies": (V(0, S0 + 60, 0), 1.6 + 0.2 * u, -0.25, 140),
    }
    if nm in C: return C[nm]
    tt = TL[i][0] - TL[IDX["outro"]][0] + lt
    return (V(0, S0 + 20, 0), 1.6 + 0.02 * tt, 0.05 + 0.002 * tt, 170)

# ------------------------------------------------------------------ 2D overlays
def hair_inset(c, lt, i, words):
    a = prog(lt, wat(words, "thousand") - 0.2, 0.35)
    if a <= 0: return
    panel(c, 140, 990, VW - 280, 230, a)
    rrect(c, 200, 1060, VW - 400, 40, 20, fill=hx("#6d4c41"), lw=4, a=a); text(c, "HAIR", 250, 1130, 30, OUT, font=FONT_T, bold=False, a=a, anchor="l")
    rrect(c, 200, 1160, (VW - 400) / 12, 6, 3, fill=RED, line=None, a=a); text(c, "BUMPS: 1000x THINNER", VW / 2 + 60, 1165, 30, RED, font=FONT_T, bold=False, a=a)
def temp_inset(c, lt, i, T, words):
    a = prog(lt, F_(i, 0.1), 0.4)
    if a <= 0: return
    x0, y0, w, h = 160, 920, VW - 320, 300
    panel(c, x0, y0, w, h, a)
    v = 1 - clamp(lt / F_(i, 0.85))
    rrect(c, x0 + 80, y0 + 40, 60, h - 80, 30, fill=WHITE, lw=5, a=a)
    rrect(c, x0 + 90, y0 + 40 + (h - 80) * (1 - v * 0.9 - 0.08), 40, (h - 80) * (v * 0.9 + 0.08) - 10, 20, fill=lc(hx("#4cc9f0"), RED, v), line=None, a=a)
    months = int(lerp(0, 3, 1 - v))
    text(c, f"{1150 - int(1130 * (1 - v))} °C", x0 + 420, y0 + 110, 90, lc(hx("#118ab2"), RED, v), font=FONT_T, bold=False, a=a, stroke=OUT, sw=6)
    text(c, f"MONTH {months + 1}", x0 + 420, y0 + 215, 50, OUT, font=FONT_T, bold=False, a=a)
def profile_inset(c, lt, i, T):
    a = prog(lt, F_(i, 0.3), 0.4)
    if a <= 0: return
    x0, y0, w, h = 140, 950, VW - 280, 270
    panel(c, x0, y0, w, h, a)
    sm = clamp((lt - F_(i, 0.35)) / F_(i, 0.5))
    c.set_source_rgba(*hx("#4cc9f0"), a); c.set_line_width(8); c.move_to(x0 + 40, y0 + 80)
    for q in range(81):
        X = x0 + 40 + q * (w - 80) / 80; base = y0 + 80 + 90 * ((q - 40) / 40) ** 2 * -1 + 90
        c.line_to(X, base + (1 - sm) * 14 * math.sin(q * 1.3) * math.sin(q * 0.37))
    c.stroke()
    text(c, "SHAPE CHECK", VW / 2, y0 + h - 35, 32, OUT, font=FONT_T, bold=False, a=a)
    if sm > 0.95: check(c, x0 + w - 70, y0 + 60, 36, True, a)
def honey_inset(c, lt, i, T):
    a = prog(lt, F_(i, 0.3), 0.4)
    if a <= 0: return
    cx, cy = VW / 2, 1110
    panel(c, 260, 940, VW - 520, 320, a)
    n = int(len(HEX) * clamp((lt - F_(i, 0.3)) / F_(i, 0.5)))
    for k, (q, r) in enumerate(HEX[:n]):
        x = cx + 22 * 1.5 * q; y = cy + 22 * math.sqrt(3) * (r + q / 2)
        poly(c, [(x + 21 * math.cos(TAU * e / 6), y + 21 * math.sin(TAU * e / 6)) for e in range(6)], fill=MIRROR, lw=3, a=a)
def am_inset(c, lt, i, T, wiggle=False):
    a = prog(lt, F_(i, 0.15) if not wiggle else 0.0, 0.4)
    if a <= 0: return
    x0, y0, w, h = 120, 910, VW - 240, 330
    panel(c, x0, y0, w, h, a)
    fix = clamp((lt - F_(i, 0.4)) / F_(i, 0.3)) if not wiggle else clamp(lt / F_(i, 0.6))
    for side in (0, 1):
        cx = x0 + w * (0.27 + 0.46 * side); cy = y0 + 150
        ell(c, cx, cy, 120, fill=(0.03, 0.04, 0.1), lw=5, a=a)
        k = 1 if side == 0 else (1 - fix)
        r = random.Random(int(T * 12) + side)
        for q in range(9 if k > 0.1 else 1):
            ox, oy = (r.uniform(-28, 28) * k, r.uniform(-28, 28) * k) if k > 0.1 else (0, 0)
            glow(c, cx + ox, cy + oy, 30 + 10 * k, (1, 0.95, 0.8), 0.25 if k > 0.1 else 0.8)
        if k <= 0.1: ell(c, cx, cy, 9, fill=WHITE, line=None, a=a)
        text(c, "TWINKLE" if side == 0 else ("SHARP!" if fix > 0.9 else "FIXING..."), cx, y0 + h - 30, 34, OUT, font=FONT_T, bold=False, a=a)
    arrow2d(c, VW / 2, y0 + 150, 50, GREEN, 0, a=a)
def dm_inset(c, lt, i, T):
    a = prog(lt, F_(i, 0.15), 0.4)
    if a <= 0: return
    x0, y0, w, h = 140, 930, VW - 280, 300
    panel(c, x0, y0, w, h, a)
    c.set_source_rgba(*hx("#c0c8d6"), a); c.set_line_width(14); c.move_to(x0 + 60, y0 + 120)
    for q in range(41):
        X = x0 + 60 + q * (w - 120) / 40; c.line_to(X, y0 + 120 + 10 * math.sin(q * 0.8 + T * 14) * math.sin(T * 9 + q * 0.3))
    c.stroke()
    for q in range(12):
        X = x0 + 80 + q * (w - 160) / 11; L = 70 + 10 * math.sin(q * 0.8 + T * 14)
        rrect(c, X - 8, y0 + 135, 16, L, 4, fill=hx("#457b9d"), lw=2, a=a)
    text(c, "HUNDREDS OF TIMES A SECOND", VW / 2, y0 + h - 35, 32, OUT, font=FONT_T, bold=False, a=a)
def overlays(c, T, i, lt, nm, s):
    words = META[i]["words"]
    def at(k): return words[min(k, len(words) - 1)][1]
    STEPS = {"mountain": (1, "A DARK MOUNTAIN"), "road": (2, "A ROAD TO THE TOP"), "cast": (3, "A SPINNING OVEN"), "cool": (4, "COOL... SLOWLY"),
             "polish": (5, "POLISH FOR YEARS"), "coat": (6, "MAKE IT SHINE"), "shiny": (6, "MAKE IT SHINE"), "segments": (7, "MIRROR PIECES"),
             "mount": (8, "A GIANT FRAME"), "dome": (9, "A SPINNING DOME"), "chill": (10, "COOL THE DOME"), "laser": (11, "A LASER STAR"),
             "adaptive": (12, "A BENDY MIRROR"), "wiggle": (12, "A BENDY MIRROR")}
    if nm in STEPS: stepper(c, STEPS[nm][0], STEPS[nm][1], lt if nm not in ("shiny", "wiggle") else 1.0)
    if nm == "hook":
        title(c, "HOW TO BUILD A", VW / 2, 230, 74, WHITE, pop=prog(lt, 0.0, 0.4))
        title(c, "GIANT", VW / 2, 345, 120, GOLD, pop=prog(lt, 0.15, 0.4)); title(c, "TELESCOPE", VW / 2, 460, 110, GOLD, pop=prog(lt, 0.25, 0.4))
        p = prog(lt, wat(words, "house"), 0.35)
        if p > 0: label(c, "MIRROR > A HOUSE", VW / 2, 900, 54, col=WHITE, bg=BLUE, pop=p)
        hair_inset(c, lt, i, words)
    elif nm == "mountain":
        p = prog(lt, wat(words, "clouds"), 0.35)
        if p > 0: label(c, "ABOVE THE CLOUDS", VW / 2, 1130, 52, col=WHITE, bg=BLUE, pop=p)
        p = prog(lt, wat(words, "desert"), 0.35)
        if p > 0: label(c, "DRY DESERT", VW / 2, 1220, 52, col=OUT, bg=GOLD, pop=p)
    elif nm == "road":
        p = prog(lt, wat(words, "slowly"), 0.35)
        if p > 0: label(c, "VERY SLOWLY!", VW / 2, 1220, 56, col=WHITE, bg=RED, pop=p)
    elif nm == "cast":
        p = prog(lt, wat(words, "spinning"), 0.35)
        if p > 0: label(c, "SPINS INTO A BOWL", VW / 2, 1220, 54, col=OUT, bg=GOLD, pop=p)
    elif nm == "cool": temp_inset(c, lt, i, T, words)
    elif nm == "polish": profile_inset(c, lt, i, T)
    elif nm == "coat":
        p = prog(lt, wat(words, "aluminum"), 0.35)
        if p > 0: label(c, "THIN ALUMINUM LAYER", VW / 2, 1220, 52, col=OUT, bg=GOLD, pop=p)
    elif nm == "shiny":
        p = prog(lt, 0.2, 0.3)
        if p > 0: title(c, "SHINY BOWL!", VW / 2, 1180, 100, GOLD, pop=p)
    elif nm == "segments": honey_inset(c, lt, i, T)
    elif nm == "mount":
        p = prog(lt, wat(words, "oil"), 0.35)
        if p > 0: label(c, "GLIDES ON OIL", VW / 2, 1220, 56, col=OUT, bg=GOLD, pop=p)
    elif nm == "dome":
        p = prog(lt, wat(words, "slit"), 0.35)
        if p > 0: label(c, "THE SLIT OPENS", VW / 2, 1220, 56, col=WHITE, bg=BLUE, pop=p)
    elif nm == "chill":
        p = prog(lt, wat(words, "cooled"), 0.35)
        if p > 0: label(c, "INSIDE = NIGHT COLD", VW / 2, 1220, 54, col=WHITE, bg=BLUE, pop=p)
    elif nm == "laser":
        p = prog(lt, wat(words, "laser"), 0.35)
        if p > 0: label(c, "A FAKE STAR!", VW / 2, 1220, 60, col=OUT, bg=GOLD, pop=p)
    elif nm == "adaptive": dm_inset(c, lt, i, T)
    elif nm == "wiggle":
        am_inset(c, lt + 2, i, T, wiggle=True)
        p = prog(lt, 0.1, 0.3)
        if p > 0: title(c, "NO MORE WIGGLE!", VW / 2, 820, 88, GOLD, pop=p)
    elif nm == "galaxies":
        p = prog(lt, wat(words, "galaxies") - 0.2, 0.5)
        if p > 0:
            for q, (x, y, sz) in enumerate(((300, 700, 90), (790, 840, 70), (560, 1080, 120))):
                galaxy(c, x, y, sz * pop_k(clamp(p * 1.5 - q * 0.2)), 0.5 + q + T * 0.05, col=[(0.85, 0.8, 1.0), (1, 0.85, 0.7), (0.7, 0.85, 1.0)][q])
        p = prog(lt, wat(words, "billions"), 0.35)
        if p > 0: label(c, "BILLIONS OF LIGHT YEARS", VW / 2, 1240, 52, col=WHITE, bg=BLUE, pop=p)
    elif nm == "outro":
        title(c, "GIANT TELESCOPE", VW / 2, 250, 96, GOLD, pop=prog(lt, 0.0, 0.4))
        items = [("A DARK MOUNTAIN", "dark"), ("A PERFECT MIRROR", "perfect"), ("A SPINNING DOME", "spinning")]
        for k, (t_, key) in enumerate(items):
            p = prog(lt, wat(words, key), 0.3)
            if p <= 0: continue
            y = 430 + k * 110; check(c, 170, y, 36 * pop_k(p), True); text(c, t_, 225, y, 58, WHITE, font=FONT_T, anchor="l", bold=False, stroke=OUT, sw=9, a=p)
    elif nm == "cta":
        cta_vertical(c, T, lt, words, "ATOM SMASHER", "MARS BASE", "a machine that smashes atoms", "a base on Mars",
                     widx(words, "giant") - 2, widx(words, "base") - 2, widx(words, "or"), widx(words, "tell"))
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
    night = s["night"]
    if nm in FACTORY_LINES:
        g = cairo.LinearGradient(0, 0, 0, VH); g.add_color_stop_rgb(0, 0.32, 0.34, 0.4); g.add_color_stop_rgb(1, 0.62, 0.64, 0.7); c.set_source(g); c.paint()
        sc = Scene(cam, light=(-0.3, 0.9, 0.4), amb=0.62, fog=(0.6, 0.62, 0.68), fog_d=0.002, shadow_a=0.2)
        factory(sc, s, T, nm, lt)
    else:
        if night:
            night_sky(c, T)
            sc = Scene(cam, light=(-0.4, 0.7, 0.5), amb=0.55, fog=(0.08, 0.09, 0.2), fog_d=0.0004, sun=(0.45, 0.5, 0.75), shadow_a=0.0)
        else:
            top, mid, hor = (0.12, 0.35, 0.8), (0.42, 0.65, 0.93), (0.88, 0.85, 0.8)
            sun = (-0.45, 0.62, 0.6)
            sky(c, cam, top, mid, hor, sun_dir=sun); clouds(c, cam, T, a=0.6)
            sc = Scene(cam, light=sun, amb=0.52, fog=hor, fog_d=0.00025, sun=(1.0, 0.96, 0.88), shadow_a=0.22)
        mountain(sc, T, s); summit_buildings(sc, s, T); telescope(sc, s, T); dome(sc, s, T); crane_seg(sc, s, T)
    sc.render(c)
    if night and nm not in FACTORY_LINES and nm in ("hook", "outro", "cta", "sub", "laser", "galaxies"):
        p = cam.proj(V(0, SUMMIT + 30, 0))
        if p: glow(c, p[0], p[1], 120, (1.0, 0.75, 0.35), 0.18)
    vignette(c, 0.3)
    overlays(c, T, i, lt, nm, s)

if __name__ == "__main__":
    main(frame)
