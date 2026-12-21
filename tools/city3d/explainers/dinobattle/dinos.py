"""Low-poly articulated dinosaurs (T. rex and Spinosaurus) for the beast-battle shorts.  1 unit = 1 m.
Model space: +x = forward (head), +y = up, +z = left side.  dino(sc, kind, P, yaw, T, **pose)"""
from engine import *

TREX = dict(body=hx("#6b7f3a"), belly=hx("#c9b77c"), dark=hx("#3f4a22"), stripe=hx("#4d5c28"), eye=hx("#f4a300"))
SPINO = dict(body=hx("#4f7a86"), belly=hx("#c8c2a0"), dark=hx("#2f4a52"), stripe=hx("#3a5d68"), eye=hx("#ffd166"), sail=hx("#d9583b"), sail2=hx("#f4a259"))
TOOTH = (0.97, 0.95, 0.88); MOUTH = hx("#7a2e2e")

def _sec(c, w, h):
    """vertical cross-section (in the y-z plane) centred on c: 4 pts ccw seen from +x"""
    x, y, z = c
    return [V(x, y - h / 2, z - w / 2), V(x, y - h / 2, z + w / 2), V(x, y + h / 2, z + w / 2), V(x, y + h / 2, z - w / 2)]
def _join(sa, sb, col, **kw):
    """faces of a frustum between two cross-sections (sa behind sb)"""
    F = []
    for i in range(4):
        j = (i + 1) % 4; F.append(Face([sa[i], sb[i], sb[j], sa[j]], col, **kw))
    return F
def chain(spine, cols, cap_a=True, cap_b=True, **kw):
    """spine = [(centre, w, h)], tail -> head; cols = colour per segment (or one colour)"""
    F = []; S = [_sec(c, w, h) for c, w, h in spine]
    for k in range(len(S) - 1):
        col = cols[k] if isinstance(cols, list) else cols
        F += _join(S[k], S[k + 1], col, **kw)
    if cap_a: F.append(Face(S[0][::-1], cols[0] if isinstance(cols, list) else cols, **kw))
    if cap_b: F.append(Face(S[-1], cols[-1] if isinstance(cols, list) else cols, **kw))
    return F
def limb(a, b, r0, r1, col, **kw):
    """square tube from a to b (limbs lie roughly in the x-y plane)"""
    d = norm(b - a); n1 = V(0, 0, 1); n2 = norm(cross(d, n1))
    def sq(p, r): return [p + (n1 * -r) + (n2 * -r), p + (n1 * r) + (n2 * -r), p + (n1 * r) + (n2 * r), p + (n1 * -r) + (n2 * r)]
    A, B = sq(a, r0), sq(b, r1); F = []
    for i in range(4):
        j = (i + 1) % 4; F.append(Face([A[i], A[j], B[j], B[i]], col, **kw))
    F.append(Face(A[::-1], col, **kw)); F.append(Face(B, col, **kw))
    return F
def _rot2(p, c, a):
    """rotate p around c in the x-y plane (pitch)"""
    dx, dy = p[0] - c[0], p[1] - c[1]; ca, sa = math.cos(a), math.sin(a)
    return V(c[0] + dx * ca - dy * sa, c[1] + dx * sa + dy * ca, p[2])
def _teeth(F, x0, x1, y, z, n, size, down=True):
    for k in range(n):
        x = lerp(x0, x1, (k + 0.5) / n); s = size * (0.75 + 0.25 * math.sin(k * 2.1))
        tip = V(x, y - s if down else y + s, z)
        F.append(Face([V(x - s * 0.35, y, z), tip, V(x + s * 0.35, y, z)], TOOTH, double=True, outline=False))

def leg(F, hip, side, ph, col, dark, L=(1.6, 1.5, 0.8), r=(0.42, 0.26, 0.16), lift=0.5, tuck=0.0):
    """digitigrade leg: thigh, shin, foot; ph = walk phase (radians); tuck = 0..1 (folded for swimming)"""
    knee = _rot2(V(hip[0] + 0.45 * L[0], hip[1] - 0.9 * L[0], hip[2]), hip, 0.45 * math.sin(ph) + tuck * 1.3)
    up_ = max(0.0, math.cos(ph)) * lift * (1 - tuck)
    ankle = _rot2(V(knee[0] - 0.55 * L[1], knee[1] - 0.85 * L[1] + up_, knee[2]), knee, -0.3 * math.sin(ph) - tuck * 1.6)
    toe = ankle + V(L[2], -min(ankle[1] - 0.05, L[2] * 0.6) * (1 - tuck), 0)
    F += limb(hip, knee, r[0], r[1], col) + limb(knee, ankle, r[1], r[1] * 0.75, col) + limb(ankle, toe, r[2], r[2] * 0.6, dark)
    for dz in (-0.12, 0.0, 0.12):
        F += limb(toe, toe + V(0.25, -0.08, dz * 2), 0.05, 0.02, TOOTH)

def dino(sc, kind, P, yaw, T, walk=0.0, ph=None, jaw=0.0, head=0.0, roar=0.0, swim=0.0, sway=1.0, s=1.0, lean=0.0, fish=False, cast=True, sink=0.0, water=None, wcol=(0.2, 0.45, 0.55)):
    """walk = steps per second (0 = standing), jaw 0..1, head = head turn (rad), roar 0..1 (head up + jaw open),
    swim 0..1 (legs tucked, big tail strokes), lean = body pitch (rad), sink = how far the model is lowered (m)"""
    C = TREX if kind == "trex" else SPINO; F = []
    ph = (T * walk * math.pi) if ph is None else ph
    bob = 0.08 * abs(math.sin(ph)) * (1 if walk else 0)
    tw = (0.25 + 0.5 * swim) * sway * math.sin(T * (1.2 + 2.0 * swim))           # tail sway
    def tz(u): return tw * u * u                                               # sideways offset along the tail (u = 0 at hips, 1 at tip)
    jaw = max(jaw, roar * 0.9); hp = 0.35 * roar
    if kind == "trex":
        HY = 3.4 + bob
        spine = [(V(-7.2, HY - 0.9, tz(1.0)), 0.12, 0.16), (V(-5.6, HY - 0.6, tz(0.75)), 0.4, 0.5), (V(-3.8, HY - 0.25, tz(0.45)), 0.8, 0.95),
                 (V(-1.8, HY, tz(0.15)), 1.25, 1.5), (V(0.0, HY + 0.15, 0), 1.65, 2.1), (V(1.6, HY + 0.05, 0), 1.85, 2.5), (V(2.9, HY + 0.35, 0), 1.45, 2.0),
                 (V(3.7, HY + 0.95, 0), 1.05, 1.3)]
        cols = [C["body"], C["stripe"], C["body"], C["stripe"], C["body"], C["body"], C["body"]]
        F += chain(spine, cols)
        F.append(Face([V(-1.6, HY - 0.72, -0.6), V(-1.6, HY - 0.72, 0.6), V(2.8, HY - 0.6, 0.65), V(2.8, HY - 0.6, -0.65)][::-1], C["belly"], bias=0.05))
        # head: skull + snout, hinge at the back of the jaw
        Hc = V(3.9, HY + 1.3, 0); hinge = V(4.0, HY + 0.85, 0)
        skull = chain([(V(3.6, HY + 1.2, 0), 1.0, 1.25), (V(4.6, HY + 1.25, 0), 0.95, 1.05), (V(5.9, HY + 1.05, 0), 0.6, 0.62)], C["body"])
        lower = chain([(V(4.0, HY + 0.62, 0), 0.85, 0.4), (V(5.7, HY + 0.62, 0), 0.5, 0.3)], C["dark"])
        mouth = [Face([V(4.1, HY + 0.82, -0.36), V(4.1, HY + 0.82, 0.36), V(5.7, HY + 0.78, 0.24), V(5.7, HY + 0.78, -0.24)][::-1], MOUTH, double=True, outline=False)]
        tth = []; _teeth(tth, 4.3, 5.75, HY + 0.76, 0.3, 6, 0.2); _teeth(tth, 4.3, 5.75, HY + 0.76, -0.3, 6, 0.2)
        btm = []; _teeth(btm, 4.4, 5.6, HY + 0.78, 0.27, 5, 0.16, down=False); _teeth(btm, 4.4, 5.6, HY + 0.78, -0.27, 5, 0.16, down=False)
        eye = []
        for zz in (0.5, -0.5): eye += box(4.55, HY + 1.45, zz - 0.04, 4.8, HY + 1.6, zz + 0.04, C["eye"])
        brow = []
        for zz in (0.42, -0.42): brow += box(4.4, HY + 1.66, zz - 0.1, 4.95, HY + 1.78, zz + 0.1, C["dark"])
        ja = 0.55 * jaw
        lowerF = [Face([_rot2(p, hinge, -ja) for p in f.V], f.col, f.emis, f.double, f.tex, f.alpha, f.outline, f.bias) for f in lower + btm]
        headF = skull + tth + eye + brow + mouth + lowerF
        headF = [Face([_rot2(p, hinge, hp) for p in f.V], f.col, f.emis, f.double, f.tex, f.alpha, f.outline, f.bias) for f in headF]
        F += rot_faces(headF, V(3.6, 0, 0), head) if head else headF
        # tiny arms (two fingers)
        for sd in (1, -1):
            sh = V(2.7, HY - 0.1, sd * 0.75); el = sh + V(0.35, -0.35, sd * 0.05); wr = el + V(0.4, 0.05, 0)
            F += limb(sh, el, 0.13, 0.1, C["body"]) + limb(el, wr, 0.1, 0.07, C["body"])
            for dz in (-0.05, 0.05): F += limb(wr, wr + V(0.18, -0.08, dz), 0.03, 0.015, TOOTH)
        for sd in (1, -1):
            leg(F, V(0.2, HY - 0.2, sd * 0.85), sd, ph + (0 if sd > 0 else math.pi), C["body"], C["dark"], L=(1.65, 1.55, 0.85), r=(0.55, 0.3, 0.17), tuck=swim)
    else:
        HY = 2.75 + bob * 0.8
        spine = [(V(-8.4, HY - 0.6, tz(1.0)), 0.1, 0.5), (V(-6.6, HY - 0.4, tz(0.75)), 0.28, 1.1), (V(-4.6, HY - 0.15, tz(0.45)), 0.55, 1.35),
                 (V(-2.4, HY + 0.05, tz(0.15)), 0.95, 1.4), (V(-0.4, HY + 0.15, 0), 1.35, 1.75), (V(1.6, HY + 0.15, 0), 1.45, 1.9), (V(3.2, HY + 0.45, 0), 1.1, 1.4),
                 (V(4.2, HY + 1.2, 0), 0.75, 0.9), (V(4.8, HY + 1.75, 0), 0.65, 0.75)]
        cols = [C["stripe"], C["body"], C["stripe"], C["body"], C["body"], C["body"], C["body"], C["body"]]
        F += chain(spine, cols)
        F.append(Face([V(-1.8, HY - 0.68, -0.5), V(-1.8, HY - 0.68, 0.5), V(3.0, HY - 0.5, 0.5), V(3.0, HY - 0.5, -0.5)][::-1], C["belly"], bias=0.05))
        # paddle tail fin (tall, thin) along the back half of the tail
        for k in range(4):
            u0, u1 = 0.35 + k * 0.16, 0.35 + (k + 1) * 0.16
            x0, x1 = lerp(-2.4, -8.4, u0), lerp(-2.4, -8.4, u1)
            y0, y1 = lerp(HY + 0.05, HY - 0.6, u0), lerp(HY + 0.05, HY - 0.6, u1)
            hh0, hh1 = 0.55 * math.sin(u0 * math.pi * 0.95), 0.55 * math.sin(u1 * math.pi * 0.95)
            F.append(Face([V(x0, y0 + 0.4, tz(u0)), V(x1, y1 + 0.3, tz(u1)), V(x1, y1 + 0.3 + hh1, tz(u1)), V(x0, y0 + 0.4 + hh0, tz(u0))], C["dark"], double=True))
            F.append(Face([V(x0, y0 - 0.4, tz(u0)), V(x0, y0 - 0.4 - hh0 * 0.45, tz(u0)), V(x1, y1 - 0.3 - hh1 * 0.45, tz(u1)), V(x1, y1 - 0.3, tz(u1))], C["dark"], double=True))
        # the sail: spines rising from the back, skin between them
        xs = [-3.0 + k * 0.6 for k in range(12)]
        def sail_h(x): return 1.85 * math.sin(clamp((x + 3.0) / 6.6) * math.pi) ** 0.8
        def back_y(x): return HY + 0.6 + 0.25 * clamp((x + 3) / 6)
        for k in range(len(xs) - 1):
            xa, xb = xs[k], xs[k + 1]
            F.append(Face([V(xa, back_y(xa), 0), V(xb, back_y(xb), 0), V(xb, back_y(xb) + sail_h(xb), 0), V(xa, back_y(xa) + sail_h(xa), 0)],
                          C["sail"] if k % 2 == 0 else C["sail2"], double=True))
        # long crocodile-like snout, hinge at the back of the jaw
        hinge = V(5.0, HY + 1.55, 0)
        skull = chain([(V(4.7, HY + 1.95, 0), 0.7, 0.8), (V(5.6, HY + 1.95, 0), 0.55, 0.6), (V(7.4, HY + 1.75, 0), 0.32, 0.38), (V(7.9, HY + 1.75, 0), 0.4, 0.4)], C["body"])
        crest = box(4.9, HY + 2.15, -0.06, 5.8, HY + 2.33, 0.06, C["sail"])
        lower = chain([(V(5.0, HY + 1.45, 0), 0.55, 0.28), (V(7.8, HY + 1.5, 0), 0.32, 0.2)], C["dark"])
        mouth = [Face([V(5.1, HY + 1.6, -0.2), V(5.1, HY + 1.6, 0.2), V(7.8, HY + 1.6, 0.13), V(7.8, HY + 1.6, -0.13)][::-1], MOUTH, double=True, outline=False)]
        tth = []; _teeth(tth, 5.4, 7.9, HY + 1.58, 0.17, 9, 0.13); _teeth(tth, 5.4, 7.9, HY + 1.58, -0.17, 9, 0.13)
        btm = []; _teeth(btm, 5.5, 7.7, HY + 1.6, 0.15, 7, 0.1, down=False); _teeth(btm, 5.5, 7.7, HY + 1.6, -0.15, 7, 0.1, down=False)
        eye = []
        for zz in (0.3, -0.3): eye += box(5.25, HY + 2.1, zz - 0.04, 5.45, HY + 2.22, zz + 0.04, C["eye"])
        ja = 0.45 * jaw
        lowerF = [Face([_rot2(p, hinge, -ja) for p in f.V], f.col, f.emis, f.double, f.tex, f.alpha, f.outline, f.bias) for f in lower + btm]
        fishF = []
        if fish:
            fx = 7.3; fy = HY + 1.55
            fishF = limb(V(fx - 0.05, fy, -0.55), V(fx - 0.05, fy, 0.5), 0.13, 0.06, hx("#9fb8c6"))
            fishF.append(Face([V(fx - 0.05, fy, 0.48), V(fx - 0.05, fy + 0.22, 0.75), V(fx - 0.05, fy - 0.22, 0.75)], hx("#9fb8c6"), double=True))
        headF = skull + crest + tth + eye + mouth + lowerF + fishF
        headF = [Face([_rot2(p, hinge, hp) for p in f.V], f.col, f.emis, f.double, f.tex, f.alpha, f.outline, f.bias) for f in headF]
        F += rot_faces(headF, V(4.4, 0, 0), head) if head else headF
        # longer, stronger arms with a big hooked thumb claw
        for sd in (1, -1):
            sh = V(3.0, HY - 0.05, sd * 0.6); el = sh + V(0.35, -0.75, sd * 0.1); wr = el + V(0.55, -0.2, 0)
            F += limb(sh, el, 0.16, 0.13, C["body"]) + limb(el, wr, 0.13, 0.1, C["body"])
            for k in range(3):
                b = wr + V(0.22, -0.05, sd * (k - 1) * 0.07); F += limb(wr, b, 0.05, 0.04, C["body"])
            th = wr + V(0.05, -0.05, sd * 0.12)
            F += limb(th, th + V(0.25, -0.12, 0), 0.06, 0.04, TOOTH) + limb(th + V(0.25, -0.12, 0), th + V(0.32, -0.32, 0), 0.04, 0.01, TOOTH)
        for sd in (1, -1):
            leg(F, V(-0.3, HY - 0.25, sd * 0.7), sd, ph + (0 if sd > 0 else math.pi), C["body"], C["dark"], L=(1.15, 1.05, 0.6), r=(0.42, 0.24, 0.14), lift=0.3, tuck=swim)
    # pose: lean (pitch around the hips), scale, sink, yaw, position
    if lean: F = [Face([_rot2(p, V(0, 3.0, 0), lean) for p in f.V], f.col, f.emis, f.double, f.tex, f.alpha, f.outline, f.bias) for f in F]
    cy, sy_ = math.cos(yaw), math.sin(yaw)
    def X(p): x, y, z = p[0] * s, p[1] * s - sink, p[2] * s; return V(P[0] + x * cy + z * sy_, P[1] + y, P[2] - x * sy_ + z * cy)
    F = xform(F, X)
    if water is not None:                     # parts under the water surface take the water's colour
        for f in F:
            yc = sum(p[1] for p in f.V) / len(f.V)
            if yc < water: f.col = lc(f.col, wcol, clamp(0.55 + (water - yc) * 0.25, 0, 0.9))
    sc.faces(F)
    if cast: sc.cast(F[::3], P[1])
    return F
def head_pos(kind, P, yaw, s=1.0, sink=0.0):
    hx_, hy = (5.0, 4.6) if kind == "trex" else (6.4, 4.5)
    return V(P[0] + hx_ * s * math.cos(yaw), P[1] + hy * s - sink, P[2] - hx_ * s * math.sin(yaw))
