"""How to Build a Canal Lock - vertical 3D explainer (1080x1920).   AUDIO=<dir> python3 canal.py stills all 0.6 | render"""
import os, sys
os.environ.setdefault("ENGINE_SIZE", "1080x1920")
HERE = os.path.dirname(os.path.abspath(__file__)); EXPL = os.path.dirname(HERE); ROOT = os.path.dirname(EXPL)
sys.path.insert(0, ROOT); sys.path.insert(0, EXPL); sys.path.insert(0, HERE)
from engine import *
from engine import _bil
from world import sky, mountains, clouds, vignette, sun_rays
from cta import like_sub
from common2d import stepper, check, bolt, panel, cta_vertical, widx, wat
from script import LINES
AUDIO = os.environ.get("AUDIO", "/tmp/claude-0/s/512809031977/scratchpad/canal/audio")

NAMES = [l[2] for l in LINES]
PAD = {i: 0.45 for i in range(len(LINES))}
for nm in ("hook", "idea", "fill", "bath", "next", "lake", "outro", "cta"): PAD[NAMES.index(nm)] = 0.8
PAD[len(LINES) - 1] = 2.5
META, TL, TOTAL, ORDER = setup(LINES, os.path.join(AUDIO, "lines.json"), PAD, start=0.4)
IDX = {n: k for k, n in enumerate(ORDER)}
cam = Cam(fov=60)
SUB_Y = VH - 560

# ------------------------------------------------------------------ palette / layout
WATER = hx("#2b8fb5"); WATER_D = hx("#1d6f93"); CONC = (0.8, 0.79, 0.76); CONC_D = (0.62, 0.62, 0.62); EARTH = hx("#a47551"); EARTH_D = hx("#7f5539")
GRASS = hx("#7cbf5f"); GATE = hx("#5c4a3a"); STEEL = (0.86, 0.87, 0.9); YEL = hx("#ffc300"); RED = hx("#e63946")
LV = [0.0, 8.7, 17.4, 26.1]                         # water levels: lower approach, chamber tops ... upper lake (26 m climb)
XG = [-180.0, -60.0, 60.0, 180.0]                   # gate lines
HW = 18.0                                           # half width of the chambers
TOPS = [3.0, LV[1] + 3, LV[2] + 3, LV[3] + 3, LV[3] + 3]   # ground level beside: approach, C1, C2, C3, upper
SEGX = [(-900, XG[0]), (XG[0], XG[1]), (XG[1], XG[2]), (XG[2], XG[3]), (XG[3], 330)]
def floor_y(k): return [LV[0] - 13, LV[0] - 13, LV[1] - 13, LV[2] - 13, LV[3] - 13][k]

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
def panel_tex(nu, nv, a=0.18):
    def fn(c, S, f, depth):
        size = max(abs(S[0][0] - S[2][0]), abs(S[0][1] - S[2][1]))
        if size < 14: return
        c.set_source_rgba(0.25, 0.25, 0.28, a); c.set_line_width(1.0)
        for j in range(1, nu): c.move_to(*_bil(S, j / nu, 0)); c.line_to(*_bil(S, j / nu, 1))
        for j in range(1, nv): c.move_to(*_bil(S, 0, j / nv)); c.line_to(*_bil(S, 1, j / nv))
        c.stroke()
        c.set_source_rgba(0.35, 0.45, 0.3, 0.35)                      # algae line low on the wall
        c.move_to(*_bil(S, 0, 0.85)); c.line_to(*_bil(S, 1, 0.85)); c.line_to(*_bil(S, 1, 1)); c.line_to(*_bil(S, 0, 1)); c.close_path(); c.fill()
    return fn
def dots_tex(seed, n, col, a=0.5, rmax=90):
    def fn(c, S, f, depth):
        size = max(abs(S[0][0] - S[2][0]), abs(S[0][1] - S[2][1]))
        if size < 12: return
        r = random.Random(seed); rad = min(4.0, max(0.8, size / rmax)); c.set_source_rgba(*col, a)
        for k in range(int(min(n, size * 0.6))):
            x, y = _bil(S, r.random(), r.random()); c.arc(x, y, rad * r.uniform(0.6, 1.3), 0, TAU); c.fill()
    return fn
def win_tex(nu, nv, col=(0.2, 0.35, 0.55), a=0.55):
    def fn(c, S, f, depth):
        size = max(abs(S[0][0] - S[2][0]), abs(S[0][1] - S[2][1]))
        if size < 10: return
        c.set_source_rgba(*col, a)
        for j in range(nu):
            for k in range(nv):
                q = [_bil(S, (j + 0.2) / nu, (k + 0.25) / nv), _bil(S, (j + 0.8) / nu, (k + 0.25) / nv), _bil(S, (j + 0.8) / nu, (k + 0.7) / nv), _bil(S, (j + 0.2) / nu, (k + 0.7) / nv)]
                c.move_to(*q[0]); [c.line_to(*p) for p in q[1:]]; c.close_path()
        c.fill()
    return fn

# ------------------------------------------------------------------ static landscape
_S = {}
def land_static():
    if _S: return _S
    G = []
    # sea / lower lake beyond the approach and the hills
    G.append(Face([V(-4000, 0, -4000), V(-4000, 0, 4000), V(-900, 0, 4000), V(-900, 0, -4000)], WATER_D, outline=False, spec=0.5))
    G.append(Face([V(-4000, -0.5, -4000), V(-4000, -0.5, 4000), V(4000, -0.5, 4000), V(4000, -0.5, -4000)], hx("#6aa84f"), outline=False, bias=-5))
    for k, (x0, x1) in enumerate(SEGX):              # terraces either side of the canal
        top = TOPS[k]
        for sg in (-1, 1):
            z0, z1 = (HW, 420) if sg > 0 else (-420, -HW)
            for zz in range(4):
                za, zb = z0 + (z1 - z0) * zz / 4, z0 + (z1 - z0) * (zz + 1) / 4
                G.append(Face([V(x0, top, za), V(x0, top, zb), V(x1, top, zb), V(x1, top, za)], jitter(GRASS, k * 9 + zz + sg, 0.03), outline=False, bias=10,
                              tex=dots_tex(k * 31 + zz, 40, (0.35, 0.55, 0.3), 0.4)))
        if k > 0:                                    # grassy slope (riser) between terraces
            lo = TOPS[k - 1]
            for sg in (-1, 1):
                z0, z1 = (HW, 420) if sg > 0 else (-420, -HW)
                G.append(Face([V(x0 - 25, lo, z0), V(x0 - 25, lo, z1), V(x0, top, z1), V(x0, top, z0)], jitter(GRASS, k * 5, 0.05), outline=False, bias=10))
    # upper lake (made by a dam), with banks
    G.append(Face([V(330, LV[3], -420), V(330, LV[3], 420), V(1600, LV[3], 420), V(1600, LV[3], -420)], WATER, outline=False, bias=12, spec=0.6))
    for sg in (-1, 1):
        G.append(Face([V(330, TOPS[4], sg * 420), V(330, TOPS[4], sg * 1500), V(1600, TOPS[4], sg * 1500), V(1600, TOPS[4], sg * 420)], jitter(GRASS, 3 + sg, 0.04), outline=False, bias=12))
    G.append(Face([V(-900, TOPS[4] + 0.1, 420), V(-900, TOPS[4] + 0.1, 1500), V(330, TOPS[4] + 0.1, 1500), V(330, TOPS[4] + 0.1, 420)], jitter(GRASS, 7, 0.04), outline=False, bias=11))
    G.append(Face([V(-900, TOPS[4] + 0.1, -1500), V(-900, TOPS[4] + 0.1, -420), V(330, TOPS[4] + 0.1, -420), V(330, TOPS[4] + 0.1, -1500)], jitter(GRASS, 8, 0.04), outline=False, bias=11))
    r = random.Random(4); TREES = []
    while len(TREES) < 220:
        x, z = r.uniform(-850, 1500), r.choice([-1, 1]) * r.uniform(60, 900)
        if x > 330 and abs(z) < 440: continue
        if abs(z) < 80 and x < 330: continue
        TREES.append((x, z, r.uniform(0.9, 1.6), r.randrange(4)))
    _S.update(G=G, TREES=TREES); return _S
LEAF = [hx("#3f8f3a"), hx("#4c9a3e"), hx("#2f7d3a"), hx("#5aa646")]
def ground_h(x, z):
    if x > 330 and abs(z) < 420: return LV[3]
    if abs(z) >= 420: return TOPS[4]
    for k, (x0, x1) in enumerate(SEGX):
        if x0 <= x < x1: return TOPS[k]
    return TOPS[4]
def landscape(sc, T, s):
    S = land_static(); sc.ground(S["G"])
    rt = cam.rt; R = V(rt[0], 0, rt[2])
    for x, z, sz, k in S["TREES"]:
        if math.hypot(x - cam.p[0], z - cam.p[2]) > 1100: continue
        y0 = ground_h(x, z); h = 10 * sz; w = 3.5 * sz
        sc.faces([Face([V(x, y0, z) + R * (w * math.cos(a)) + V(0, h * 0.6 + h * 0.4 * math.sin(a), 0) for a in [TAU * q / 9 for q in range(9)]], LEAF[k], emis=0.45, double=True, outline=False)])
    # the dam that makes the upper lake (far end), with spillway foam
    F = []
    for q in range(10):
        z0, z1 = -420 + q * 84, -420 + (q + 1) * 84
        F += [Face([V(1600, LV[3] + 3, z0), V(1600, LV[3] + 3, z1), V(1640, -0.4, z1), V(1640, -0.4, z0)], jitter(CONC, q, 0.02), tex=stripe_tex(6, (0.4, 0.4, 0.42), 0.25, vert=True))]
    sc.faces(F)
    # village + control house
    for q in range(8):
        x, z = -330 + q * 34, -110 - (q % 3) * 26
        sc.faces(box(x - 7, TOPS[0], z - 6, x + 7, TOPS[0] + 7, z + 6, [hx("#f1e3c8"), hx("#e9ecef"), hx("#ffd6a5")][q % 3], sides="tfklr", tex={"f": win_tex(3, 1), "r": win_tex(2, 1)}) +
                 gable_roof(x - 8, x + 8, z - 7, z + 7, TOPS[0] + 7, TOPS[0] + 11, hx("#c0392b")))
    sc.faces(box(-150, TOPS[1], 44, -126, TOPS[1] + 12, 62, hx("#f8f9fa"), sides="tfklr", tex={"f": win_tex(4, 2), "k": win_tex(4, 2), "l": win_tex(3, 2), "r": win_tex(3, 2)}))
    sc.faces(box(-152, TOPS[1] + 12, 42, -124, TOPS[1] + 13.5, 64, RED, sides="tfklr"))
def gable_roof(x0, x1, z0, z1, y0, y1, col):
    zm = (z0 + z1) / 2
    F = [Face([V(x0, y0, z0), V(x1, y0, z0), V(x1, y1, zm), V(x0, y1, zm)], col), Face([V(x1, y0, z1), V(x0, y0, z1), V(x0, y1, zm), V(x1, y1, zm)], col),
         Face([V(x0, y0, z0), V(x0, y1, zm), V(x0, y0, z1)], col), Face([V(x1, y0, z1), V(x1, y1, zm), V(x1, y0, z0)], col)]
    return _fixo(F, V((x0 + x1) / 2, y0, zm))

# ------------------------------------------------------------------ state per line
def state(nm, i, lt):
    D = TL[i][1] - TL[i][0]; u = clamp(lt / max(0.5, D * 0.85))
    s = dict(dig=1, walls=1, gates=1, culv=0, w=[LV[0], LV[1], LV[2]], g=[0, 0, 0, 0], ship=None, mules=0, basins=0, gold=0, foam=0, cut=0,
             excav=0, cranes=0, flow=0, meter=None, wet=1)
    if nm in ("problem", "idea", "dig", "walls", "gates", "tunnels"):
        s["wet"] = 0
    if nm == "problem": s.update(dig=0, walls=0, gates=0)
    if nm == "idea": s.update(dig=0, walls=0, gates=0)
    if nm == "dig": s.update(dig=u, walls=0, gates=0, excav=1)
    if nm == "walls": s.update(walls=u, gates=0, cranes=1)
    if nm == "gates": s.update(gates=u, cranes=1)
    if nm == "tunnels": s.update(culv=1, cut=1)
    if nm == "hook":
        k = ease(clamp((lt - 0.5) / (D - 1))); s["w"] = [lerp(LV[0], LV[1], k), LV[1], LV[2]]; s["ship"] = (-120, s["w"][0]); s["foam"] = 1
    if nm == "enter":
        s["w"] = [LV[0], LV[1], LV[2]]; s["g"] = [1 - ease(clamp((u - 0.7) / 0.3)), 0, 0, 0]; s["ship"] = (lerp(-330, -120, ease(clamp(u / 0.75))), LV[0])
    if nm == "fill":
        k = 0.25 * ease(clamp((u - 0.25) / 0.75)); s["w"] = [lerp(LV[0], LV[1], k), LV[1], LV[2]]; s["ship"] = (-120, s["w"][0]); s["foam"] = 1; s["flow"] = 1; s["cut"] = 1; s["culv"] = 1
    if nm == "rise":
        k = lerp(0.25, 1.0, ease(u)); s["w"] = [lerp(LV[0], LV[1], k), LV[1], LV[2]]; s["ship"] = (-120, s["w"][0]); s["foam"] = 1 - u
    if nm == "bath":
        s["w"] = [LV[1], LV[1], LV[2]]; s["ship"] = (-120, LV[1])
    if nm == "next":
        w = [LV[1], LV[1], LV[2]]; g = [0, 0, 0, 0]
        a1 = ease(clamp(u / 0.1)); g[1] = a1 * (1 - ease(clamp((u - 0.32) / 0.06)))
        x = lerp(-120, 0, ease(clamp((u - 0.08) / 0.24)))
        w[1] = lerp(LV[1], LV[2], ease(clamp((u - 0.38) / 0.17))); w[0] = LV[1]
        g[2] = ease(clamp((u - 0.55) / 0.06)) * (1 - ease(clamp((u - 0.8) / 0.05)))
        if u > 0.58: x = lerp(0, 120, ease(clamp((u - 0.58) / 0.22)))
        w[2] = lerp(LV[2], LV[3], ease(clamp((u - 0.84) / 0.16))) if u > 0.84 else LV[2]
        y = LV[1] if x <= -60 else (w[1] if x <= 60 else w[2])
        if u > 0.58: y = w[2] if x > 60 else w[1]
        s.update(w=w, g=g, ship=(x, y), meter=(y - LV[0]))
    if nm == "mules":
        s["w"] = [LV[1], LV[2], LV[3]]; s["g"] = [0, 0, 0, ease(clamp(u / 0.3))]; s["ship"] = (lerp(120, 200, ease(clamp((u - 0.25) / 0.75))), LV[3]); s["mules"] = 1
    if nm == "lake":
        s["w"] = [LV[1], LV[2], LV[3]]; s["ship"] = (lerp(330, 760, u), LV[3])
    if nm == "save":
        s["basins"] = 1; s["w"] = [LV[1], lerp(LV[2], LV[1] + 2, ease(u)), LV[3]]; s["ship"] = None
    if nm in ("outro", "cta", "sub"):
        s["gold"] = 1; tt = TL[i][0] - TL[IDX["outro"]][0] + lt; k = ease(clamp(tt / 8))
        s["w"] = [lerp(LV[0], LV[1], k), LV[2], LV[3]]; s["ship"] = (-120, s["w"][0]); s["foam"] = 0.5
    return s

# ------------------------------------------------------------------ the locks
def chambers(sc, s, T):
    F = []; G_ = []
    dig, walls = s["dig"], s["walls"]
    for k in range(5):
        x0, x1 = SEGX[k]
        if k == 0: x0 = -620
        if k == 4: x1 = 330
        fy = floor_y(k); top = TOPS[k]
        depth_now = top - (top - fy) * (dig if 1 <= k <= 3 else 1)
        if 1 <= k <= 3 and dig < 1:
            # pit being dug: earthen floor & slopes
            G_.append(Face([V(x0, depth_now, -HW), V(x0, depth_now, HW), V(x1, depth_now, HW), V(x1, depth_now, -HW)], EARTH, outline=False, bias=14, tex=dots_tex(k, 60, (0.4, 0.28, 0.18), 0.5)))
            for sg in (-1, 1):
                G_.append(Face([V(x0, depth_now, sg * HW), V(x1, depth_now, sg * HW), V(x1, top, sg * HW), V(x0, top, sg * HW)], EARTH_D, outline=False, bias=13, double=True))
            continue
        G_.append(Face([V(x0, fy, -HW), V(x0, fy, HW), V(x1, fy, HW), V(x1, fy, -HW)], CONC_D if 1 <= k <= 3 else EARTH_D, outline=False, bias=14))
        # side walls: earth below, concrete rising with `walls`
        wtop = fy + (top - fy) * (walls if 1 <= k <= 3 else 1)
        for sg in (-1, 1):
            f = Face([V(x0, fy, sg * HW), V(x1, fy, sg * HW), V(x1, wtop, sg * HW), V(x0, wtop, sg * HW)], CONC if 1 <= k <= 3 else CONC_D,
                     tex=panel_tex(8, 3), alpha=0.35 if (s["cut"] and sg > 0 and 1 <= k <= 3) else 1.0)
            if dot(f.n, V(0, 0, -sg)) < 0: f.V = f.V[::-1]; f.n = -f.n
            F.append(f)
            if wtop < top - 0.01:
                f = Face([V(x0, wtop, sg * HW), V(x1, wtop, sg * HW), V(x1, top, sg * HW), V(x0, top, sg * HW)], EARTH_D, double=True)
                F.append(f)
            # coping (wall top) with yellow edge
            if 1 <= k <= 3 and walls >= 1:
                F += box(x0, top, sg * HW - (0 if sg > 0 else 4), x1, top + 0.6, sg * HW + (4 if sg > 0 else 0), (0.88, 0.87, 0.84), sides="tfk" if sg < 0 else "tfk")
                G_.append(Face([V(x0, top + 0.62, sg * (HW + 0.3)), V(x0, top + 0.62, sg * (HW + 0.9)), V(x1, top + 0.62, sg * (HW + 0.9)), V(x1, top + 0.62, sg * (HW + 0.3))], YEL, outline=False, bias=30, double=True))
                if s["mules"] or True:                # mule rails
                    for dz in (6, 9):
                        G_.append(Face([V(x0, top + 0.63, sg * (HW + dz)), V(x0, top + 0.63, sg * (HW + dz + 0.4)), V(x1, top + 0.63, sg * (HW + dz + 0.4)), V(x1, top + 0.63, sg * (HW + dz))], (0.45, 0.45, 0.5), outline=False, bias=31, double=True))
        # step wall (the head wall where the floor rises to the next chamber)
        if k < 4 and walls >= 1:
            ny = floor_y(k + 1)
            F.append(Face([V(x1, fy, -HW), V(x1, fy, HW), V(x1, ny, HW), V(x1, ny, -HW)], CONC_D))
    sc.ground(G_); sc.faces(F)
def water(sc, s, T):
    if not s["wet"]:
        return
    lv = [LV[0]] + s["w"] + [LV[3]]
    for k in range(5):
        x0, x1 = SEGX[k]
        if k == 0: x0 = -900
        if k == 4: x1 = 330
        y = lv[k]
        sc.faces([Face([V(x0, y, -HW), V(x0, y, HW), V(x1, y, HW), V(x1, y, -HW)], WATER, alpha=0.88, outline=False, spec=0.8, bias=-0.5)])
        if 1 <= k <= 3:                              # visible water "walls" against the head wall when levels differ
            pass
    if s["foam"] > 0:                                # boiling water from the floor ports
        r = random.Random(3)
        for q in range(40):
            x = r.uniform(-175, -65); z = r.uniform(-HW + 2, HW - 2); ph = (T * 1.2 + r.random()) % 1
            sc.sprite(V(x, s["w"][0] + 0.2, z), lambda c_, sx, sy, sp, ph=ph: ell(c_, sx, sy, min(40, max(2, (1 + 2.5 * ph) * sp)), min(16, max(1, (0.5 + ph) * sp)), fill=WHITE, line=None, a=0.7 * s["foam"] * (1 - ph)), bias=-1)
def gate_pair(sc, s, j, T):
    if s["gates"] <= 0: return
    x = XG[j]; op = s["g"][j]
    lo_side = [LV[0], LV[0], LV[1], LV[2]][j]
    top = [TOPS[0] + 0.6, TOPS[1] + 0.6, TOPS[2] + 0.6, TOPS[3] + 0.6][j]
    bot = floor_y(j); drop = (1 - clamp(s["gates"] * 1.2 - 0.2 * (j % 2))) * 40
    L = HW / math.cos(0.35) + 0.4
    F = []
    for sg in (-1, 1):
        hinge = V(x, 0, sg * HW)
        ang_closed = 0.35; ang_open = 1.45           # leaf points upstream (+x) when closed (mitre), folds into the wall recess when open
        a = lerp(ang_closed, ang_open, ease(op))
        d = V(math.sin(a), 0, -sg * math.cos(a))
        tip = hinge + d * L; nrm = V(-d[2], 0, d[0]) * 1.2
        y0, y1 = bot + drop, top + drop
        A = [V(hinge[0], y0, hinge[2]) - nrm, V(tip[0], y0, tip[2]) - nrm, V(tip[0], y0, tip[2]) + nrm, V(hinge[0], y0, hinge[2]) + nrm]
        B = [p + V(0, y1 - y0, 0) for p in A]
        leaf = hexa(A, B, GATE); _fixo(leaf)
        for f in leaf:
            if abs(f.n[1]) < 0.5: f.tex = panel_tex(4, 6, 0.35)
        F += leaf
        F += box(hinge[0] - 1.5, y1, hinge[2] - 1.5, hinge[0] + 1.5, y1 + 2.5, hinge[2] + 1.5, YEL)          # hydraulic machinery housing
        sc.line3([V(hinge[0] - 6, y1 + 1, hinge[2]), V(hinge[0] + d[0] * 6, y1 + 0.8, hinge[2] + d[2] * 6)], (0.3, 0.3, 0.33), 0.45, 1.0)
        sc.line3([V(hinge[0], y1 + 0.3, hinge[2]), V(tip[0], y1 + 0.3, tip[2])], YEL, 0.25, 1.0)       # walkway rail
    sc.faces(F)
def culverts(sc, s, T):
    if not s["culv"]: return
    for sg in (1,):
        for k in (1, 2, 3):
            x0, x1 = SEGX[k]; fy = floor_y(k)
            F = box(x0, fy + 0.5, sg * (HW + 1), x1, fy + 5.5, sg * (HW + 6), hx("#457b9d"), sides="tfklr", alpha=0.85, bias=300)
            sc.faces(F)
            for q in range(6):                       # side ports into the floor
                px = x0 + (q + 0.5) * (x1 - x0) / 6
                sc.faces(box(px - 1.5, fy + 0.6, sg * 2, px + 1.5, fy + 2.0, sg * (HW + 1), hx("#457b9d"), sides="tlr", bias=300))
            if s["flow"]:
                for q in range(12):
                    ph = (T * 0.6 + q / 12) % 1; x = x1 + 30 - (x1 - x0 + 30) * ph
                    sc.sprite(V(x, fy + 3, sg * (HW + 3.5)), lambda c_, sx, sy, sp: ell(c_, sx, sy, min(14, max(3, 1.4 * sp)), fill=hx("#9fe7ff"), lw=1), bias=310)
            # valve wheel housing on the wall top
            sc.faces(box(x1 - 14, TOPS[k] + 0.6, sg * (HW + 2), x1 - 8, TOPS[k] + 3.6, sg * (HW + 8), RED))
def basins(sc, s, T):
    if not s["basins"]: return
    u = clamp((s["w"][1] - (LV[1] + 2)) / (LV[2] - LV[1] - 2))
    for q in range(3):
        x0, x1 = -50 + q * 0, 50; z0 = -HW - 22 - q * 24; z1 = z0 + 20
        bl = LV[1] + 2 + q * 5.0; F = []
        F += box(x0, bl - 3, z0 - 22 + 22, x1, TOPS[2] + 0.5, z0, CONC, sides="t") if False else []
        lvl = bl + 3.5 * (1 - u)
        sc.faces(box(x0, bl - 4, z1 - 20, x1, TOPS[2] + 0.4, z1, (0.72, 0.72, 0.7), sides="klr"))
        sc.faces([Face([V(x0, lvl, z1 - 20), V(x0, lvl, z1), V(x1, lvl, z1), V(x1, lvl, z1 - 20)], hx("#4cc9f0"), alpha=0.9, outline=False, spec=0.7)])
        for k in range(4):
            ph = (T * 0.8 + k / 4) % 1
            sc.sprite(V(lerp(-30, 30, (k + q) % 3 / 2), TOPS[2] + 2, lerp(-HW, z1 - 10, ph)), lambda c_, sx, sy, sp: arrow2d(c_, sx, sy, max(14, 1.2 * sp), hx("#4cc9f0"), math.pi / 2), bias=-3)
def ship(sc, s, T):
    if not s["ship"]: return
    x, y = s["ship"]; bob = 0.15 * math.sin(T * 1.3)
    L, W = 46.0, 13.0; z = 0; y0 = y - 6 + bob; y1 = y + 4 + bob
    F = hexa([V(x - L, y0, z - W * 0.85), V(x + L * 0.7, y0, z - W * 0.85), V(x + L * 0.7, y0, z + W * 0.85), V(x - L, y0, z + W * 0.85)],
             [V(x - L - 1, y1, z - W), V(x + L * 0.78, y1, z - W), V(x + L * 0.78, y1, z + W), V(x - L - 1, y1, z + W)], hx("#1d3557"))
    _fixo(F)
    for f in F:
        if abs(f.n[1]) < 0.5: f.tex = stripe_tex(5, (0.8, 0.15, 0.15), 0.9) if False else boot_tex
    F += _fixo([Face([V(x + L * 0.78, y1, z - W), V(x + L * 1.12, y1 + 0.5, z), V(x + L * 0.78, y1, z + W)], hx("#e9ecef")),
                Face([V(x + L * 0.7, y0, z - W * 0.85), V(x + L * 0.78, y1, z - W), V(x + L * 1.12, y1 + 0.5, z), V(x + L * 0.9, y0 + 0.4, z)], hx("#1d3557")),
                Face([V(x + L * 0.7, y0, z + W * 0.85), V(x + L * 0.9, y0 + 0.4, z), V(x + L * 1.12, y1 + 0.5, z), V(x + L * 0.78, y1, z + W)], hx("#1d3557"))], V(x + L * 0.85, y, z))
    F += box(x - L, y1, z - W + 0.5, x + L * 0.78, y1 + 0.3, z + W - 0.5, hx("#aa3333"), sides="t")
    cols = [hx("#e63946"), hx("#457b9d"), hx("#f4a261"), hx("#2a9d8f"), hx("#e9c46a"), hx("#adb5bd"), hx("#6a4c93")]
    r = random.Random(1)
    for bx in range(6):                              # container stacks
        for bz in range(3):
            hgt = r.choice([2, 3, 3, 4])
            for by in range(hgt):
                col = cols[r.randrange(7)]; xa = x - L + 14 + bx * 9.5; za = z - W + 1.5 + bz * 7.6
                F += box(xa, y1 + 0.3 + by * 2.8, za, xa + 9, y1 + 0.3 + (by + 1) * 2.8, za + 7.2, col, sides="tfklr", tex={"f": stripe_tex(5, (0, 0, 0), 0.25, vert=True), "k": stripe_tex(5, (0, 0, 0), 0.25, vert=True)})
    F += box(x - L, y1, z - W * 0.8, x - L + 10, y1 + 16, z + W * 0.8, hx("#f8f9fa"), tex={"r": win_tex(4, 4), "f": win_tex(3, 4), "k": win_tex(3, 4)})
    F += box(x - L - 1, y1 + 16, z - W, x - L + 11, y1 + 17.5, z + W, hx("#e9ecef"))
    F += box(x - L + 2, y1 + 17.5, z - 2, x - L + 6, y1 + 22, z + 2, RED)
    sc.faces(F)
    for q in range(3):                               # funnel smoke
        ph = (T * 0.4 + q / 3) % 1
        sc.sprite(V(x - L + 4 - ph * 6, y1 + 23 + ph * 10, z), lambda c_, sx, sy, sp, ph=ph: ell(c_, sx, sy, min(50, max(3, (1.5 + 3 * ph) * sp)), fill=(0.85, 0.86, 0.9), line=None, a=0.5 * (1 - ph)), bias=-2)
    if s["mules"]:
        for sg in (-1, 1):
            for q in range(2):
                mx = x + (25 if q == 0 else -32) + 10; top = TOPS[3] + 0.6
                mz = sg * (HW + 7.5)
                sc.faces(box(mx - 5, top, mz - 2.2, mx + 5, top + 4.2, mz + 2.2, hx("#adb5bd"), tex={"f": win_tex(2, 1), "k": win_tex(2, 1)}) +
                         box(mx - 2, top + 4.2, mz - 2, mx + 2, top + 6.4, mz + 2, hx("#e63946")))
                sc.line3([V(mx, top + 3, mz), V(x + (20 if q == 0 else -30), y1 + 1, sg * (W - 1))], (0.25, 0.25, 0.28), 0.12, 1.0)
def boot_tex(c, S, f, depth):                         # red anti-fouling below the waterline
    size = max(abs(S[0][0] - S[2][0]), abs(S[0][1] - S[2][1]))
    if size < 10: return
    c.set_source_rgba(0.75, 0.15, 0.15, 0.95)
    q = [_bil(S, 0, 0), _bil(S, 1, 0), _bil(S, 1, 0.45), _bil(S, 0, 0.45)]
    c.move_to(*q[0]); [c.line_to(*p) for p in q[1:]]; c.close_path(); c.fill()
def machines(sc, s, T):
    if s["excav"]:
        for q in range(4):
            k = 1 + q % 3; x0, x1 = SEGX[k]; x = lerp(x0 + 15, x1 - 15, (q * 0.37 + T * 0.03) % 1)
            y = TOPS[k] - (TOPS[k] - floor_y(k)) * s["dig"]
            excavator(sc, x, y, (q - 1.5) * 8, T, q)
        for q in range(5):
            u = (T * 0.05 + q / 5) % 1; x = lerp(-300, 250, u); z = -HW - 40
            truck(sc, x, ground_h(x, z), z, q)
    if s["cranes"]:
        for q, (x, z) in enumerate(((-120, HW + 26), (0, -HW - 26), (120, HW + 26))):
            k = 1 + q; tower_crane(sc, x, TOPS[k], z, T, q)
def excavator(sc, x, y, z, T, k):
    F = box(x - 4, y, z - 3, x + 4, y + 1.6, z + 3, (0.2, 0.2, 0.22)) + box(x - 3.5, y + 1.6, z - 2.6, x + 3, y + 4.2, z + 2.6, YEL, tex={"f": win_tex(1, 1)})
    sc.faces(F)
    sw = math.sin(T * 1.5 + k); a = V(x + 3, y + 3.5, z); b = V(x + 9 + 2 * sw, y + 7, z); cc = V(x + 12 + 2 * sw, y + 1 + 2 * sw, z)
    sc.line3([a, b, cc], YEL, 0.8, 1.0); sc.faces(box(cc[0] - 1, cc[1] - 1, z - 1.2, cc[0] + 1, cc[1] + 0.6, z + 1.2, (0.3, 0.3, 0.3)))
def truck(sc, x, y, z, k):
    F = box(x - 5, y + 1, z - 2.2, x + 3, y + 4.4, z + 2.2, YEL) + box(x + 3, y + 1, z - 2.2, x + 6, y + 4, z + 2.2, hx("#f1f3f5"), tex={"r": win_tex(1, 1)})
    F += box(x - 4.8, y + 4.4, z - 2, x + 2.8, y + 5.4, z + 2, EARTH, sides="t")
    for wx in (-3.5, 0, 4.5): F += cyl(wx + x, y + 1, z - 2.3, 1.0, 4.6, (0.12, 0.12, 0.14), n=8, axis="z")
    sc.faces(F)
def tower_crane(sc, x, y, z, T, k):
    h = 60
    sc.faces(box(x - 1.3, y, z - 1.3, x + 1.3, y + h, z + 1.3, YEL, sides="fklr", tex={q: stripe_tex(14, (0.3, 0.25, 0), 0.5) for q in "fklr"}))
    yaw = 0.6 * math.sin(T * 0.2 + k) + (math.pi / 2 if z > 0 else -math.pi / 2)
    jx, jz = math.sin(yaw), math.cos(yaw)
    sc.line3([V(x, y + h, z), V(x + jx * 50, y + h, z + jz * 50)], YEL, 1.1, 1.0)
    sc.line3([V(x, y + h, z), V(x - jx * 14, y + h, z - jz * 14)], YEL, 1.1, 1.0)
    tr = 0.6 + 0.2 * math.sin(T * 0.4 + k); hxp, hzp = x + jx * 50 * tr, z + jz * 50 * tr
    sc.line3([V(hxp, y + h, hzp), V(hxp, y + 15, hzp)], (0.2, 0.2, 0.22), 0.12, 1.0)
    sc.faces(box(hxp - 5, y + 12, hzp - 1.5, hxp + 5, y + 15, hzp + 1.5, CONC if k != 1 else GATE))

# ------------------------------------------------------------------ cameras
def cams(nm, i, lt, s):
    D = TL[i][1] - TL[i][0]; u = clamp(lt / max(1.0, D))
    sx = s["ship"][0] if s["ship"] else 0
    sy = s["ship"][1] if s["ship"] else 0
    C = {
        "hook": (V(-60, 6, 0), -1.95 + 0.25 * u, 0.42, 230),
        "problem": (V(0, 0, 0), -2.2 + 0.2 * u, 0.32, 460),
        "idea": (V(0, 0, 0), -1.3 + 0.25 * u, 0.4, 470),
        "dig": (V(-30, -5, 0), -0.9 + 0.3 * u, 0.55, 260),
        "walls": (V(0, 0, 0), -2.0 + 0.3 * u, 0.48, 280),
        "gates": (V(XG[1], 5, 0), -2.3 + 0.25 * u, 0.3, 120),
        "tunnels": (V(0, -10, 75), 0.2 + 0.2 * u, 0.75, 170),
        "enter": (V(sx - 30, 0, 0), -2.1 + 0.15 * u, 0.32, 190),
        "fill": (V(-120, sy - 6, 0), -0.6 + 0.2 * u, 0.42, 150),
        "rise": (V(-120, sy - 2, 0), -1.0 + 0.4 * u, 0.2, 140),
        "bath": (V(-110, sy, 0), 0.2 + 0.2 * u, 0.12, 110),
        "next": (V(sx - 20, sy * 0.5, 0), -2.0 + 0.3 * u, 0.36, 230),
        "mules": (V(sx + 10, TOPS[3], 0), -0.7 + 0.25 * u, 0.3, 120),
        "lake": (V(sx, LV[3], 0), -2.1 + 0.4 * u, 0.25, 260),
        "save": (V(0, LV[1], -40), -0.1 + 0.25 * u, 0.62, 200),
    }
    if nm in C: return C[nm]
    tt = TL[i][0] - TL[IDX["outro"]][0] + lt
    return (V(-30, 5, 0), -2.2 + 0.02 * tt, 0.42 + 0.003 * tt, 320)

# ------------------------------------------------------------------ 2D overlays
def pt(Pp):
    p = cam.proj(Pp); return (clamp(p[0], 260, VW - 260), clamp(p[1], 560, 1220)) if p else None
def slope_inset(c, lt, i, T):
    a = prog(lt, F_(i, 0.3), 0.4)
    if a <= 0: return
    x0, y0, w, h = 120, 900, VW - 240, 340
    panel(c, x0, y0, w, h, a)
    poly(c, [(x0 + 40, y0 + h - 40), (x0 + w - 40, y0 + 60), (x0 + w - 40, y0 + h - 40)], fill=hx("#7cbf5f"), lw=5, a=a)
    for q in range(3):
        ph = (T * 0.6 + q / 3) % 1; X = lerp(x0 + w - 120, x0 + 120, ph); Y = lerp(y0 + 110, y0 + h - 70, ph)
        ell(c, X, Y - 20, 20, 14, fill=hx("#4cc9f0"), lw=3, a=a)
    arrow2d(c, x0 + 300, y0 + 150, 70, hx("#4cc9f0"), math.atan2(200, -400) + math.pi, a=a)
    check(c, x0 + w - 110, y0 + h - 100, 40, False, a)
def stair_inset(c, lt, i, T):
    a = prog(lt, F_(i, 0.2), 0.4)
    if a <= 0: return
    x0, y0, w, h = 120, 900, VW - 240, 340
    panel(c, x0, y0, w, h, a)
    for k in range(4):
        b = prog(lt, F_(i, 0.25 + 0.1 * k), 0.3)
        X = x0 + 50 + k * 205; Y = y0 + h - 50 - k * 65
        rrect(c, X, Y - 50, 200, 50 + k * 65, 6, fill=hx("#4cc9f0"), lw=4, a=a * b)
        if k < 3: rrect(c, X + 192, Y - 120, 16, 120, 3, fill=hx("#5c4a3a"), lw=3, a=a * b)
    yb = y0 + h - 100 - 65 * ((T * 0.5) % 3.99 // 1)
    rrect(c, x0 + 80 + 205 * ((T * 0.5) % 3.99 // 1), yb - 26, 120, 30, 10, fill=RED, lw=3, a=a)
def fields_inset(c, lt, i):
    a = prog(lt, wat(META[i]["words"], "three") - 0.2, 0.35)
    if a <= 0: return
    panel(c, 120, 960, VW - 240, 260, a)
    for q in range(3):
        X = 175 + q * 255
        rrect(c, X, 1010, 230, 150, 8, fill=hx("#52b788"), lw=4, a=a * pop_k(prog(lt, wat(META[i]["words"], "three") + q * 0.15, 0.3)))
        c.set_source_rgba(1, 1, 1, a); c.set_line_width(3); c.move_to(X + 115, 1010); c.line_to(X + 115, 1160); c.stroke(); c.arc(X + 115, 1085, 26, 0, TAU); c.stroke()
    label(c, "< ONE LOCK CHAMBER >", VW / 2, 925, 44, col=WHITE, bg=BLUE, pop=a)
def hollow_inset(c, lt, i, T):
    a = prog(lt, wat(META[i]["words"], "hollow") - 0.2, 0.35)
    if a <= 0: return
    x0, y0, w, h = 160, 920, VW - 320, 300
    panel(c, x0, y0, w, h, a)
    rrect(c, x0 + 30, y0 + 150, w - 60, h - 180, 16, fill=hx("#4cc9f0"), line=None, a=a)
    bob = 8 * math.sin(T * 2)
    rrect(c, VW / 2 - 120, y0 + 60 + bob, 240, 150, 10, fill=hx("#5c4a3a"), lw=6, a=a)
    rrect(c, VW / 2 - 90, y0 + 85 + bob, 180, 100, 6, fill=hx("#2b2118"), lw=3, a=a)
    text(c, "AIR", VW / 2, y0 + 135 + bob, 44, WHITE, font=FONT_T, bold=False, a=a)
    arrow2d(c, VW / 2 + 190, y0 + 150, 50, GREEN, -math.pi / 2, a=a)
def culvert_inset(c, lt, i, T, flow=False):
    a = prog(lt, F_(i, 0.25), 0.4)
    if a <= 0: return
    x0, y0, w, h = 120, 900, VW - 240, 340
    panel(c, x0, y0, w, h, a)
    rrect(c, x0 + 30, y0 + 40, 180, h - 80, 8, fill=CONC, lw=4, a=a); rrect(c, x0 + w - 210, y0 + 40, 180, h - 80, 8, fill=CONC, lw=4, a=a)
    rrect(c, x0 + 60, y0 + h - 130, 120, 70, 14, fill=hx("#1d3557"), lw=4, a=a); rrect(c, x0 + w - 180, y0 + h - 130, 120, 70, 14, fill=hx("#1d3557"), lw=4, a=a)
    lvl = y0 + 160 if not flow else y0 + 230 - 60 * clamp((lt - F_(i, 0.3)) / F_(i, 0.6))
    rrect(c, x0 + 210, lvl, w - 420, y0 + h - 40 - lvl, 4, fill=hx("#4cc9f0"), line=None, a=a * 0.9)
    for q in range(5):
        X = x0 + 250 + q * 90
        rrect(c, X - 10, y0 + h - 70, 20, 30, 3, fill=hx("#1d3557"), line=None, a=a)
        if flow:
            ph = (T * 1.2 + q * 0.2) % 1; arrow2d(c, X, y0 + h - 70 - ph * 110, 30, WHITE, -math.pi / 2, a=a * (1 - ph))
    text(c, "TUNNEL", x0 + 120, y0 + 30 + h - 190, 26, OUT, font=FONT_T, bold=False, a=a)
    text(c, "TUNNEL", x0 + w - 120, y0 + 30 + h - 190, 26, OUT, font=FONT_T, bold=False, a=a)
def overlays(c, T, i, lt, nm, s):
    words = META[i]["words"]
    def at(k): return words[min(k, len(words) - 1)][1]
    STEPS = {"dig": (1, "DIG THE CHAMBERS"), "walls": (2, "CONCRETE WALLS"), "gates": (3, "GIANT GATES"), "tunnels": (4, "WATER TUNNELS"),
             "enter": (5, "SHIP IN"), "fill": (6, "OPEN THE VALVES"), "rise": (7, "UP IT GOES"), "bath": (7, "UP IT GOES"), "next": (8, "STEP BY STEP"),
             "mules": (9, "LITTLE LOCOMOTIVES"), "lake": (10, "OVER THE TOP"), "save": (11, "SAVE THE WATER")}
    if nm in STEPS: stepper(c, STEPS[nm][0], STEPS[nm][1], lt if nm not in ("bath",) else 1.0)
    if nm == "hook":
        title(c, "HOW TO BUILD A", VW / 2, 230, 74, WHITE, pop=prog(lt, 0.0, 0.4))
        title(c, "CANAL LOCK", VW / 2, 350, 130, GOLD, pop=prog(lt, 0.15, 0.4))
        p = prog(lt, wat(words, "climb"), 0.35)
        if p > 0: label(c, "A SHIP CLIMBS A MOUNTAIN", VW / 2, 1150, 52, col=WHITE, bg=BLUE, pop=p)
        p = prog(lt, wat(words, "water"), 0.35)
        if p > 0: label(c, "USING ONLY WATER!", VW / 2, 1240, 58, col=OUT, bg=GOLD, pop=p)
    elif nm == "problem":
        slope_inset(c, lt, i, T)
        p = prog(lt, wat(words, "downhill"), 0.35)
        if p > 0: label(c, "WATER RUNS DOWNHILL", VW / 2, 820, 54, col=WHITE, bg=RED, pop=p)
    elif nm == "idea":
        stair_inset(c, lt, i, T)
        p = prog(lt, wat(words, "staircase"), 0.35)
        if p > 0: label(c, "A WATER STAIRCASE", VW / 2, 820, 56, col=OUT, bg=GOLD, pop=p)
    elif nm == "dig": fields_inset(c, lt, i)
    elif nm == "walls":
        p = prog(lt, wat(words, "lake"), 0.35)
        if p > 0: label(c, "HOLDS BACK A LAKE", VW / 2, 1220, 56, col=OUT, bg=GOLD, pop=p)
    elif nm == "gates": hollow_inset(c, lt, i, T)
    elif nm == "tunnels": culvert_inset(c, lt, i, T)
    elif nm == "enter":
        p = prog(lt, wat(words, "close"), 0.35)
        if p > 0: label(c, "GATES CLOSE", VW / 2, 1220, 56, col=WHITE, bg=RED, pop=p)
    elif nm == "fill":
        culvert_inset(c, lt, i, T, flow=True)
        p = prog(lt, wat(words, "gravity"), 0.35)
        if p > 0: label(c, "NO PUMPS. JUST GRAVITY!", VW / 2, 820, 52, col=OUT, bg=GOLD, pop=p)
    elif nm == "rise":
        p = prog(lt, 0.3, 0.3)
        if p > 0:
            hh = s["w"][0] - LV[0]
            c.save(); c.translate(VW / 2, 1170); k_ = pop_k(p); c.scale(k_, k_)
            rrect(c, -300, -90, 600, 180, 50, fill=(0.06, 0.08, 0.14), line=GOLD, lw=8, a=0.92)
            text(c, f"+{hh:.1f} m", 0, -15, 96, GOLD, font=FONT_T, bold=False, stroke=OUT, sw=8); text(c, "WATER RISING", 0, 55, 34, WHITE, font=FONT_T, bold=False); c.restore()
            arrow2d(c, VW / 2 + 360, 1170 - 20 * ((T * 1.5) % 1), 70, GREEN, -math.pi / 2)
    elif nm == "bath":
        p = prog(lt, 0.2, 0.3)
        if p > 0: title(c, "LIKE A BATH TOY!", VW / 2, 1180, 90, GOLD, pop=p)
    elif nm == "next":
        p = prog(lt, 0.2, 0.3)
        if s["meter"] is not None and p > 0:
            m = s["meter"]
            c.save(); c.translate(VW / 2, 1170); k_ = pop_k(p); c.scale(k_, k_)
            rrect(c, -300, -90, 600, 180, 50, fill=(0.06, 0.08, 0.14), line=GOLD, lw=8, a=0.92)
            text(c, f"{m:.0f} m", 0, -15, 100, GOLD, font=FONT_T, bold=False, stroke=OUT, sw=8); text(c, "CLIMBED", 0, 55, 34, WHITE, font=FONT_T, bold=False); c.restore()
    elif nm == "mules":
        p = prog(lt, wat(words, "locomotives"), 0.35)
        if p > 0: label(c, "ELECTRIC \"MULES\"", VW / 2, 1220, 56, col=OUT, bg=GOLD, pop=p)
    elif nm == "lake":
        p = prog(lt, wat(words, "dam"), 0.35)
        if p > 0: label(c, "LAKE MADE BY A DAM", VW / 2, 1220, 54, col=WHITE, bg=BLUE, pop=p)
    elif nm == "save":
        p = prog(lt, wat(words, "basins"), 0.35)
        if p > 0: label(c, "WATER-SAVING BASINS", VW / 2, 1220, 52, col=OUT, bg=GOLD, pop=p)
        p = prog(lt, wat(words, "again"), 0.35)
        if p > 0: label(c, "REUSED!", VW / 2, 1120, 52, col=WHITE, bg=GREEN, pop=p)
    elif nm == "outro":
        title(c, "CANAL LOCK", VW / 2, 250, 110, GOLD, pop=prog(lt, 0.0, 0.4))
        items = [("CONCRETE BOXES", "concrete"), ("GIANT GATES", "giant"), ("THE POWER OF GRAVITY", "gravity")]
        for k, (t_, key) in enumerate(items):
            p = prog(lt, wat(words, key), 0.3)
            if p <= 0: continue
            y = 440 + k * 110; check(c, 160, y, 36 * pop_k(p), True); text(c, t_, 215, y, 56, WHITE, font=FONT_T, anchor="l", bold=False, stroke=OUT, sw=9, a=p)
    elif nm == "cta":
        cta_vertical(c, T, lt, words, "SOLAR TOWER", "CRUISE SHIP", "electricity from sunlight", "a giant floating hotel",
                     widx(words, "tower") - 2, widx(words, "giant") - 2, widx(words, "or"), widx(words, "tell"))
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
    top = lc((0.2, 0.45, 0.85), (0.3, 0.3, 0.55), gold); mid = lc((0.5, 0.72, 0.95), (0.92, 0.58, 0.45), gold); hor = lc((0.86, 0.92, 0.97), (1.0, 0.78, 0.55), gold)
    sun = lc((-0.45, 0.62, 0.6), (-0.7, 0.42, 0.55), gold)
    sky(c, cam, top, mid, hor, sun_dir=sun, sun_col=lc((1, 0.95, 0.8), (1, 0.62, 0.32), gold))
    mountains(c, cam, hor); clouds(c, cam, T, a=0.85)
    sc = Scene(cam, light=sun, amb=0.52, fog=lc(hor, (0.8, 0.84, 0.9), 0.4 * gold), fog_d=0.00045 - 0.0002 * gold, sun=lc((1.0, 0.97, 0.9), (1.0, 0.8, 0.62), gold), shadow_a=0.22)
    landscape(sc, T, s)
    chambers(sc, s, T); water(sc, s, T); culverts(sc, s, T)
    for j in range(4): gate_pair(sc, s, j, T)
    basins(sc, s, T); ship(sc, s, T); machines(sc, s, T)
    sc.render(c)
    if gold: sun_rays(c, cam, sun, 0.6, T)
    vignette(c, 0.3)
    overlays(c, T, i, lt, nm, s)

if __name__ == "__main__":
    main(frame)
