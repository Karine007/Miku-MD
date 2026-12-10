"""How to Build a Solar Power Tower - vertical 3D explainer (1080x1920).   AUDIO=<dir> python3 solar.py stills all 0.6 | render"""
import os, sys
os.environ.setdefault("ENGINE_SIZE", "1080x1920")
HERE = os.path.dirname(os.path.abspath(__file__)); EXPL = os.path.dirname(HERE); ROOT = os.path.dirname(EXPL)
sys.path.insert(0, ROOT); sys.path.insert(0, EXPL); sys.path.insert(0, HERE)
from engine import *
from world import sky, mountains, clouds, vignette, sun_rays
from cta import like_sub
from common2d import stepper, check, bolt, panel, cta_vertical, widx, wat
from kit3d import *
from script import LINES
AUDIO = os.environ.get("AUDIO", "/tmp/claude-0/s/512809031977/scratchpad/solar/audio")

NAMES = [l[2] for l in LINES]
PAD = {i: 0.45 for i in range(len(LINES))}
for nm in ("hook", "glass", "night", "shift", "homes", "outro", "cta"): PAD[NAMES.index(nm)] = 0.8
PAD[len(LINES) - 1] = 2.5
META, TL, TOTAL, ORDER = setup(LINES, os.path.join(AUDIO, "lines.json"), PAD, start=0.4)
IDX = {n: k for k, n in enumerate(ORDER)}
cam = Cam(fov=60)
SUB_Y = VH - 560

# ------------------------------------------------------------------ palette + layout
SAND = hx("#e3b77d"); SAND2 = hx("#d39f63"); CONC = (0.84, 0.83, 0.8); CONC_D = (0.62, 0.62, 0.62); MIRROR = hx("#a9c9e8"); FRAME = (0.55, 0.57, 0.6)
HOT = hx("#ff7b00"); HOTW = hx("#ffd166"); COLD = hx("#4895ef"); YEL = hx("#ffc300"); TANK_H = hx("#e76f51"); TANK_C = hx("#8ecae6")
TH = 200.0; RCV0, RCV1 = 172.0, 192.0; RCV = V(0, (RCV0 + RCV1) / 2, 0)
HOTT = V(-38, 0, 34); COLDT = V(-38, 0, -34); PB = V(-86, 0, 0); TOWN = V(-1500, 0, 500)
def field():
    out = []; r = 120.0; ring = 0
    while r < 640:
        n = int(TAU * r / 15.0); off = (ring % 2) * 0.5
        for k in range(n):
            a = TAU * (k + off) / n
            x, z = r * math.cos(a), r * math.sin(a)
            if x < -40 and abs(z) < 26 + (r - 120) * 0.02 and r < 400: continue      # service road to the power block
            out.append((x, z, r, a))
        r += 26.0; ring += 1
    out.sort(key=lambda m: (m[2], m[3]))
    return out
FIELD = field()
SUN_TRACK = lambda t: norm(V(math.cos(t) * 0.75, 0.45 + 0.4 * math.sin(clamp(t / math.pi) * math.pi), -0.45))

# ------------------------------------------------------------------ ground
_S = {}
def ground_static():
    if _S: return _S
    G = []; cell = 120
    for i in range(-20, 20):
        for j in range(-20, 20):
            x0, z0 = i * cell, j * cell
            G.append(Face([V(x0, 0, z0), V(x0, 0, z0 + cell), V(x0 + cell, 0, z0 + cell), V(x0 + cell, 0, z0)], jitter(lc(SAND, SAND2, 0.5 + 0.5 * math.sin(i * 0.7 + j * 0.4)), i * 13 + j, 0.03),
                          outline=False, tex=dots_tex(i * 7 + j, 40, (0.6, 0.42, 0.25), 0.35)))
    G.append(Face([V(-9000, -0.5, -9000), V(-9000, -0.5, 9000), V(9000, -0.5, 9000), V(9000, -0.5, -9000)], SAND2, outline=False, bias=-50))
    road = [Face([V(-30, 0.05, -5), V(-30, 0.05, 5), V(-1500, 0.05, 505), V(-1500, 0.05, 495)], (0.4, 0.38, 0.36), outline=False, bias=5)]
    road.append(Face([V(-30, 0.06, -8), V(-30, 0.06, 8), V(-110, 0.06, 8), V(-110, 0.06, -8)], (0.45, 0.43, 0.4), outline=False, bias=6))
    _S.update(G=G, road=road)
    r = random.Random(3); B = []
    for k in range(60):
        x, z = TOWN[0] + r.uniform(-160, 160), TOWN[2] + r.uniform(-120, 120); w, d, h = r.uniform(10, 22), r.uniform(10, 18), r.uniform(5, 14)
        B.append((x, z, w, d, h, k))
    _S["town"] = B
    return _S

# ------------------------------------------------------------------ tower + receiver
def tower(sc, s, T):
    k = s["tower"]
    if k <= 0: return
    h = TH * k
    F = cyl(0, 0, 0, 10, h, CONC, n=20, r2=lerp(10, 7.5, k), caps=True)
    for f in F:
        if abs(f.n[1]) < 0.5: f.tex = stripe_tex(int(12 * k) + 1, (0.5, 0.5, 0.52), 0.25)
    sc.faces(F)
    if k < 1:                                                       # slip-form ring + crane at the top
        sc.faces(cyl(0, h - 1, 0, lerp(10, 7.5, k) + 1.5, 3, YEL, n=20))
        sc.faces(box(14, 0, -1.5, 17, h + 30, 1.5, YEL, sides="fklr", tex={q: stripe_tex(int(h / 6) + 2, (0.3, 0.25, 0), 0.5) for q in "fklr"}))
        sc.line3([V(15.5, h + 30, 0), V(-50, h + 30, 0)], YEL, 1.2, 1.0)
        return
    if s["rcv"] <= 0: return
    glow_k = s["heat"]
    col = lc((0.1, 0.1, 0.12), HOT, glow_k * 0.6)
    R = cyl(0, RCV0, 0, 10.5, (RCV1 - RCV0) * min(1, s["rcv"]), col, n=24, caps=False, emis=0.85 * glow_k)
    for f in R: f.tex = stripe_tex(10, lc((0.25, 0.25, 0.28), HOTW, glow_k), 0.6, vert=True)
    sc.faces(R)
    sc.faces(cyl(0, RCV1, 0, 9, 6, CONC, n=20) + cyl(0, RCV1 + 6, 0, 4, 4, CONC_D, n=12))
    if glow_k > 0.05:
        sc.sprite(RCV, lambda c_, sx, sy, sp: (glow(c_, sx, sy, min(900, 50 * sp), HOT, 0.55 * glow_k), glow(c_, sx, sy, min(500, 22 * sp), (1, 0.97, 0.85), 0.8 * glow_k)), bias=-30)

# ------------------------------------------------------------------ heliostats
def mirror_normal(x, z, sun, tracking):
    P = V(x, 5, z)
    if not tracking: return V(0, 1, 0)
    to_r = norm(RCV - P); return norm(to_r + sun)
def heliostats(sc, s, T):
    n = int(len(FIELD) * s["mirrors"] + 1e-6)
    if n <= 0: return
    sun = s["sun"]; trk = s["track"]; stow = s["stow"]
    beams = s["beams"]; cp = cam.p
    for k, (x, z, r, a) in enumerate(FIELD[:n]):
        d = math.hypot(x - cp[0], z - cp[2])
        P = V(x, 5, z)
        nrm = norm(lc(V(0, 1, 0), mirror_normal(x, z, sun, True), trk * (1 - stow)))
        nrm = V(*nrm)
        rt = cross(V(0, 1, 0), nrm); rt = norm(rt) if length(rt) > 1e-3 else V(1, 0, 0); upv = cross(nrm, rt)
        w, h = 5.0, 3.6
        q = [P - rt * w - upv * h, P + rt * w - upv * h, P + rt * w + upv * h, P - rt * w + upv * h]
        shine = s["shine"]
        col = lc(MIRROR, (1, 1, 1), 0.25 * (0.5 + 0.5 * math.sin(k * 1.7 + T))) if not s["night"] else (0.2, 0.24, 0.35)
        if s["dusty"] > 0 and k % 3 == 0: col = lc(col, SAND2, s["dusty"])
        f = Face(q, col, spec=0.7, emis=0.25 * shine, double=True, outline=d < 220)
        if dot(f.n, nrm) < 0: f.V = f.V[::-1]; f.n = -f.n
        sc.faces([f])
        if d < 260: sc.line3([V(x, 0, z), V(x, 4.3, z)], FRAME, 0.35, 1.0)
        if beams > 0 and k % 9 == 0:
            ph = 0.5 + 0.5 * math.sin(T * 3 + k)
            sc.line3([P, RCV], (1, 0.92, 0.6), 0.5, 0.12 * beams * (0.6 + 0.4 * ph), bias=-10)

# ------------------------------------------------------------------ salt tanks + power block
def tanks(sc, s, T):
    if s["plant"] <= 0: return
    for C, col in ((HOTT, TANK_H), (COLDT, TANK_C)):
        F = cyl(C[0], 0, C[2], 16, 14, col, n=24, caps=True)
        for f in F:
            if abs(f.n[1]) < 0.5: f.tex = stripe_tex(4, (0, 0, 0), 0.15)
        sc.faces(F)
    # power block: steam generator, turbine hall, air-cooled condenser
    x, z = PB[0], PB[2]
    sc.faces(box(x - 12, 0, z - 10, x + 6, 22, z + 10, hx("#e9ecef"), tex={"f": win_tex(4, 2), "k": win_tex(4, 2)}))
    sc.faces(cyl(x - 4, 22, z - 4, 2.2, 14, (0.7, 0.7, 0.72), n=10) + cyl(x - 4, 22, z + 4, 2.2, 14, (0.7, 0.7, 0.72), n=10))
    sc.faces(box(x - 40, 0, z - 16, x - 14, 14, z + 16, hx("#adb5bd"), tex={"f": stripe_tex(6, (0.3, 0.3, 0.3), 0.3, vert=True)}))
    for q in range(6):
        fx, fz = x - 36 + (q % 3) * 9, z - 9 + (q // 3) * 18
        sc.faces(cyl(fx, 14, fz, 3.4, 1.2, (0.35, 0.36, 0.4), n=12))
        a = T * 6 + q
        sc.line3([V(fx + 3 * math.cos(a), 15.4, fz + 3 * math.sin(a)), V(fx - 3 * math.cos(a), 15.4, fz - 3 * math.sin(a))], (0.85, 0.85, 0.88), 0.6, 1.0, bias=-0.5)
    if s["steam"] > 0:
        for q in range(10):
            ph = (T * 0.5 + q / 10) % 1
            for sx_ in (-4, 4):
                sc.sprite(V(x - 4 + ph * 4, 37 + ph * 22, z + sx_), lambda c_, sx, sy, sp, ph=ph: ell(c_, sx, sy, min(200, (2 + 6 * ph) * sp), fill=(0.97, 0.97, 0.99), line=None, a=0.55 * (1 - ph) * s["steam"]), bias=-2)
    # pipes
    if s["pipes"] > 0:
        up_ = [V(2, RCV0, 6), V(4, 2, 12), HOTT + V(10, 14, 0)]
        dn = [COLDT + V(10, 14, 0), V(4, 2, -12), V(2, RCV0, -6)]
        h2p = [HOTT + V(-8, 10, -6), V(x + 6, 12, z + 6)]; p2c = [V(x + 6, 12, z - 6), COLDT + V(-8, 10, 6)]
        for pts, col in ((up_, HOT), (dn, COLD), (h2p, HOT), (p2c, COLD)):
            tube(sc, pts, lc(col, (0.5, 0.5, 0.5), 0.2), 1.0)
            if s["flow"] > 0: flow_dots(sc, pts, T, col=lc(col, (1, 1, 1), 0.3), n=8, speed=0.35, r=1.1)
        if s["flow"] > 0:
            flow_dots(sc, [V(1, RCV1 - 2, 0), V(1, RCV0, 6)], T, col=HOTW, n=3, speed=0.5, r=1.1)

def town(sc, s, T):
    if not s["town"]: return
    S = ground_static(); lit = s["town_lit"]
    for (x, z, w, d, h, k) in S["town"]:
        on = (k / 60) < lit
        sc.faces(box(x - w / 2, 0, z - d / 2, x + w / 2, h, z + d / 2, [hx("#f1e3c8"), hx("#e9ecef"), hx("#ffd6a5")][k % 3],
                     tex={q: win_tex(3, max(1, int(h / 4)), lit=on and (s["night"] or s["town_glow"])) for q in "fklr"}))
    pyl = [V(-110 + (TOWN[0] + 110) * q / 9, 0, (TOWN[2]) * q / 9) for q in range(10)]
    for P in pyl:
        sc.faces(box(P[0] - 1, 0, P[2] - 1, P[0] + 1, 26, P[2] + 1, (0.5, 0.5, 0.55), sides="fklr")); sc.faces(box(P[0] - 0.5, 24, P[2] - 7, P[0] + 0.5, 25, P[2] + 7, (0.5, 0.5, 0.55)))
    for side in (-6, 6):
        pts = [P + V(0, 24, side) for P in pyl]
        sc.line3(pts, (0.25, 0.25, 0.28), 0.2, 0.9)
        if s["power_flow"] > 0: flow_dots(sc, pts, T, col=HOTW, n=14, speed=0.25, r=1.8, bias=-2)

def robots(sc, s, T):
    if not s["robots"]: return
    for q in range(4):
        r = 133 + q * 26; a = T * 0.04 * (1 if q % 2 else -1) + q * 1.3
        x, z = r * math.cos(a), r * math.sin(a); yaw = -a
        F = box(-3, 0.6, -1.6, 3, 2.4, 1.6, YEL) + box(-1, 2.4, -1.2, 2, 3.6, 1.2, WHITE, tex={"f": win_tex(1, 1), "r": win_tex(1, 1)})
        F += cyl(-2, 0, -1.7, 0.7, 0.4, (0.2, 0.2, 0.2), axis="z", n=8) + cyl(2, 0, -1.7, 0.7, 0.4, (0.2, 0.2, 0.2), axis="z", n=8)
        sc.faces(rot_faces(xform(F, lambda p: V(p[0] + x, p[1], p[2] + z)), V(x, 0, z), yaw))
        for j in range(8):
            ph = (T * 1.5 + j / 8) % 1; off = V(-math.sin(a), 0, math.cos(a)) * (3 + 6 * ph)
            for sg in (-1, 1):
                Pp = V(x, 3 + 2 * ph, z) + off * sg
                sc.sprite(Pp, lambda c_, sx, sy, sp, ph=ph: ell(c_, sx, sy, min(20, (0.4 + 0.8 * ph) * sp), fill=hx("#bde0fe"), line=None, a=0.8 * (1 - ph)), bias=-1)

# ------------------------------------------------------------------ state
BUILD = ["desert", "tower", "receiver", "mirrors", "track", "hot", "glass", "salt", "steam", "loop", "night", "shift", "robots", "homes"]
def state(nm, i, lt):
    D = TL[i][1] - TL[i][0]; u = clamp(lt / max(0.5, D * 0.85))
    s = dict(tower=1, rcv=1, mirrors=1, track=1, stow=0, beams=1, heat=1, shine=1, sun=SUN_TRACK(1.2), plant=1, pipes=1, flow=1, steam=1, night=0,
             town_lit=1, town_glow=0, power_flow=1, robots=0, dusty=0, gold=0, town=1)
    if nm in BUILD:
        k = BUILD.index(nm)
        def done(n): return BUILD.index(n) < k
        s.update(tower=0, rcv=0, mirrors=0, track=0, beams=0, heat=0, shine=0, plant=0, pipes=0, flow=0, steam=0, town_lit=0, power_flow=0, town=1 if k >= BUILD.index("steam") else 0)
        if nm == "tower": s["tower"] = clamp(u * 1.15)
        if done("tower"): s["tower"] = 1
        if nm == "receiver": s["rcv"] = clamp(u * 1.4)
        if done("receiver"): s["rcv"] = 1
        if nm == "mirrors": s["mirrors"] = clamp(u * 1.1)
        if done("mirrors"): s["mirrors"] = 1
        if nm == "track":
            s.update(track=clamp(u * 2.5), sun=SUN_TRACK(lerp(0.5, 1.6, u)), beams=clamp(u * 3 - 1.2), shine=clamp(u * 3 - 1.2), heat=clamp(u * 2 - 1.2) * 0.5)
        if done("track"): s.update(track=1, beams=1, shine=1)
        if nm == "hot": s["heat"] = lerp(0.5, 1.0, u)
        if done("hot"): s["heat"] = 1
        if nm == "salt": s.update(plant=1, pipes=1, flow=clamp(u * 3))
        if done("salt"): s.update(plant=1, pipes=1, flow=1)
        if nm == "steam": s["steam"] = clamp(u * 2); s["power_flow"] = clamp(u * 2 - 1)
        if done("steam"): s.update(steam=1, power_flow=1, town_lit=1)
        if nm in ("night", "shift"):
            dk = clamp(u * 2) if nm == "night" else 1
            s.update(night=dk, track=1 - dk, stow=dk, beams=1 - dk, heat=(1 - dk) * 1.0, shine=1 - dk, sun=SUN_TRACK(lerp(1.6, 3.0, dk)), town_lit=1)
        if nm == "robots": s.update(robots=1, dusty=clamp(1 - u * 1.4))
        if nm == "homes": s.update(town_lit=clamp(u * 1.2), town_glow=1)
    if nm in ("outro", "cta", "sub"): s.update(gold=1, sun=norm(V(-0.85, 0.28, -0.45)))
    if nm == "hook": s.update(sun=SUN_TRACK(1.3))
    return s

# ------------------------------------------------------------------ cameras
def cams(nm, i, lt, s):
    D = TL[i][1] - TL[i][0]; u = clamp(lt / max(1.0, D))
    C = {
        "hook": (V(0, 70, 0), 0.6 + 0.5 * u, 0.3 + 0.05 * u, 820 - 120 * u),
        "desert": (V(0, 0, 0), 0.4 + 0.2 * u, 0.4, 1300),
        "tower": (V(0, 90, 0), 0.8 + 0.3 * u, 0.12, 430),
        "receiver": (V(0, 182, 0), 1.5 + 0.6 * u, 0.15, 75),
        "mirrors": (V(0, 30, 0), 2.0 + 0.4 * u, 0.62 - 0.1 * u, 900),
        "track": (V(120, 10, 120), 2.4 + 0.3 * u, 0.25, 260),
        "hot": (V(0, 180, 0), 2.9 + 0.3 * u, 0.05, 140),
        "glass": (V(0, 120, 0), 3.2 + 0.2 * u, 0.2, 450),
        "salt": (V(-30, 40, 0), 3.9 + 0.4 * u, 0.25, 210),
        "steam": (V(-80, 20, 0), 4.6 + 0.4 * u, 0.3, 150),
        "loop": (V(-40, 60, 0), 5.2 + 0.4 * u, 0.2, 260),
        "night": (V(0, 60, 0), 0.4 + 0.3 * u, 0.12, 620),
        "shift": (TOWN + V(150, 10, -60), 0.9 + 0.2 * u, 0.22, 480),
        "robots": (V(150, 0, 60), 1.6 + 0.4 * u, 0.28, 110),
        "homes": (TOWN + V(60, 0, -30), 1.0 + 0.3 * u, 0.32, 330),
    }
    if nm in C: return C[nm]
    tt = TL[i][0] - TL[IDX["outro"]][0] + lt
    return (V(0, 80, 0), 2.6 + 0.03 * tt, 0.2 - 0.002 * tt, 760)

# ------------------------------------------------------------------ night sky
STARS = [(random.Random(k).uniform(0, TAU), math.asin(random.Random(k * 7 + 1).uniform(0.02, 1)), random.Random(k * 3).uniform(0.6, 2.2)) for k in range(500)]
def night_sky(c, T, a):
    if a <= 0: return
    g = cairo.LinearGradient(0, 0, 0, VH); g.add_color_stop_rgb(0, 0.02, 0.03, 0.09); g.add_color_stop_rgb(0.6, 0.06, 0.08, 0.2); g.add_color_stop_rgb(1, 0.22, 0.14, 0.24)
    c.set_source(g); c.paint_with_alpha(a)
    for k, (az, el, sz) in enumerate(STARS):
        d = V(math.cos(el) * math.cos(az), math.sin(el), math.cos(el) * math.sin(az)); p = cam.proj(cam.p + d * 8000)
        if p: c.set_source_rgba(1, 1, 0.95, a * (0.65 + 0.35 * math.sin(T * 3 + k))); c.arc(p[0], p[1], sz, 0, TAU); c.fill()

# ------------------------------------------------------------------ 2D insets
def compare_inset(c, lt, i, words):
    a = prog(lt, wat(words, "taller") - 0.2, 0.4)
    if a <= 0: return
    x0, y0, w, h = 640, 760, 340, 480
    panel(c, x0, y0, w, h, a)
    base = y0 + h - 50
    rrect(c, x0 + 50, base - 380, 70, 380, 10, fill=CONC, lw=4, a=a); rrect(c, x0 + 40, base - 380, 90, 50, 10, fill=(0.15, 0.15, 0.17), lw=4, a=a)
    rrect(c, x0 + 190, base - 330, 100, 330, 6, fill=hx("#90e0ef"), lw=4, a=a)
    for q in range(16): c.set_source_rgba(*OUT, 0.4 * a); c.set_line_width(2); c.move_to(x0 + 190, base - 20 * q); c.line_to(x0 + 290, base - 20 * q); c.stroke()
    text(c, "50 FLOORS", x0 + 240, base + 25, 26, OUT, font=FONT_T, bold=False, a=a)
def track_inset(c, lt, i, T):
    a = prog(lt, F_(i, 0.15), 0.4)
    if a <= 0: return
    x0, y0, w, h = 120, 900, VW - 240, 340
    panel(c, x0, y0, w, h, a)
    u = clamp((lt - F_(i, 0.15)) / F_(i, 0.7))
    sa = lerp(math.pi * 0.9, math.pi * 0.15, u); sx, sy = VW / 2 + 330 * math.cos(sa), y0 + 280 - 220 * math.sin(sa)
    ell(c, sx, sy, 34, fill=GOLD, lw=4, a=a)
    tx, ty = x0 + w - 120, y0 + 80
    rrect(c, tx - 16, ty - 10, 32, 210, 6, fill=CONC, lw=3, a=a); rrect(c, tx - 22, ty - 20, 44, 34, 8, fill=(0.15, 0.15, 0.17), lw=3, a=a)
    mx, my = VW / 2 - 140, y0 + 270
    d_s = norm(V(sx - mx, sy - my, 0)); d_t = norm(V(tx - mx, ty - my, 0)); nn = norm(d_s + d_t)
    ang = math.atan2(nn[1], nn[0]) + math.pi / 2
    c.save(); c.translate(mx, my); c.rotate(ang); rrect(c, -70, -8, 140, 16, 4, fill=MIRROR, lw=4, a=a); c.restore()
    rrect(c, mx - 5, my, 10, 50, 3, fill=FRAME, lw=2, a=a)
    c.set_source_rgba(*GOLD, 0.8 * a); c.set_line_width(5); c.move_to(sx, sy); c.line_to(mx, my); c.line_to(tx, ty); c.stroke()
    text(c, "THE MIRROR FOLLOWS THE SUN", VW / 2, y0 + h - 25, 32, OUT, font=FONT_T, bold=False, a=a)
def thermo_inset(c, lt, i, T, words):
    a = prog(lt, wat(words, "hotter") - 0.2, 0.4)
    if a <= 0: return
    x0, y0, w, h = 160, 930, VW - 320, 280
    panel(c, x0, y0, w, h, a)
    v = clamp((lt - wat(words, "hotter")) / 1.5)
    rrect(c, x0 + 70, y0 + 30, 56, h - 60, 28, fill=WHITE, lw=5, a=a)
    rrect(c, x0 + 80, y0 + 30 + (h - 60) * (1 - v * 0.9 - 0.08), 36, (h - 60) * (v * 0.9 + 0.08) - 10, 18, fill=lc(GOLD, RED, v), line=None, a=a)
    text(c, f"{int(20 + 545 * v)} °C", x0 + 400, y0 + 140, 110, lc(OUT, RED, v), font=FONT_T, bold=False, a=a, stroke=OUT if v > 0.5 else None, sw=5)
def magnify_inset(c, lt, i, T):
    a = prog(lt, 0.1, 0.4)
    if a <= 0: return
    cx, cy = VW / 2, 1060
    panel(c, 170, 870, VW - 340, 380, a)
    ell(c, cx - 230, cy - 90, 40, fill=GOLD, lw=4, a=a)
    for q in range(5):
        c.set_source_rgba(*GOLD, 0.6 * a); c.set_line_width(5); c.move_to(cx - 230, cy - 90); c.line_to(cx - 60, cy - 120 + q * 30); c.line_to(cx + 120, cy + 70); c.stroke()
    ell(c, cx - 60, cy - 60, 30, 100, fill=hx("#bde0fe"), lw=6, a=a)
    rrect(c, cx - 70, cy + 40, 20, 110, 8, fill=hx("#6d4c41"), lw=4, a=a)
    glow(c, cx + 120, cy + 70, 70, HOT, 0.8 * a); ell(c, cx + 120, cy + 70, 14, fill=WHITE, line=None, a=a)
def tanks_inset(c, lt, i, T, words):
    a = prog(lt, wat(words, "salt") - 0.2, 0.4)
    if a <= 0: return
    x0, y0, w, h = 140, 900, VW - 280, 330
    panel(c, x0, y0, w, h, a)
    for k, (col, lab, tmp) in enumerate(((TANK_H, "HOT SALT", "565 °C"), (TANK_C, "COOLER SALT", "290 °C"))):
        cx = x0 + w * (0.28 + 0.44 * k)
        rrect(c, cx - 120, y0 + 60, 240, 190, 30, fill=lc(col, (1, 1, 1), 0.2), lw=5, a=a)
        rrect(c, cx - 106, y0 + 110 - 8 * math.sin(T * 2 + k), 212, 126 + 8 * math.sin(T * 2 + k), 22, fill=lc(col, (0.3, 0.1, 0.0), 0.15) if k == 0 else col, line=None, a=a)
        text(c, lab, cx, y0 + 40, 32, OUT, font=FONT_T, bold=False, a=a); text(c, tmp, cx, y0 + 170, 48, WHITE, font=FONT_T, bold=False, a=a, stroke=OUT, sw=5)
    text(c, "MELTED SALT", VW / 2, y0 + h - 30, 34, OUT, font=FONT_T, bold=False, a=a)
def turbine_inset(c, lt, i, T, words):
    a = prog(lt, wat(words, "turbine") - 0.2, 0.4)
    if a <= 0: return
    cx, cy = VW / 2, 1080
    panel(c, 240, 900, VW - 480, 330, a)
    ang = T * 8
    for q in range(12):
        t_ = ang + TAU * q / 12
        poly(c, [(cx + 20 * math.cos(t_), cy + 20 * math.sin(t_)), (cx + 130 * math.cos(t_ + 0.15), cy + 130 * math.sin(t_ + 0.15)), (cx + 130 * math.cos(t_ + 0.4), cy + 130 * math.sin(t_ + 0.4))], fill=hx("#adb5bd"), lw=3, a=a)
    ell(c, cx, cy, 26, fill=hx("#495057"), lw=4, a=a)
    bolt(c, cx + 220, cy - 30, 60, a=a * (0.6 + 0.4 * math.sin(T * 10)))
    for q in range(5):
        u = (T * 0.8 + q / 5) % 1; ell(c, cx - 220 + 40 * u, cy + 60 - 120 * u, 20 + 30 * u, fill=WHITE, line=None, a=0.7 * (1 - u) * a)
def homes_counter(c, lt, i, words):
    p = prog(lt, wat(words, "tens") - 0.2, 0.4)
    if p <= 0: return
    v = clamp((lt - wat(words, "tens")) / 1.8)
    label(c, f"{int(v * 60000):,} HOMES", VW / 2, 1160, 70, col=OUT, bg=GOLD, pop=p)

def overlays(c, T, i, lt, nm, s):
    words = META[i]["words"]
    def at(k): return words[min(k, len(words) - 1)][1]
    STEPS = {"desert": (1, "A SUNNY DESERT"), "tower": (2, "A TALL TOWER"), "receiver": (3, "THE RECEIVER"), "mirrors": (4, "THOUSANDS OF MIRRORS"),
             "track": (5, "FOLLOW THE SUN"), "hot": (6, "HOTTER THAN LAVA"), "salt": (7, "MELTED SALT"), "steam": (8, "STEAM + TURBINE"),
             "loop": (9, "AROUND AND AROUND"), "night": (10, "POWER AT NIGHT"), "robots": (11, "KEEP THEM CLEAN")}
    if nm in STEPS: stepper(c, STEPS[nm][0], STEPS[nm][1], lt)
    if nm == "hook":
        title(c, "HOW TO BUILD A", VW / 2, 230, 74, WHITE, pop=prog(lt, 0.0, 0.4))
        title(c, "SOLAR POWER", VW / 2, 345, 110, GOLD, pop=prog(lt, 0.15, 0.4)); title(c, "TOWER", VW / 2, 465, 130, GOLD, pop=prog(lt, 0.25, 0.4))
        p = prog(lt, wat(words, "lava"), 0.35)
        if p > 0: label(c, "HOTTER THAN LAVA!", VW / 2, 1180, 56, col=WHITE, bg=RED, pop=p)
    elif nm == "desert":
        p = prog(lt, wat(words, "flat"), 0.35)
        if p > 0: label(c, "FLAT + SUNNY", VW / 2, 1120, 56, col=OUT, bg=GOLD, pop=p)
        p = prog(lt, wat(words, "clear"), 0.35)
        if p > 0: label(c, "CLEAR SKIES ALL YEAR", VW / 2, 1220, 48, col=WHITE, bg=BLUE, pop=p)
    elif nm == "tower": compare_inset(c, lt, i, words)
    elif nm == "receiver":
        p = prog(lt, wat(words, "black"), 0.35)
        if p > 0: label(c, "BLACK = SOAKS UP HEAT", VW / 2, 1200, 50, col=WHITE, bg=OUT, pop=p)
    elif nm == "mirrors":
        p = prog(lt, wat(words, "heliostats"), 0.35)
        if p > 0: label(c, "HELIOSTATS", VW / 2, 1120, 60, col=OUT, bg=GOLD, pop=p)
        p = prog(lt, wat(words, "thousands"), 0.35)
        if p > 0: label(c, f"{int(len(FIELD) * s['mirrors'] * 4):,} MIRRORS", VW / 2, 1220, 52, col=WHITE, bg=BLUE, pop=p)
    elif nm == "track": track_inset(c, lt, i, T)
    elif nm == "hot": thermo_inset(c, lt, i, T, words)
    elif nm == "glass":
        magnify_inset(c, lt, i, T)
        p = prog(lt, 0.2, 0.3)
        if p > 0: title(c, "GIANT MAGNIFIER!", VW / 2, 800, 90, GOLD, pop=p)
    elif nm == "salt": tanks_inset(c, lt, i, T, words)
    elif nm == "steam": turbine_inset(c, lt, i, T, words)
    elif nm == "loop":
        p = prog(lt, wat(words, "cooler"), 0.35)
        if p > 0: label(c, "COOLER SALT -> BACK UP", VW / 2, 1120, 50, col=WHITE, bg=BLUE, pop=p)
        p = prog(lt, wat(words, "again"), 0.35)
        if p > 0: label(c, "HEAT IT AGAIN!", VW / 2, 1220, 52, col=WHITE, bg=RED, pop=p)
    elif nm == "night":
        p = prog(lt, wat(words, "hours"), 0.35)
        if p > 0: label(c, "STAYS HOT FOR HOURS", VW / 2, 1120, 52, col=OUT, bg=GOLD, pop=p)
        p = prog(lt, wat(words, "night"), 0.35)
        if p > 0: label(c, "POWER AT NIGHT!", VW / 2, 1220, 56, col=WHITE, bg=BLUE, pop=p)
    elif nm == "shift":
        p = prog(lt, 0.15, 0.3)
        if p > 0: title(c, "NIGHT SHIFT!", VW / 2, 1150, 110, GOLD, pop=p)
    elif nm == "robots":
        p = prog(lt, wat(words, "robots"), 0.35)
        if p > 0: label(c, "CLEANING ROBOTS", VW / 2, 1120, 56, col=OUT, bg=GOLD, pop=p)
        p = prog(lt, wat(words, "dust"), 0.35)
        if p > 0: label(c, "NO MORE DUST", VW / 2, 1220, 52, col=WHITE, bg=BLUE, pop=p)
    elif nm == "homes": homes_counter(c, lt, i, words)
    elif nm == "outro":
        title(c, "SOLAR TOWER", VW / 2, 250, 104, GOLD, pop=prog(lt, 0.0, 0.4))
        items = [("A SUNNY DESERT", "sunny"), ("THOUSANDS OF MIRRORS", "thousands"), ("HOT SALT TANKS", "tank")]
        for k, (t_, key) in enumerate(items):
            p = prog(lt, wat(words, key), 0.3)
            if p <= 0: continue
            y = 430 + k * 110; check(c, 130, y, 36 * pop_k(p), True); text(c, t_, 185, y, 54, WHITE, font=FONT_T, anchor="l", bold=False, stroke=OUT, sw=9, a=p)
    elif nm == "cta":
        cta_vertical(c, T, lt, words, "QUAKE TOWER", "RUNWAY", "survives earthquakes", "an airport runway",
                     widx(words, "tower") - 2, widx(words, "airport") - 2, widx(words, "or"), widx(words, "tell"))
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
    gold, night = s["gold"], s["night"]
    sun = s["sun"]
    top = lc((0.16, 0.42, 0.85), (0.25, 0.25, 0.5), gold); mid = lc((0.48, 0.7, 0.95), (0.95, 0.55, 0.4), gold); hor = lc((0.95, 0.88, 0.76), (1.0, 0.72, 0.48), gold)
    sky(c, cam, top, mid, hor, sun_dir=sun if night < 0.9 else None, sun_col=lc((1, 0.95, 0.8), (1, 0.62, 0.32), gold))
    mountains(c, cam, hor, night=night)
    night_sky(c, T, night)
    amb = lerp(0.52, 0.32, night)
    sc = Scene(cam, light=sun if night < 0.5 else (-0.3, 0.8, 0.4), amb=amb, fog=lc(hor, (0.08, 0.09, 0.18), night), fog_d=0.00022,
               sun=lc(lc((1.0, 0.97, 0.9), (1.0, 0.75, 0.55), gold), (0.35, 0.4, 0.6), night), shadow_a=0.22 * (1 - night))
    S = ground_static(); sc.ground(S["G"]); sc.ground(S["road"])
    tower(sc, s, T); heliostats(sc, s, T); tanks(sc, s, T); town(sc, s, T); robots(sc, s, T)
    sc.render(c)
    if gold: sun_rays(c, cam, sun, 0.6, T)
    if night > 0: shade(c, (0.02, 0.03, 0.1), 0.25 * night)
    vignette(c, 0.3)
    overlays(c, T, i, lt, nm, s)

if __name__ == "__main__":
    main(frame)
