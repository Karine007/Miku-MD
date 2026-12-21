"""Beast Battle: T-Rex vs Spinosaurus - vertical 3D short (1080x1920).   AUDIO=<dir> python3 dinobattle.py stills all 0.6 | render
   A prehistoric river: land at z < 14, the river between z = 16 and z = 44 (flows along x).  1 unit = 1 m."""
import os, sys
os.environ.setdefault("ENGINE_SIZE", "1080x1920")
HERE = os.path.dirname(os.path.abspath(__file__)); EXPL = os.path.dirname(HERE); ROOT = os.path.dirname(EXPL)
sys.path.insert(0, ROOT); sys.path.insert(0, EXPL); sys.path.insert(0, HERE)
from engine import *
from world import sky, mountains, clouds, vignette, sun_rays, human
from cta import like_sub, ICONS
from common2d import check, panel, cta_vertical, widx, wat
from dinos import dino, head_pos, TREX, SPINO
from script import LINES
AUDIO = os.environ.get("AUDIO", "/tmp/claude-0/s/512809031977/scratchpad/dino/audio")

NAMES = [l[2] for l in LINES]
PAD = {i: 0.45 for i in range(len(LINES))}
for nm in ("hook", "never", "r1", "r2", "r3", "r4", "wow", "deep", "depends", "outro", "cta"): PAD[NAMES.index(nm)] = 0.8
PAD[len(LINES) - 1] = 2.5
META, TL, TOTAL, ORDER = setup(LINES, os.path.join(AUDIO, "lines.json"), PAD, start=0.4)
IDX = {n: k for k, n in enumerate(ORDER)}
cam = Cam(fov=60)
SUB_Y = VH - 560
G_ = {}

RZ, RW = 30.0, 14.0                  # river centre / half width
WATER = -0.5
SANDC = hx("#d8c58f"); GRASSC = hx("#8a9a4b"); GRASS2 = hx("#77893f"); MUD = hx("#8a7350"); WATERC = hx("#3f8fa6")
TRC = hx("#7a8f3a"); SPC = hx("#d9583b")

def hgt(x, z):
    d = abs(z - RZ)
    if d < RW - 5: return -3.6
    if d < RW: return lerp(-3.6, -0.9, smooth((d - (RW - 5)) / 5))
    if d < RW + 6: return lerp(-0.9, 0.0, smooth((d - RW) / 6))
    return 0.25 * math.sin(x * 0.05) * math.cos(z * 0.04) * clamp((d - RW - 6) / 20)
def smooth(u): u = clamp(u); return u * u * (3 - 2 * u)
def gp(x, z, dy=0.0): return V(x, hgt(x, z) + dy, z)

# ------------------------------------------------------------------ static world
_W = {}
def world_static():
    if _W: return _W
    G = []; cell = 6.0; ext = 240
    for i in range(int(-ext / cell), int(ext / cell)):
        for j in range(int(-ext / cell), int(ext / cell)):
            x0, z0 = i * cell, j * cell + 20; x1, z1 = x0 + cell, z0 + cell
            P4 = [V(x0, hgt(x0, z0), z0), V(x0, hgt(x0, z1), z1), V(x1, hgt(x1, z1), z1), V(x1, hgt(x1, z0), z0)]
            d = abs((z0 + z1) / 2 - RZ)
            col = MUD if d < RW else (SANDC if d < RW + 7 else (GRASSC if (i + j) % 3 else GRASS2))
            G.append(Face(P4, jitter(col, i * 37 + j, 0.035), outline=False, bias=1500 if d >= RW - 1 else 0))
    # far ground skirt
    G.append(Face([V(-3000, -0.2, -3000), V(-3000, -0.2, 3000), V(3000, -0.2, 3000), V(3000, -0.2, -3000)], GRASS2, outline=False, bias=-100))
    Wt = []
    for i in range(-12, 12):
        x0, x1 = i * 20, (i + 1) * 20
        Wt.append(Face([V(x0, WATER, RZ - RW - 1), V(x0, WATER, RZ + RW + 1), V(x1, WATER, RZ + RW + 1), V(x1, WATER, RZ - RW - 1)], WATERC, alpha=0.8, spec=0.8, outline=False, bias=1000))
    r = random.Random(4); plants = []
    for k in range(260):
        x = r.uniform(-200, 200); z = r.uniform(-200, 230)
        if RZ - RW - 8 < z < RZ + RW + 8: continue
        if -45 < x < 40 and -40 < z < 14: continue                  # keep the arena open
        plants.append((x, z, r.choice(("cycad", "cycad", "conifer", "fern")), r.uniform(0.8, 1.5), k))
    for k in range(40):                                              # ferns at the arena edge
        x = r.uniform(-60, 55); z = r.uniform(-55, 12)
        if -40 < x < 34 and -34 < z < 12: continue
        plants.append((x, z, "fern", r.uniform(0.8, 1.3), 500 + k))
    rocks = [(r.uniform(-50, 50), r.uniform(10, 15), r.uniform(0.5, 1.3), k) for k in range(18)]
    _W.update(G=G, W=Wt, plants=plants, rocks=rocks)
    return _W

def cycad(F, x, z, s, k):
    y = hgt(x, z); h = 3.2 * s
    F += cyl(x, y, z, 0.35 * s, h, hx("#7a5a3a"), n=7, r2=0.28 * s, tex=grid_tex(1, 6, a=0.3, vlines=False))
    for q in range(8):
        a = q * TAU / 8 + k; ca, sa = math.cos(a), math.sin(a); L = 3.0 * s
        tip = V(x + ca * L, y + h + 0.6 * s - 1.4 * s, z + sa * L); base = V(x, y + h, z); mid = V(x + ca * L * 0.5, y + h + 0.9 * s, z + sa * L * 0.5)
        n = V(-sa, 0, ca) * (0.45 * s)
        F.append(Face([base, mid + n, tip, mid - n], jitter(hx("#4f8a3a"), k + q, 0.05), double=True))
def conifer(F, x, z, s, k):
    y = hgt(x, z)
    F += cyl(x, y, z, 0.3 * s, 4 * s, hx("#6b4a2e"), n=6)
    for q in range(3): F += cone(x, y + (3 + q * 2.6) * s, z, (3.0 - q * 0.8) * s, 3.6 * s, jitter(hx("#2f5d34"), k + q, 0.05), n=8)
def fern(F, x, z, s, k):
    y = hgt(x, z)
    for q in range(6):
        a = q * TAU / 6 + k * 0.7; ca, sa = math.cos(a), math.sin(a); L = 1.6 * s
        F.append(Face([V(x, y + 0.05, z), V(x + ca * L * 0.6 - sa * 0.3 * s, y + 0.9 * s, z + sa * L * 0.6 + ca * 0.3 * s), V(x + ca * L, y + 0.5 * s, z + sa * L),
                       V(x + ca * L * 0.6 + sa * 0.3 * s, y + 0.9 * s, z + sa * L * 0.6 - ca * 0.3 * s)], jitter(hx("#5c9a3c"), k + q, 0.06), double=True))
def scenery(sc, T, cam_):
    W = world_static(); sc.ground(W["G"]); sc.ground(W["W"])
    F = []
    cp = cam_.p
    for (x, z, kind, s, k) in W["plants"]:
        if math.hypot(x - cp[0], z - cp[2]) < 10: continue
        if kind == "cycad": cycad(F, x, z, s, k)
        elif kind == "conifer": conifer(F, x, z, s, k)
        else: fern(F, x, z, s, k)
    for (x, z, s, k) in W["rocks"]: F += sphere(x, hgt(x, z) - 0.2, z, s, jitter(hx("#8d8a80"), k, 0.05), nu=6, nv=4, sy=0.6)
    sc.faces(F)
    # volcano with smoke far away
    vx, vz = -320.0, -520.0
    sc.faces(cone(vx, 0, vz, 160, 120, hx("#6d5a52"), n=14) + cone(vx, 108, vz, 28, 14, hx("#c0392b"), n=10))
    for q in range(10):
        u = (T * 0.05 + q / 10) % 1
        sc.sprite(V(vx + 30 * u, 125 + 120 * u, vz + 10 * u), lambda c_, sx, sy, sp, u=u: ell(c_, sx, sy, max(10, (12 + 30 * u) * sp), fill=(0.55, 0.52, 0.5), line=None, a=0.55 * (1 - u)), bias=-5)
    # gliding pterosaurs
    for q in range(4):
        a = T * 0.15 + q * 1.6; C = V(30 * math.cos(a) - 10, 45 + 6 * q, 60 * math.sin(a) - 40)
        f = math.sin(T * 5 + q) * 1.5; d = V(-math.sin(a), 0, math.cos(a)); n = V(math.cos(a), 0, math.sin(a))
        sc.line3([C + n * 3.5 + V(0, f, 0), C, C - n * 3.5 + V(0, f, 0)], (0.25, 0.2, 0.22), 0.5)

def bus(sc, x0, z0):
    F = box(x0, hgt(x0, z0), z0 - 1.25, x0 + 12, hgt(x0, z0) + 3.0, z0 + 1.25, hx("#ffc300"), tex={q: grid_tex(8, 2, a=0.25) for q in "fk"})
    for xx in (x0 + 2, x0 + 10):
        for zz in (z0 - 1.3, z0 + 1.3): F += cyl(xx, hgt(x0, z0) + 0.5, zz, 0.5, 0.2, (0.15, 0.15, 0.15), n=10, axis="z")
    sc.faces(F)

# ------------------------------------------------------------------ choreography: where the beasts are on each line
def beasts(nm, i, lt, T):
    """returns a list of dino() argument dicts"""
    D = TL[i][1] - TL[i][0]; u = clamp(lt / max(0.5, D))
    roarA = max(0.0, math.sin(lt * 1.3)) ** 3; roarB = max(0.0, math.sin(lt * 1.3 + 2.0)) ** 3
    face = [dict(kind="trex", P=gp(-9, 0), yaw=0.0, roar=roarA), dict(kind="spino", P=gp(9, 0), yaw=math.pi, roar=roarB)]
    if nm in ("hook", "never", "r1", "r2", "r3", "r4", "outro", "cta", "sub"):
        return face
    if nm in ("size", "sail"):
        return [dict(kind="trex", P=gp(-9, -33), yaw=0.0), dict(kind="spino", P=gp(2, -20), yaw=0.0)]
    if nm in ("bite", "wow"):
        j = abs(math.sin(lt * 4.0)) if nm == "wow" else 0.0
        return [dict(kind="trex", P=gp(-9, 0), yaw=0.6, roar=0.0 if nm == "wow" else ramp(u, 0.1, 0.4), jaw=j)]
    if nm == "snout":
        return [dict(kind="spino", P=V(0, -1.6, 17.0), yaw=0.2, fish=u > 0.45, jaw=0.25 if u > 0.45 else 0.6 * abs(math.sin(lt * 2)), water=WATER)]
    if nm == "arms":
        return [dict(kind="trex", P=gp(-9, 0), yaw=0.0), dict(kind="spino", P=gp(9, -2), yaw=0.0)]
    if nm == "land":
        tx = -32 + 4.2 * lt; sx = -40 + 1.6 * lt
        return [dict(kind="trex", P=gp(tx, -4), yaw=0.0, walk=1.7), dict(kind="spino", P=gp(sx, -14), yaw=0.0, walk=0.8)]
    if nm == "water":
        x = -20 + 3.5 * lt
        return [dict(kind="spino", P=V(x, WATER - 2.25, RZ), yaw=0.0, swim=1.0, water=WATER)]
    if nm == "meet":
        a = 0.25 * lt
        return [dict(kind="trex", P=gp(9 * math.cos(a + math.pi), 2 + 9 * math.sin(a + math.pi)), yaw=-(a + math.pi) - math.pi, walk=0.7, roar=roarA),
                dict(kind="spino", P=gp(9 * math.cos(a), 2 + 9 * math.sin(a)), yaw=-a - math.pi, walk=0.6, roar=roarB)]
    if nm == "dry":
        k = ease(clamp(u * 1.4)); tx = lerp(-9, -1, k); sx = lerp(9, 13, k)
        return [dict(kind="trex", P=gp(tx, -6), yaw=0.0, walk=1.0 if u < 0.7 else 0.0, roar=ramp(u, 0.65, 0.85)),
                dict(kind="spino", P=gp(sx, -6), yaw=math.pi, walk=0.9 if u < 0.7 else 0.0, ph=-lt * 0.9 * math.pi)]
    if nm == "deep":
        # T-Rex wades in, stumbles in the deep water, then backs out; Spinosaurus swims
        if u < 0.45: tz = lerp(8, 21, u / 0.45); lean = 0.0; wk = 1.0
        elif u < 0.7: tz = 21; lean = 0.25 * math.sin((u - 0.45) / 0.25 * math.pi); wk = 0.0
        else: tz = lerp(21, 9, (u - 0.7) / 0.3); lean = 0.0; wk = 1.2
        ty = max(hgt(-2, tz), WATER - 2.6)
        return [dict(kind="trex", P=V(-2, ty, tz), yaw=-math.pi / 2 if u < 0.7 else -math.pi / 2, walk=wk, lean=lean, water=WATER,
                     ph=(-lt * 1.2 * math.pi) if u >= 0.7 else None),
                dict(kind="spino", P=V(2 + 2 * math.sin(lt * 0.6), WATER - 2.25, 29.0), yaw=math.pi / 2 + 0.3 * math.sin(lt * 0.6), swim=1.0, water=WATER, roar=ramp(u, 0.55, 0.75))]
    if nm == "depends":
        return [dict(kind="trex", P=gp(-6, -2), yaw=0.5, roar=roarA), dict(kind="spino", P=V(8, WATER - 2.25, RZ), yaw=0.8, swim=1.0, water=WATER, roar=roarB)]
    return face
def ramp(u, a, b): return clamp((u - a) / max(0.01, b - a))

# ------------------------------------------------------------------ cameras (target, yaw, pitch, dist)
def cams(nm, i, lt):
    D = TL[i][1] - TL[i][0]; u = clamp(lt / max(1.0, D))
    C = {
        "hook": (V(0, 4, 0), 0.15 + 0.3 * u, 0.1, 40 - 8 * u), "never": (V(0, 4, 0), 1.2 + 0.25 * u, 0.35, 58),
        "r1": (V(0, 4, 0), -0.5, 0.15, 36), "r2": (V(-4, 4.5, 0), 0.9, 0.1, 20), "r3": (V(0, 3.5, 0), -1.1, 0.05, 30), "r4": (V(0, 3, 10), 0.4, 0.35, 60),
        "size": (V(1, 3.5, -24), 0.12, 0.08, 42), "sail": (V(4, 5.0, -20), 0.25 + 0.15 * u, 0.1, 16),
        "bite": (head_pos("trex", gp(-9, 0), 0.6, 1.0, 0.0) - V(0, 0.8, 0), 1.6, 0.08, 10.5), "wow": (head_pos("trex", gp(-9, 0), 0.6, 1.0, 0.0) - V(0, 0.8, 0), 1.95, 0.1, 9.0),
        "snout": (V(0, 2.9, 17.0) + V(6.6 * math.cos(0.2), 0, -6.6 * math.sin(0.2)), 1.0 + 0.2 * u, 0.15, 7.5),
        "land": (V(-32 + 4.2 * lt - 2, 3, -6), 0.55, 0.15, 34), "water": (V(-20 + 3.5 * lt, 0.5, RZ), 0.45, 0.3, 24),
        "meet": (V(0, 3.5, 2), 0.2 + 0.2 * u, 0.25, 34), "dry": (V(6, 3.5, -6), 0.15, 0.1, 38), "deep": (V(0, 1.5, 22), 1.45, 0.2, 28),
        "depends": (V(1, 0, 12), 0.5, 0.42, 58), "outro": (V(0, 4, 0), -0.25 + 0.2 * u, 0.12, 40),
        "cta": (V(0, 4, 0), 0.3, 0.2, 48), "sub": (V(0, 4, 0), 0.5, 0.15, 40),
    }
    if nm == "arms":
        if u < 0.5: return (V(-6.2, 3.8, 0.9), 0.35, 0.08, 7.5)
        return (V(12.6, 3.2, -1.2), 0.3, 0.05, 7.5)
    t, y, p, d = C.get(nm, C["hook"])
    return (t + V(0, 0.02 * d, 0), y, p * 0.8, d)

# ------------------------------------------------------------------ 2D overlays
SCORES = [("size", "strong", 1, 1), ("bite", "bone", 1, 0), ("arms", "thumb", 0, 1), ("land", "clumsy", 1, 0), ("water", "champion", 0, 1)]
def score_at(i, lt):
    a = b = 0
    for nm, key, da, db in SCORES:
        k = IDX[nm]
        if i > k or (i == k and lt >= wat(META[k]["words"], key) + 0.3): a += da; b += db
    return a, b
def scoreboard(c, i, lt, nm, T):
    if nm in ("hook", "cta", "sub") or i < IDX["r1"]: return
    a, b = score_at(i, lt)
    x0, y0 = VW / 2, 105
    rrect(c, x0 - 330, y0 - 52, 660, 104, 52, fill=hx("#0b0f1a"), lw=5, a=0.85)
    rrect(c, x0 - 322, y0 - 44, 250, 88, 44, fill=TRC, line=None)
    rrect(c, x0 + 72, y0 - 44, 250, 88, 44, fill=SPC, line=None)
    text(c, "T-REX", x0 - 197, y0 + 2, 46, WHITE, font=FONT_T, bold=False, stroke=OUT, sw=6)
    text(c, "SPINO", x0 + 197, y0 + 2, 46, WHITE, font=FONT_T, bold=False, stroke=OUT, sw=6)
    text(c, f"{a} : {b}", x0, y0 + 2, 54, GOLD, font=FONT_T, bold=False)
def round_card(c, lt, n, txt):
    p = prog(lt, 0.05, 0.35)
    if p <= 0: return
    label(c, f"ROUND {n}", VW / 2, 230, 56, col=WHITE, bg=RED, pop=p)
    title(c, txt, VW / 2, 350, 92 if len(txt) < 14 else 76, WHITE, pop=prog(lt, 0.2, 0.35))
def round_title(c, n, txt):
    label(c, f"ROUND {n}", VW / 2, 230, 40, col=WHITE, bg=RED, pop=1.0)
    text(c, txt, VW / 2, 300, 54, WHITE, font=FONT_T, bold=False, stroke=OUT, sw=8)
def point(c, lt, t0, who):
    p = prog(lt, t0 + 0.3, 0.35)
    if p <= 0: return
    label(c, "+1 " + who, VW / 2, 1560, 64, col=WHITE, bg=TRC if who == "T-REX" else SPC, pop=p)
def tag(c, s, x, y, P, a=1.0, size=44, col=OUT, bg=GOLD):
    if a <= 0: return
    p = cam.proj(P)
    if p:
        c.set_source_rgba(*WHITE, a); c.set_line_width(5); c.move_to(x, y + size * 0.6); c.line_to(p[0], p[1]); c.stroke()
        ell(c, p[0], p[1], 10, fill=WHITE, lw=3, a=a)
    label(c, s, x, y, size, col=col, bg=bg, pop=a)
def span(c, A, B, s, a, col=GOLD, dy=0):
    """measuring bar between two 3D points"""
    if a <= 0: return
    p, q = cam.proj(A), cam.proj(B)
    if not p or not q: return
    q = (lerp(p[0], q[0], a), lerp(p[1], q[1], a))
    c.set_source_rgba(*OUT, 1); c.set_line_width(14); c.move_to(p[0], p[1] + dy); c.line_to(q[0], q[1] + dy); c.stroke()
    c.set_source_rgba(*col, 1); c.set_line_width(8); c.move_to(p[0], p[1] + dy); c.line_to(q[0], q[1] + dy); c.stroke()
    for e in (p, q): rrect(c, e[0] - 5, e[1] + dy - 26, 10, 52, 4, fill=col, lw=3)
    if a >= 1: label(c, s, (p[0] + q[0]) / 2, (p[1] + q[1]) / 2 + dy - 60, 50, col=OUT, bg=col)
def banana_inset(c, lt, t0, T):
    a = prog(lt, t0, 0.4)
    if a <= 0: return
    k = pop_k(a); c.save(); c.translate(VW / 2, 1620); c.scale(k, k)
    rrect(c, -380, -170, 760, 340, 34, fill=CREAM, lw=6)
    c.save(); c.translate(-170, 0); c.rotate(-0.4)                                     # banana
    c.move_to(-130, 10); c.curve_to(-60, 90, 80, 90, 130, -10); c.curve_to(80, 40, -60, 40, -130, 10); c.close_path()
    c.set_source_rgb(*hx("#ffd60a")); c.fill_preserve(); c.set_source_rgb(*OUT); c.set_line_width(5); c.stroke()
    rrect(c, 120, -22, 22, 16, 4, fill=hx("#6b4f2a"), lw=3); c.restore()
    title(c, "=", 0, -10, 90, OUT) if False else [rrect(c, -30, dy - 7, 60, 14, 6, fill=OUT, line=None) for dy in (-18, 14)]
    c.save(); c.translate(190, 0)                                                      # tooth
    poly(c, [(-45, -110), (45, -110), (32, 40), (0, 120), (-28, 40)], fill=hx("#f6f1e1"), lw=5)
    c.restore()
    text(c, "BANANA", -170, 135, 38, OUT, font=FONT_T, bold=False); text(c, "T-REX TOOTH", 190, 135, 38, OUT, font=FONT_T, bold=False)
    c.restore()
def timeline_inset(c, lt, words):
    a = prog(lt, wat(words, "spinosaurus") - 0.2, 0.4)
    if a <= 0: return
    x0, y0, w, h = 90, 830, VW - 180, 420
    panel(c, x0, y0, w, h, a)
    ya = y0 + 250
    c.set_source_rgba(*OUT, a); c.set_line_width(10); c.move_to(x0 + 70, ya); c.line_to(x0 + w - 70, ya); c.stroke()
    xs = x0 + 170; xt = x0 + w - 170
    ell(c, xs, ya, 26, fill=SPC, lw=5, a=a)
    text(c, "SPINOSAURUS", xs + 10, y0 + 70, 44, SPC, font=FONT_T, bold=False, a=a, stroke=OUT, sw=6)
    text(c, "AFRICA", xs + 10, y0 + 125, 36, OUT, font=FONT_T, bold=False, a=a)
    text(c, "95 MILLION YEARS AGO", xs + 40, ya + 70, 30, OUT, font=FONT_S, a=a)
    b = prog(lt, wat(words, "t-rex") - 0.2, 0.4)
    if b > 0:
        ell(c, xt, ya, 26, fill=TRC, lw=5, a=b)
        text(c, "T-REX", xt - 10, y0 + 70, 44, TRC, font=FONT_T, bold=False, a=b, stroke=OUT, sw=6)
        text(c, "NORTH AMERICA", xt - 30, y0 + 125, 36, OUT, font=FONT_T, bold=False, a=b)
        text(c, "67 MILLION YEARS AGO", xt - 40, ya + 70, 30, OUT, font=FONT_S, a=b)
    g = prog(lt, wat(words, "thirty") - 0.1, 0.4)
    if g > 0: label(c, "30 MILLION YEARS APART!", VW / 2, ya - 70 + 0, 40, col=WHITE, bg=BLUE, pop=g)
def winner(c, lt, t0, who, where):
    p = prog(lt, t0, 0.4)
    if p <= 0: return
    label(c, where, VW / 2, 1520, 54, col=OUT, bg=CREAM, pop=p)
    title(c, who + " WINS!", VW / 2, 1650, 100, TRC if who == "T-REX" else SPC, pop=prog(lt, t0 + 0.2, 0.4))
    c.save(); c.translate(VW / 2, 600); k = pop_k(p); c.scale(k, k)                   # crown
    poly(c, [(-80, 40), (-90, -40), (-45, 0), (0, -60), (45, 0), (90, -40), (80, 40)], fill=GOLD, lw=6); c.restore()

def overlays(c, T, i, lt, nm):
    words = META[i]["words"]
    rounds = {"r1": (1, "SIZE"), "r2": (2, "BITE"), "r3": (3, "ARMS + CLAWS"), "r4": (4, "LAND + WATER")}
    if nm in rounds: round_card(c, lt, *rounds[nm])
    inr = {"size": (1, "SIZE"), "sail": (1, "SIZE"), "bite": (2, "BITE"), "wow": (2, "BITE"), "snout": (2, "BITE"), "arms": (3, "ARMS + CLAWS"), "land": (4, "LAND + WATER"), "water": (4, "LAND + WATER")}
    if nm in inr: round_title(c, *inr[nm])
    if nm == "hook":
        p = prog(lt, wat(words, "t-rex") - 0.2, 0.4)
        if p > 0:
            title(c, "T-REX", VW / 2, 300, 150, hx("#a7c957"), pop=p)
            title(c, "VS", VW / 2, 440, 110, WHITE, pop=prog(lt, wat(words, "versus") - 0.1, 0.35))
            title(c, "SPINOSAURUS", VW / 2, 570, 112, hx("#f4845f"), pop=prog(lt, wat(words, "spinosaurus") - 0.1, 0.4))
        else:
            label(c, "BEAST BATTLE", VW / 2, 250, 70, col=WHITE, bg=RED, pop=prog(lt, 0.1, 0.4))
        q = prog(lt, wat(words, "who") - 0.1, 0.35)
        if q > 0: label(c, "WHO WOULD WIN?", VW / 2, 1560, 68, col=OUT, bg=GOLD, pop=q)
    elif nm == "never":
        label(c, "A SECRET...", VW / 2, 250, 64, col=WHITE, bg=hx("#2b2d42"), pop=prog(lt, 0.1, 0.35))
        timeline_inset(c, lt, words)
    elif nm == "size":
        A, B = META[i]["words"], None
        tr = V(-20, 0, -20); sp = V(4, 0, -20)
        span(c, V(2 - 8.4, 0.3, -20), V(2 + 7.9, 0.3, -20), "15 METERS", prog(lt, wat(words, "fifteen") - 0.2, 0.8), col=SPC, dy=60)
        p = prog(lt, wat(words, "bus"), 0.35)
        if p > 0: tag(c, "A BUS = 12 m", 760, 1560, V(6, 2.5, -25), p, 44, bg=hx("#ffc300"))
        p = prog(lt, wat(words, "eight"), 0.35)
        if p > 0: tag(c, "8 TONNES!", 280, 620, V(-6, 4, -33), p, 56, col=WHITE, bg=TRC)
        point(c, lt, wat(words, "strong"), "BOTH")
    elif nm == "sail":
        p = prog(lt, wat(words, "sail"), 0.35)
        tag(c, "THE SAIL", 760, 560, V(2, 6.4, -20), p, 56, bg=SPC, col=WHITE)
        p = prog(lt, wat(words, "taller"), 0.35)
        if p > 0: tag(c, "1.8 m PERSON", 300, 1560, V(0.5, 1.9, -17.6), p, 42, bg=CREAM)
    elif nm == "bite":
        p = prog(lt, wat(words, "strongest") - 0.1, 0.35)
        if p > 0: label(c, "STRONGEST BITE ON LAND", VW / 2, 470, 50, col=WHITE, bg=RED, pop=p)
        banana_inset(c, lt, wat(words, "bananas") - 0.3, T)
        point(c, lt, wat(words, "bone"), "T-REX")
    elif nm == "wow": banana_inset(c, lt, 0.0, T)
    elif nm == "snout":
        p = prog(lt, wat(words, "crocodile"), 0.35)
        if p > 0: label(c, "LIKE A CROCODILE", VW / 2, 470, 56, col=WHITE, bg=SPC, pop=p)
        p = prog(lt, wat(words, "fish"), 0.35)
        if p > 0: label(c, "FISH CATCHER", VW / 2, 1560, 64, col=OUT, bg=GOLD, pop=p)
    elif nm == "arms":
        D = TL[i][1] - TL[i][0]
        if lt < D * 0.5:
            p = prog(lt, wat(words, "tiny"), 0.35)
            if p > 0: label(c, "TINY ARMS", VW / 2, 1560, 70, col=WHITE, bg=TRC, pop=p)
        else:
            p = prog(lt, wat(words, "hooked") - 0.2, 0.35)
            if p > 0: label(c, "HOOKED THUMB CLAW", VW / 2, 1560, 60, col=WHITE, bg=SPC, pop=p)
        point(c, lt, wat(words, "thumb") + 0.6, "SPINO") if lt > wat(words, "thumb") + 0.8 else None
    elif nm == "land":
        p = prog(lt, wat(words, "powerful"), 0.35)
        if p > 0: label(c, "LONG, POWERFUL LEGS", VW / 2, 470, 54, col=WHITE, bg=TRC, pop=p)
        p = prog(lt, wat(words, "slow"), 0.35)
        if p > 0: label(c, "SLOW ON LAND", VW / 2, 560, 50, col=WHITE, bg=SPC, pop=p)
        point(c, lt, wat(words, "clumsy"), "T-REX")
    elif nm == "water":
        p = prog(lt, wat(words, "paddle"), 0.35)
        if p > 0: label(c, "PADDLE TAIL", VW / 2, 470, 60, col=WHITE, bg=SPC, pop=p)
        point(c, lt, wat(words, "champion"), "SPINO")
    elif nm == "meet":
        p = prog(lt, wat(words, "roar"), 0.3)
        if p > 0: title(c, "ROAAAR!", VW / 2, 470, 120, GOLD, pop=p)
    elif nm == "dry": winner(c, lt, wat(words, "win") - 0.3, "T-REX", "ON DRY LAND")
    elif nm == "deep":
        p = prog(lt, wat(words, "swim") - 0.1, 0.35)
        if p > 0: label(c, "T-REX CAN'T SWIM WELL", VW / 2, 470, 52, col=WHITE, bg=TRC, pop=p)
        winner(c, lt, wat(words, "wins") - 0.3, "SPINO", "IN DEEP WATER")
    elif nm == "depends":
        q = cam.proj(V(-6, 9, -2))
        if q: label(c, "LAND", q[0], q[1], 64, col=WHITE, bg=TRC, pop=prog(lt, 0.2, 0.35))
        label(c, "WATER", VW / 2, 1540, 64, col=WHITE, bg=SPC, pop=prog(lt, 0.4, 0.35))
        title(c, "IT DEPENDS!", VW / 2, 470, 110, GOLD, pop=prog(lt, wat(words, "depends") - 0.1, 0.35))
    elif nm == "outro":
        items = [("SIZE: TIE", "size"), ("BITE: T-REX", "bite"), ("CLAWS: SPINO", "claws"), ("LAND: T-REX", "land"), ("RIVER: SPINO", "river")]
        for k, (t_, key) in enumerate(items):
            p = prog(lt, wat(words, key), 0.3)
            if p <= 0: continue
            y = 420 + k * 100; check(c, 190, y, 34 * pop_k(p), True); text(c, t_, 250, y, 56, WHITE, font=FONT_T, anchor="l", bold=False, stroke=OUT, sw=9, a=p)
    elif nm == "cta":
        cta_vertical(c, T, lt, words, "MAMMOTH", "DINO TANKS", "vs a saber-tooth tiger", "Triceratops vs Ankylosaurus",
                     widx(words, "woolly") - 2, widx(words, "triceratops") - 2, widx(words, "or"), widx(words, "tell"))
    elif nm == "sub":
        title(c, "SEE YOU IN", VW / 2, 330, 90, WHITE, pop=prog(lt, 0.0, 0.4)); title(c, "THE NEXT BATTLE!", VW / 2, 450, 92, GOLD, pop=prog(lt, 0.2, 0.4))
        like_sub(c, VW / 2, 860, prog(lt, words[0][1], 0.35), prog(lt, words[min(2, len(words) - 1)][1], 0.35), T)
    scoreboard(c, i, lt, nm, T)
    if nm != "cta": subtitles(c, T, i, lt, y=SUB_Y, size=54)

# ------------------------------------------------------------------ frame
def frame(c, f):
    T = f / FPS; i = line_at(T); nm = ORDER[i]; lt = T - TL[i][0]
    t, yaw, pitch_, dist = cams(nm, i, lt)
    cam.orbit(t, yaw, pitch_, dist)
    gold = 1.0 if nm in ("outro", "cta", "sub") else (0.5 if nm == "depends" else 0.0)
    if G_.get("gold") is not None: gold = G_["gold"]
    top = lc((0.25, 0.45, 0.8), (0.3, 0.2, 0.45), gold); mid = lc((0.55, 0.72, 0.9), (0.95, 0.5, 0.35), gold); hor = lc((0.9, 0.9, 0.82), (1.0, 0.72, 0.45), gold)
    sun = lc((-0.45, 0.62, 0.62), (-0.75, 0.35, 0.55), gold)
    sky(c, cam, top, mid, hor, sun_dir=sun, sun_col=lc((1, 0.95, 0.8), (1, 0.6, 0.3), gold)); mountains(c, cam, hor); clouds(c, cam, T, a=0.7)
    sc = Scene(cam, light=sun, amb=0.55, fog=hor, fog_d=0.0012, sun=lc((1.0, 0.97, 0.9), (1.0, 0.75, 0.55), gold), shadow_a=0.25)
    scenery(sc, T, cam)
    if nm == "size": bus(sc, -4, -25)
    if nm == "sail": human(sc, gp(0.5, -17.6), 0.6, T, k=3)
    for d in beasts(nm, i, lt, T):
        kw = dict(d); kind = kw.pop("kind"); P = kw.pop("P"); yaw_ = kw.pop("yaw")
        dino(sc, kind, P, yaw_, T, **kw)
        if kw.get("water") is not None and (kw.get("swim") or P[1] < WATER - 0.5):         # ripples around a beast in the water
            for q in range(10):
                u = (T * 0.5 + q / 10) % 1; R = 2 + u * 7
                sc.sprite(V(P[0] + R * math.cos(q * 2.4), WATER + 0.02, P[2] + R * math.sin(q * 2.4)), lambda c_, sx, sy, sp, u=u: ell(c_, sx, sy, max(4, (1 + u) * sp * 0.9), max(2, 0.3 * sp), fill=None, line=WHITE, lw=2, a=0.6 * (1 - u)), bias=-1)
    if nm == "deep":
        D = TL[i][1] - TL[i][0]; u = clamp(lt / D)
        if 0.45 < u < 0.75:
            for q in range(24):
                r = random.Random(q); a = r.uniform(0, TAU); v = (u - 0.45) / 0.3
                sc.sprite(V(-2 + 3 * math.cos(a) * v, WATER + 3 * math.sin(v * math.pi) * r.uniform(0.5, 1.2), 21 + 3 * math.sin(a) * v),
                          lambda c_, sx, sy, sp: ell(c_, sx, sy, max(4, 0.35 * sp), fill=WHITE, line=None, a=0.8), bias=-2)
    sc.render(c)
    if gold: sun_rays(c, cam, sun, 0.5 * gold, T)
    vignette(c, 0.3)
    if not G_.get("cover"): overlays(c, T, i, lt, nm)

if __name__ == "__main__":
    main(frame)
