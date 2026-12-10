"""How to Build a Machine That Smashes Atoms - vertical 3D explainer (1080x1920).   AUDIO=<dir> python3 atom.py stills all 0.6 | render
   Three sets: the countryside with the ring seen through the ground (1 unit = 10 m), the tunnel inside (1 unit = 1 m), the detector cavern."""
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
AUDIO = os.environ.get("AUDIO", "/tmp/claude-0/s/512809031977/scratchpad/atom/audio")

NAMES = [l[2] for l in LINES]
PAD = {i: 0.45 for i in range(len(LINES))}
for nm in ("hook", "brrr", "speed", "smash", "find", "discover", "outro", "cta"): PAD[NAMES.index(nm)] = 0.8
PAD[len(LINES) - 1] = 2.5
META, TL, TOTAL, ORDER = setup(LINES, os.path.join(AUDIO, "lines.json"), PAD, start=0.4)
IDX = {n: k for k, n in enumerate(ORDER)}
cam = Cam(fov=60)
SUB_Y = VH - 560

GRASS = hx("#7cbf5f"); FIELD2 = hx("#a3c96b"); FIELD3 = hx("#d9c27a"); LAKE = hx("#3a8fc2"); BEAM_R = hx("#ff4d6d"); BEAM_B = hx("#4cc9f0"); YEL = hx("#ffc300")
MAG = hx("#2f6fde"); COPPER = hx("#d08c4f"); CONC = (0.82, 0.81, 0.78); CAV = (0.7, 0.7, 0.72)
RING_R = 430.0; RING_Y = -10.0; RING_C = V(0, 0, 0)
POINTS = [0.0, math.pi / 2, math.pi, 3 * math.pi / 2]
SPS_C = V(-260, 0, 300); SPS_R = 110.0; PS_C = V(-420, 0, 420); PS_R = 32.0; BOOST_C = V(-470, 0, 470); BOOST_R = 13.0
AERIAL = {"hook", "tunnel", "boost", "speed", "smash", "outro", "cta", "sub"}
CAVERN = {"detector", "find", "discover"}

# ------------------------------------------------------------------ aerial set
_S = {}
def aerial_static():
    if _S: return _S
    G = []; cell = 80
    for i in range(-16, 16):
        for j in range(-16, 16):
            x0, z0 = i * cell, j * cell
            r = random.Random(i * 101 + j)
            col = [GRASS, FIELD2, FIELD3, GRASS, hx("#8fc46a")][r.randrange(5)]
            if (x0 - 520) ** 2 / 1.0 + (z0 + 200) ** 2 * 1.8 < 300 ** 2: col = LAKE
            G.append(up(Face([V(x0, 0, z0), V(x0, 0, z0 + cell), V(x0 + cell, 0, z0 + cell), V(x0 + cell, 0, z0)], jitter(col, i * 7 + j, 0.03), outline=False)))
    G.append(Face([V(-9000, -0.5, -9000), V(-9000, -0.5, 9000), V(9000, -0.5, 9000), V(9000, -0.5, -9000)], GRASS, outline=False, bias=-50))
    r = random.Random(5); TW = []
    for k in range(14):
        cx, cz = r.uniform(-1100, 1100), r.uniform(-1100, 1100)
        if (cx - 520) ** 2 + (cz + 200) ** 2 * 1.8 < 340 ** 2: continue
        for q in range(14): TW.append((cx + r.uniform(-50, 50), cz + r.uniform(-50, 50), r.uniform(6, 14), r.uniform(4, 10), q + k))
    TR = [(r.uniform(-1200, 1200), r.uniform(-1200, 1200), r.uniform(4, 8), k) for k in range(400)]
    TR = [t for t in TR if (t[0] - 520) ** 2 + (t[1] + 200) ** 2 * 1.8 > 320 ** 2]
    _S.update(G=G, TW=TW, TR=TR); return _S
def ring_pts(C, R, y, n=96, a0=0.0, a1=TAU): return [V(C[0] + R * math.cos(a0 + (a1 - a0) * q / n), y, C[2] + R * math.sin(a0 + (a1 - a0) * q / n)) for q in range(n + 1)]
def aerial(sc, s, T):
    S = aerial_static(); sc.ground(S["G"])
    for (x, z, w, h, k) in S["TW"]:
        sc.faces(box(x - w / 2, 0, z - w / 2, x + w / 2, h, z + w / 2, [hx("#f1e3c8"), hx("#e9ecef"), hx("#ffd6a5")][k % 3], sides="tfklr") + gable(x - w / 2, x + w / 2, z - w / 2, z + w / 2, h, h + 4, hx("#c0392b")))
    for (x, z, sz, k) in S["TR"]:
        sc.sprite(V(x, sz, z), lambda c_, sx, sy, sp, sz=sz, k=k: ell(c_, sx, sy, max(1.5, sz * 0.8 * sp), max(1.5, sz * sp), fill=[hx("#3f8f3a"), hx("#2f7d3a")][k % 2], line=None), bias=-1)
    # border between the two countries
    bd = [V(-1300 + q * 40, 0.4, -300 + 200 * math.sin(q * 0.15) + q * 8) for q in range(66)]
    for a, b in zip(bd[::2], bd[1::2]): sc.line3([a, b], (0.95, 0.95, 0.98), 1.6, 0.9, bias=-1)
    # the ring underground (drawn through the ground, x-ray style)
    k = s["ring"]
    if k > 0:
        pts = ring_pts(RING_C, RING_R, RING_Y, 160, 0, TAU * k)
        sc.line3(pts, (0.15, 0.15, 0.2), 22.0, 0.45, bias=-5); sc.line3(pts, (0.95, 0.94, 0.9), 14.0, 1.0, bias=-6)
    if s["glow"] > 0 and k >= 1:
        pts = ring_pts(RING_C, RING_R, RING_Y + 1, 160)
        sc.line3(pts, BEAM_B, 5.0, 0.8 * s["glow"], bias=-7)
    for a in POINTS:
        if k <= 0: break
        P = V(RING_R * math.cos(a), 0, RING_R * math.sin(a))
        sc.faces(box(P[0] - 14, 0, P[2] - 10, P[0] + 14, 12, P[2] + 10, hx("#e9ecef"), tex={"f": win_tex(4, 1), "r": win_tex(3, 1)}) + cyl(P[0] + 22, 0, P[2], 6, 4, (0.6, 0.6, 0.62), n=12))
        if s["shafts"]: sc.line3([P + V(22, 0, 0), P + V(22, RING_Y, 0)], (0.5, 0.5, 0.52), 3.0, 0.8, bias=-4)
    if s["chain"] > 0:
        cols = [(V(-560, RING_Y, 560), V(BOOST_C[0] - 10, RING_Y, BOOST_C[2] + 10), None)]
        sc.line3([V(-560, RING_Y, 560), BOOST_C + V(-BOOST_R * 0.7, RING_Y, BOOST_R * 0.7)], hx("#adb5bd"), 3.0, 0.95, bias=-6)
        for (C, R) in ((BOOST_C, BOOST_R), (PS_C, PS_R), (SPS_C, SPS_R)):
            sc.line3(ring_pts(C, R, RING_Y, 48), (0.95, 0.94, 0.9), 10.0 if R > 50 else 7.0, 1.0, bias=-6)
        sc.line3([BOOST_C + V(BOOST_R * 0.7, RING_Y, -BOOST_R * 0.7), PS_C + V(-PS_R * 0.7, RING_Y, PS_R * 0.7)], hx("#adb5bd"), 2.0, 0.9, bias=-6)
        sc.line3([PS_C + V(PS_R * 0.7, RING_Y, -PS_R * 0.7), SPS_C + V(-SPS_R * 0.7, RING_Y, SPS_R * 0.7)], hx("#adb5bd"), 2.0, 0.9, bias=-6)
        sc.line3([SPS_C + V(SPS_R * 0.7, RING_Y, -SPS_R * 0.7), V(RING_R * math.cos(2.3), RING_Y, RING_R * math.sin(2.3))], hx("#adb5bd"), 2.0, 0.9, bias=-6)
        # a bunch of protons travelling down the chain
        u = s["chain_u"]
        stages = [("line", None), ((BOOST_C, BOOST_R), 2), ((PS_C, PS_R), 2), ((SPS_C, SPS_R), 1.5), ((RING_C, RING_R), 1)]
        st = min(4, int(u * 5)); f_ = u * 5 - st
        if st == 0: P = lc(V(-560, RING_Y, 560), BOOST_C + V(-BOOST_R * 0.7, RING_Y, BOOST_R * 0.7), f_)
        else:
            (C, R), turns = stages[st]; a = 2.36 + TAU * turns * f_ * (1 + st * 0.5); P = V(C[0] + R * math.cos(a), RING_Y, C[2] + R * math.sin(a))
        sc.sprite(V(*P), lambda c_, sx, sy, sp: (glow(c_, sx, sy, 50, BEAM_B, 0.9), ell(c_, sx, sy, 8, fill=WHITE, line=None)), bias=-9)
    if s["race"] > 0:
        for q in range(2):
            sg = 1 if q == 0 else -1; col = BEAM_R if q == 0 else BEAM_B
            a = sg * T * s["race"] * 3.2 + q * 1.3
            tail = ring_pts(RING_C, RING_R, RING_Y + 1, 30, a - sg * 1.2, a)
            sc.line3(tail, col, 8.0, 0.95, bias=-8)
            P = tail[-1]; sc.sprite(P, lambda c_, sx, sy, sp, col=col: (glow(c_, sx, sy, 70, col, 0.9), ell(c_, sx, sy, 10, fill=WHITE, line=None)), bias=-9)
    if s["cross"] > 0:
        for a in POINTS:
            P = V(RING_R * math.cos(a), RING_Y + 2, RING_R * math.sin(a))
            fl = 0.5 + 0.5 * math.sin(T * 7 + a * 3)
            sc.sprite(P, lambda c_, sx, sy, sp, fl=fl: (glow(c_, sx, sy, 60 + 70 * fl, YEL, 0.9 * s["cross"]), sparkle(c_, sx, sy, 30 + 30 * fl)), bias=-10)

# ------------------------------------------------------------------ tunnel interior set (1 unit = 1 m; tunnel along x)
TR_ = 2.2
def tunnel_in(sc, s, T):
    F = []; n = 14
    for k in range(-6, 8):
        x0, x1 = k * 12.0, (k + 1) * 12.0
        for q in range(n):
            a0, a1 = TAU * q / n, TAU * (q + 1) / n
            if math.sin((a0 + a1) / 2) < -0.75: continue
            P = lambda x, a: V(x, 1.4 + TR_ * math.sin(a), TR_ * math.cos(a))
            F.append(Face([P(x0, a0), P(x1, a0), P(x1, a1), P(x0, a1)], jitter(CONC, k * 3 + q, 0.02), double=True, tex=stripe_tex(2, (0.5, 0.5, 0.5), 0.2)))
        F.append(up(Face([V(x0, -0.0, -1.5), V(x0, 0, 1.5), V(x1, 0, 1.5), V(x1, 0, -1.5)], (0.62, 0.62, 0.6), outline=False)))
        F.append(up(Face([V(x0, 0.01, 0.9), V(x0, 0.01, 1.1), V(x1, 0.01, 1.1), V(x1, 0.01, 0.9)], YEL, outline=False)))
    sc.faces(F)
    for k in range(-6, 8):                                  # ceiling lights
        sc.sprite(V(k * 12 + 6, 3.45, 0), lambda c_, sx, sy, sp: (glow(c_, sx, sy, min(120, 2.4 * sp), (1, 0.97, 0.85), 0.5), ell(c_, sx, sy, min(30, 0.35 * sp), min(10, 0.12 * sp), fill=WHITE, line=None)), bias=-1)
    nm = s["mag_n"]
    for k in range(-5, 7):
        x0 = k * 15.5
        if s["magnets"] > 0 and (k + 5) / 12 < s["magnets"]:
            col = lc(MAG, (0.85, 0.92, 1.0), s["frost"] * 0.6)
            sc.faces(cyl(x0, 1.0, -0.5, 0.55, 15, col, n=14, axis="x"))
            sc.faces(box(x0 + 1, 0, -0.9, x0 + 1.6, 0.5, -0.1, (0.4, 0.4, 0.45)) + box(x0 + 13.4, 0, -0.9, x0 + 14, 0.5, -0.1, (0.4, 0.4, 0.45)))
            if s["frost"] > 0:
                for q in range(4):
                    r = random.Random(k * 7 + q); ph = (T * 0.4 + r.random()) % 1
                    sc.sprite(V(x0 + r.uniform(1, 14), 0.5 - ph * 0.5, -0.3 + r.uniform(-0.3, 0.6)), lambda c_, sx, sy, sp, ph=ph: ell(c_, sx, sy, min(60, (0.2 + 0.4 * ph) * sp), fill=WHITE, line=None, a=0.6 * (1 - ph) * s["frost"]), bias=-1)
        elif s["pipes"] > 0:
            for dz in (-0.62, -0.38):
                sc.faces(cyl(x0, 1.0, dz, 0.06, 15.5 * clamp(s["pipes"] * 12 - (k + 5)), (0.75, 0.76, 0.8), n=6, axis="x"))
        if s["rf"] and k in (0, 1):
            sc.faces(cyl(x0 + 2, 1.0, -0.5, 0.75, 3.0, COPPER, n=14, axis="x") + cyl(x0 + 6, 1.0, -0.5, 0.75, 3.0, COPPER, n=14, axis="x"))
    if s["vac"]:
        sc.faces(box(-8, 0, -1.7, -6, 1.2, -1.0, hx("#457b9d")) + cyl(-7, 1.2, -1.35, 0.3, 0.6, (0.7, 0.7, 0.72), n=8))
    if s["beam_in"] > 0:
        for q, (dz, col, sg) in enumerate(((-0.62, BEAM_R, 1), (-0.38, BEAM_B, -1))):
            sc.line3([V(-80, 1.0, dz), V(100, 1.0, dz)], col, 0.04, 0.6 * s["beam_in"], bias=-2)
            for j in range(6):
                x = ((T * 40 * s["beam_spd"] * sg + j * 30) % 180) - 80
                sc.sprite(V(x, 1.0, dz), lambda c_, sx, sy, sp, col=col: (glow(c_, sx, sy, min(90, 0.6 * sp), col, 0.9), ell(c_, sx, sy, min(16, 0.08 * sp), fill=WHITE, line=None)), bias=-3)
    if s["bottle"]:
        sc.faces(box(-3, 0, 0.3, 1, 0.9, 1.6, (0.55, 0.45, 0.35)))
        sc.faces(cyl(-1, 0.9, 0.95, 0.22, 1.1, RED, n=12) + cyl(-1, 2.0, 0.95, 0.08, 0.2, (0.6, 0.6, 0.62), n=8))
    for q in range(2):
        if s["people_in"]: human(sc, V(-2 + q * 5, 0, 0.9), -math.pi / 2, T, k=q + 3, shirt=hx("#ff7b00") if q else hx("#ffd166"), pants=hx("#1d3557"), walk=0.0)

# ------------------------------------------------------------------ detector cavern set
DC = V(0, 12, 0)
def cavern(sc, s, T):
    W, H, L = 34.0, 34.0, 60.0
    G = [up(Face([V(-L, 0, -W), V(-L, 0, W), V(L, 0, W), V(L, 0, -W)], (0.5, 0.5, 0.52), outline=False))]
    sc.ground(G)
    sc.faces([Face([V(-L, 0, -W), V(L, 0, -W), V(L, H, -W), V(-L, H, -W)], CAV, tex=stripe_tex(6, (0.4, 0.4, 0.42), 0.2), emis=0.1)])
    for sg in (-1, 1): sc.faces([Face([V(sg * L, 0, -W), V(sg * L, 0, W), V(sg * L, H, W), V(sg * L, H, -W)], lc(CAV, (0, 0, 0), 0.1), double=True)])
    # detector: barrel along x, layers visible at the open end (quarter cut away)
    R = 11.0; Ld = 21.0; x0 = -Ld / 2
    layers = [(11.0, hx("#c1121f")), (8.5, hx("#adb5bd")), (6.5, hx("#ffb703")), (4.2, hx("#2a9d8f")), (2.0, hx("#8ecae6"))]
    for k, (rr, col) in enumerate(layers):
        F = []
        n = 16
        for q in range(n):
            a0, a1 = TAU * q / n, TAU * (q + 1) / n
            if s["cut"] and 0 <= ((a0 + a1) / 2) % TAU < math.pi / 2: continue
            P = lambda x, a: V(x, DC[1] + rr * math.sin(a), DC[2] + rr * math.cos(a))
            F.append(Face([P(x0, a0), P(x0 + Ld, a0), P(x0 + Ld, a1), P(x0, a1)], jitter(col, q, 0.03), double=True, tex=stripe_tex(4, (0, 0, 0), 0.18, vert=True)))
            if k == 0 or True:
                rin = layers[k + 1][0] if k + 1 < len(layers) else 0.3
                Q = lambda r_, a: V(x0 + Ld, DC[1] + r_ * math.sin(a), DC[2] + r_ * math.cos(a))
                F.append(Face([Q(rin, a0), Q(rr, a0), Q(rr, a1), Q(rin, a1)], lc(col, (1, 1, 1), 0.1), double=True))
        sc.faces(F)
    sc.faces(box(x0 + 2, 0, -5, x0 + 5, DC[1] - R + 0.5, 5, YEL) + box(x0 + Ld - 5, 0, -5, x0 + Ld - 2, DC[1] - R + 0.5, 5, YEL))
    sc.line3([V(-L, DC[1], DC[2]), V(L, DC[1], DC[2])], (0.75, 0.76, 0.8), 0.15, 1.0)
    for q in range(5): human(sc, V(x0 + Ld + 4 + q * 2.5, 0, 6 + (q % 2) * 3), -math.pi / 2, T, k=q, shirt=[hx("#ff7b00"), hx("#ffd166"), hx("#4361ee")][q % 3])
    sc.faces(box(x0 + Ld + 12, 0, -14, x0 + Ld + 13, 24, -13, (0.4, 0.4, 0.45)))
    if s["event"] > 0:
        r = random.Random(int(T * 2)); C = V(x0 + Ld - 0.2, DC[1], DC[2])
        for q in range(26):
            a = r.uniform(0, TAU); L_ = r.uniform(3, 10.5) * s["event"]; bend = r.uniform(-0.25, 0.25)
            pts = [C + V(0.3 * j, (L_ * j / 8) * math.sin(a + bend * j / 8), (L_ * j / 8) * math.cos(a + bend * j / 8)) for j in range(9)]
            sc.line3(pts, [YEL, BEAM_R, BEAM_B, hx("#80ed99")][q % 4], 0.12, 1.0, bias=-3)
        sc.sprite(C, lambda c_, sx, sy, sp: (glow(c_, sx, sy, 140, YEL, 0.9 * s["event"]), sparkle(c_, sx, sy, 50 * s["event"])), bias=-4)

# ------------------------------------------------------------------ state
def state(nm, i, lt):
    D = TL[i][1] - TL[i][0]; u = clamp(lt / max(0.5, D * 0.85))
    s = dict(ring=1, glow=0, shafts=1, chain=0, chain_u=0, race=0, cross=0, magnets=1, pipes=1, frost=0, rf=0, vac=0, beam_in=0, beam_spd=1, bottle=0,
             people_in=0, mag_n=12, cut=1, event=0, gold=0)
    if nm == "hook": s.update(glow=1, race=1, ring=1)
    if nm == "tunnel": s.update(ring=clamp(u * 1.3), shafts=1)
    if nm == "pipes": s.update(magnets=0, pipes=clamp(u * 1.2), vac=1)
    if nm == "magnets": s.update(magnets=clamp(u * 1.2))
    if nm in ("cold", "brrr"): s.update(frost=clamp(u * 2) if nm == "cold" else 1)
    if nm == "rock": s.update(people_in=1, magnets=1)
    if nm == "bottle": s.update(bottle=1, people_in=0)
    if nm == "boost": s.update(chain=1, chain_u=clamp(u * 1.1))
    if nm == "push": s.update(rf=1, beam_in=1, beam_spd=lerp(0.3, 2.5, u))
    if nm == "speed": s.update(race=lerp(1, 3, u), glow=1)
    if nm == "smash": s.update(race=2, glow=1, cross=clamp(u * 3 - 1))
    if nm in CAVERN: s["event"] = 0 if nm == "detector" and lt < F_(i, 0.55) else 1
    if nm in ("outro", "cta", "sub"): s.update(gold=1, glow=1, race=1.5, cross=1, chain=1, chain_u=0.9)
    return s
def which_set(nm):
    if nm in AERIAL: return "aerial"
    if nm in CAVERN: return "cavern"
    return "tunnel"

# ------------------------------------------------------------------ cameras
def cams(nm, i, lt, s):
    D = TL[i][1] - TL[i][0]; u = clamp(lt / max(1.0, D))
    C = {
        "hook": (V(0, 0, 0), 0.6 + 0.4 * u, 0.55, 1250 - 120 * u),
        "tunnel": (V(0, 0, 0), 0.9 + 0.3 * u, 0.75, 1200),
        "rock": (V(10, 1.3, 0), 1.5, 0.03, 12),
        "pipes": (V(2, 1.0, 0.4), 1.5 + 0.06 * u, 0.1, 7.5),
        "magnets": (V(2, 1.0, 0.4), 1.52 + 0.06 * u, 0.12, 9.5),
        "cold": (V(3, 0.9, 0.3), 1.45 + 0.06 * u, 0.14, 6.5),
        "brrr": (V(3, 0.9, 0.3), 1.5 + 0.04 * u, 0.14, 6.0),
        "bottle": (V(-1, 1.4, 0.8), 1.45 + 0.1 * u, 0.12, 3.6),
        "boost": (V(-360, 0, 400), 0.7 + 0.2 * u, 0.85, 520),
        "push": (V(0, 1.0, 0.4), 1.52 + 0.05 * u, 0.12, 8.0),
        "speed": (V(0, 0, 0), 1.6 + 0.3 * u, 0.62, 1150),
        "smash": (V(RING_R, 0, 0), 2.0 + 0.3 * u, 0.6, 560),
        "detector": (DC + V(4, -2, 0), 1.25 + 0.25 * u, 0.15, 52),
        "find": (DC + V(8, -1, 0), 1.45 + 0.1 * u, 0.12, 46),
        "discover": (DC + V(8, -1, 0), 1.55 + 0.1 * u, 0.12, 44),
    }
    if nm in C:
        t, y, p, d = C[nm]
        if which_set(nm) == "cavern": t = t - V(0, 0.15 * d, 0)
        return (t, y, p, d)
    tt = TL[i][0] - TL[IDX["outro"]][0] + lt
    return (V(0, 0, 0), 2.6 + 0.03 * tt, 0.6, 1250)

# ------------------------------------------------------------------ 2D insets
def deep_inset(c, lt, i, words):
    a = prog(lt, wat(words, "underground") - 0.2, 0.4)
    if a <= 0: return
    x0, y0, w, h = 130, 900, VW - 260, 330
    panel(c, x0, y0, w, h, a)
    rrect(c, x0 + 30, y0 + 60, w - 60, h - 90, 12, fill=hx("#9c7a54"), line=None, a=a)
    rrect(c, x0 + 30, y0 + 50, w - 60, 20, 6, fill=GRASS, line=None, a=a)
    for q in range(4): rrect(c, x0 + 70 + q * 50, y0 + 20, 30, 30 + q * 6, 3, fill=hx("#e9ecef"), lw=2, a=a)
    ell(c, VW / 2 + 120, y0 + h - 70, 30, fill=CONC, lw=4, a=a); ell(c, VW / 2 + 120, y0 + h - 70, 18, fill=(0.2, 0.2, 0.22), line=None, a=a)
    c.set_source_rgba(*RED, a); c.set_line_width(5); c.move_to(VW / 2 + 220, y0 + 70); c.line_to(VW / 2 + 220, y0 + h - 70); c.stroke()
    text(c, "100 m", VW / 2 + 300, y0 + h / 2 + 10, 44, RED, font=FONT_T, bold=False, a=a)
def rock_inset(c, lt, i, words, T):
    a = prog(lt, F_(i, 0.1), 0.4)
    if a <= 0: return
    x0, y0, w, h = 130, 900, VW - 260, 330
    panel(c, x0, y0, w, h, a)
    rrect(c, x0 + 30, y0 + 30, w - 60, h - 60, 16, fill=hx("#8d7b68"), line=None, a=a)
    ell(c, VW / 2, y0 + h / 2, 60, fill=CONC, lw=5, a=a); ell(c, VW / 2, y0 + h / 2, 38, fill=(0.2, 0.2, 0.25), line=None, a=a)
    glow(c, VW / 2, y0 + h / 2, 50, BEAM_B, 0.6 * a)
    for q in range(8):
        ang = TAU * q / 8; L = 90 + 20 * math.sin(T * 4 + q)
        c.set_source_rgba(*YEL, 0.8 * a); c.set_line_width(5); c.move_to(VW / 2 + 70 * math.cos(ang), y0 + h / 2 + 70 * math.sin(ang)); c.line_to(VW / 2 + L * math.cos(ang), y0 + h / 2 + L * math.sin(ang)); c.stroke()
    check(c, x0 + w - 70, y0 + 60, 32, True, a); label(c, "ROCK = SHIELD", VW / 2, y0 + h - 30, 40, col=WHITE, bg=OUT, pop=a)
def proton_inset(c, lt, i, words, T):
    a = prog(lt, wat(words, "electricity") - 0.2, 0.4)
    if a <= 0: return
    x0, y0, w, h = 130, 900, VW - 260, 330
    panel(c, x0, y0, w, h, a)
    sp = clamp((lt - wat(words, "strips")) / 1.2)
    cx, cy = x0 + 220, y0 + h / 2
    ell(c, cx, cy, 30, fill=BEAM_R, lw=4, a=a); text(c, "+", cx, cy + 4, 44, WHITE, font=FONT_T, bold=False, a=a)
    ell(c, cx, cy, 100, fill=None, line=(0.4, 0.4, 0.5), lw=3, a=a * (1 - sp))
    ea = T * 3; ex, ey = cx + 100 * math.cos(ea) + sp * 260, cy + 100 * math.sin(ea) - sp * 60
    ell(c, ex, ey, 16, fill=BEAM_B, lw=3, a=a); text(c, "-", ex, ey + 2, 34, WHITE, font=FONT_T, bold=False, a=a)
    text(c, "PROTON", cx, y0 + h - 30, 34, OUT, font=FONT_T, bold=False, a=a)
    if sp > 0.5: bolt(c, x0 + w - 120, y0 + 110, 50, a=a)
def speed_counter(c, lt, i, words):
    p = prog(lt, wat(words, "eleven") - 0.2, 0.4)
    if p <= 0: return
    v = clamp((lt - wat(words, "eleven")) / 1.4)
    label(c, f"{int(v * 11245):,} LAPS", VW / 2, 1120, 74, col=OUT, bg=GOLD, pop=p)
    label(c, "EVERY SECOND!", VW / 2, 1230, 54, col=WHITE, bg=RED, pop=p)
def overlays(c, T, i, lt, nm, s):
    words = META[i]["words"]
    def at(k): return words[min(k, len(words) - 1)][1]
    STEPS = {"tunnel": (1, "A RING TUNNEL"), "rock": (1, "A RING TUNNEL"), "pipes": (2, "TWO EMPTY PIPES"), "magnets": (3, "GIANT MAGNETS"), "cold": (4, "SUPER COLD"),
             "brrr": (4, "SUPER COLD"), "bottle": (5, "A BOTTLE OF GAS"), "boost": (6, "SPEED UP"), "push": (7, "PUSH AND BEND"), "speed": (7, "PUSH AND BEND"),
             "smash": (8, "SMASH!"), "detector": (9, "A GIANT CAMERA")}
    if nm in STEPS: stepper(c, STEPS[nm][0], STEPS[nm][1], lt if nm not in ("rock", "brrr", "speed") else 1.0)
    if nm == "hook":
        title(c, "HOW TO BUILD AN", VW / 2, 230, 74, WHITE, pop=prog(lt, 0.0, 0.4))
        title(c, "ATOM", VW / 2, 350, 130, GOLD, pop=prog(lt, 0.15, 0.4)); title(c, "SMASHER", VW / 2, 480, 120, GOLD, pop=prog(lt, 0.25, 0.4))
        p = prog(lt, wat(words, "countries"), 0.35)
        if p > 0: label(c, "UNDER 2 COUNTRIES!", VW / 2, 1120, 54, col=WHITE, bg=BLUE, pop=p)
        p = prog(lt, wat(words, "light"), 0.35)
        if p > 0: label(c, "ALMOST LIGHT SPEED", VW / 2, 1220, 50, col=OUT, bg=GOLD, pop=p)
    elif nm == "tunnel":
        p = prog(lt, wat(words, "twenty"), 0.35)
        if p > 0: label(c, "27 KM AROUND", VW / 2, 760, 60, col=OUT, bg=GOLD, pop=p)
        deep_inset(c, lt, i, words)
    elif nm == "rock": rock_inset(c, lt, i, words, T)
    elif nm == "pipes":
        p = prog(lt, wat(words, "air"), 0.35)
        if p > 0: label(c, "ALL THE AIR PUMPED OUT", VW / 2, 1120, 48, col=WHITE, bg=BLUE, pop=p)
        p = prog(lt, wat(words, "emptier"), 0.35)
        if p > 0: label(c, "EMPTIER THAN SPACE", VW / 2, 1220, 52, col=OUT, bg=GOLD, pop=p)
    elif nm == "magnets":
        p = prog(lt, wat(words, "thousand"), 0.35)
        if p > 0: label(c, "1,232 MAGNETS", VW / 2, 1120, 60, col=WHITE, bg=MAG, pop=p)
        p = prog(lt, wat(words, "bus"), 0.35)
        if p > 0: label(c, "EACH = A BUS", VW / 2, 1220, 56, col=OUT, bg=GOLD, pop=p)
    elif nm == "cold":
        p = prog(lt, wat(words, "helium"), 0.35)
        if p > 0: label(c, "LIQUID HELIUM", VW / 2, 1120, 58, col=WHITE, bg=BLUE, pop=p)
        p = prog(lt, wat(words, "colder"), 0.35)
        if p > 0: label(c, "-271 °C", VW / 2, 1230, 80, col=OUT, bg=hx("#caf0f8"), pop=p)
    elif nm == "brrr":
        p = prog(lt, 0.1, 0.3)
        if p > 0: title(c, "BRRR!", VW / 2, 1150, 150, hx("#caf0f8"), pop=p)
    elif nm == "bottle": proton_inset(c, lt, i, words, T)
    elif nm == "boost":
        p = prog(lt, wat(words, "smaller"), 0.35)
        if p > 0: label(c, "SMALL RINGS FIRST", VW / 2, 1120, 54, col=OUT, bg=GOLD, pop=p)
        p = prog(lt, wat(words, "big"), 0.35)
        if p > 0: label(c, "THEN THE BIG RING", VW / 2, 1220, 54, col=WHITE, bg=BLUE, pop=p)
    elif nm == "push":
        p = prog(lt, wat(words, "faster"), 0.35)
        if p > 0: label(c, "FASTER AND FASTER", VW / 2, 1120, 54, col=WHITE, bg=RED, pop=p)
        p = prog(lt, wat(words, "bend"), 0.35)
        if p > 0: label(c, "MAGNETS BEND THE PATH", VW / 2, 1220, 48, col=WHITE, bg=MAG, pop=p)
    elif nm == "speed": speed_counter(c, lt, i, words)
    elif nm == "smash":
        p = prog(lt, wat(words, "opposite"), 0.35)
        if p > 0: label(c, "OPPOSITE WAYS", VW / 2, 1120, 56, col=WHITE, bg=BLUE, pop=p)
        p = prog(lt, wat(words, "four"), 0.35)
        if p > 0: label(c, "4 CRASH POINTS", VW / 2, 1220, 56, col=OUT, bg=GOLD, pop=p)
    elif nm == "detector":
        p = prog(lt, wat(words, "five"), 0.35)
        if p > 0: label(c, "5 FLOORS TALL", VW / 2, 1120, 56, col=OUT, bg=GOLD, pop=p)
        p = prog(lt, wat(words, "millions"), 0.35)
        if p > 0: label(c, "MILLIONS OF PICTURES / SEC", VW / 2, 1220, 44, col=WHITE, bg=RED, pop=p)
    elif nm == "find":
        p = prog(lt, 0.1, 0.3)
        if p > 0: title(c, "WHAT DO THEY FIND?", VW / 2, 1150, 80, WHITE, pop=p)
    elif nm == "discover":
        p = prog(lt, wat(words, "new"), 0.35)
        if p > 0: title(c, "BRAND NEW PARTICLES!", VW / 2, 1150, 76, GOLD, pop=p)
    elif nm == "outro":
        title(c, "ATOM SMASHER", VW / 2, 250, 104, GOLD, pop=prog(lt, 0.0, 0.4))
        items = [("A GIANT RING", "ring"), ("SUPER COLD MAGNETS", "cold"), ("A GIANT CAMERA", "camera")]
        for k, (t_, key) in enumerate(items):
            p = prog(lt, wat(words, key), 0.3)
            if p <= 0: continue
            y = 430 + k * 110; check(c, 150, y, 36 * pop_k(p), True); text(c, t_, 205, y, 56, WHITE, font=FONT_T, anchor="l", bold=False, stroke=OUT, sw=9, a=p)
    elif nm == "cta":
        cta_vertical(c, T, lt, words, "MARS BASE", "QUAKE TOWER", "a base on Mars", "survives earthquakes",
                     widx(words, "base") - 2, widx(words, "tower") - 2, widx(words, "or"), widx(words, "tell"))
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
    st = which_set(nm)
    if st == "aerial":
        gold = s["gold"]
        top = lc((0.2, 0.45, 0.85), (0.25, 0.25, 0.5), gold); mid = lc((0.5, 0.72, 0.95), (0.92, 0.55, 0.42), gold); hor = lc((0.85, 0.92, 0.97), (1.0, 0.74, 0.5), gold)
        sun = lc((-0.45, 0.62, 0.62), (-0.7, 0.42, 0.55), gold)
        sky(c, cam, top, mid, hor, sun_dir=sun, sun_col=lc((1, 0.95, 0.8), (1, 0.62, 0.32), gold)); mountains(c, cam, hor); clouds(c, cam, T, a=0.8)
        sc = Scene(cam, light=sun, amb=0.55, fog=hor, fog_d=0.00025, sun=lc((1.0, 0.97, 0.9), (1.0, 0.75, 0.55), gold), shadow_a=0.15)
        aerial(sc, s, T); sc.render(c)
        if gold: sun_rays(c, cam, sun, 0.5, T)
    else:
        g = cairo.LinearGradient(0, 0, 0, VH); g.add_color_stop_rgb(0, 0.25, 0.26, 0.3); g.add_color_stop_rgb(1, 0.45, 0.46, 0.5); c.set_source(g); c.paint()
        sc = Scene(cam, light=(-0.3, 0.9, 0.4), amb=0.68, fog=(0.4, 0.42, 0.46), fog_d=0.004 if st == "tunnel" else 0.0015, shadow_a=0.0)
        if st == "tunnel": tunnel_in(sc, s, T)
        else: cavern(sc, s, T)
        sc.render(c)
        if s["frost"] > 0: shade(c, hx("#caf0f8"), 0.12 * s["frost"])
    vignette(c, 0.3)
    overlays(c, T, i, lt, nm, s)

if __name__ == "__main__":
    main(frame)
