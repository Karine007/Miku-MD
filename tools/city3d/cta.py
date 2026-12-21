"""End-of-episode vote card ("WHAT'S NEXT? A or B") + share / like-subscribe / comments widgets + icons."""
from engine import *

def forge_icon(c, x, y, s, T):
    c.save(); c.translate(x, y); c.scale(s, s)
    ell(c, 0, 150, 220, 22, fill=hx("#7bbf6a"), line=None)
    rrect(c, 40, -60, 150, 200, 10, fill=hx("#8d6e63"), lw=4)
    rrect(c, 95, -150, 50, 100, 6, fill=hx("#6d4c41"), lw=4)
    rrect(c, 70, 40, 90, 70, 30, fill=hx("#2b1a12"), lw=4)
    glow(c, 115, 80, 70, (1.0, 0.55, 0.15), 0.8)
    for j in range(3): ell(c, 95 + j * 20, 85 - 8 * math.sin(T * 8 + j), 12, 18, fill=(hx("#ffb703"), hx("#fb8500"), hx("#ffd166"))[j], line=None)
    poly(c, [(-190, 40), (-30, 40), (-50, 70), (-90, 75), (-90, 120), (-60, 140), (-170, 140), (-140, 120), (-140, 75), (-170, 70)], fill=hx("#495057"), lw=4)
    poly(c, [(-190, 40), (-215, 52), (-190, 64)], fill=hx("#495057"), lw=3)
    c.save(); c.translate(-70, 20); c.rotate(-0.6 + 0.25 * math.sin(T * 6))
    rrect(c, -8, -110, 16, 110, 6, fill=hx("#a1887f"), lw=3); rrect(c, -40, -135, 80, 36, 6, fill=hx("#343a40"), lw=3)
    c.restore()
    for j in range(4): ell(c, -110 + j * 22, 30 - (T * 60 + j * 17) % 40, 4, fill=hx("#ffd166"), line=None)
    c.restore()

def well_icon(c, x, y, s, T):
    c.save(); c.translate(x, y); c.scale(s, s)
    ell(c, 0, 150, 220, 22, fill=hx("#7bbf6a"), line=None)
    rrect(c, -130, 40, 260, 110, 14, fill=hx("#adb5bd"), lw=4)
    for j in range(3):
        for i in range(5): rrect(c, -125 + i * 52 + (26 if j % 2 else 0) - 4, 46 + j * 34, 48, 30, 5, fill=hx("#ced4da") if (i + j) % 2 else hx("#b8bec4"), lw=2)
    ell(c, 0, 40, 130, 26, fill=hx("#495057"), lw=4); ell(c, 0, 42, 108, 18, fill=hx("#4cc9f0"), line=None)
    for xx in (-115, 115): rrect(c, xx - 10, -150, 20, 195, 6, fill=hx("#8d5524"), lw=3)
    poly(c, [(-160, -140), (0, -230), (160, -140)], fill=hx("#c0392b"), lw=4)
    rrect(c, -115, -105, 230, 14, 6, fill=hx("#6d4c41"), lw=3)
    yb = -60 + 40 * math.sin(T * 1.6)
    c.set_source_rgb(*OUT); c.set_line_width(3); c.move_to(0, -98); c.line_to(0, yb); c.stroke()
    rrect(c, -26, yb, 52, 44, 8, fill=hx("#8d6e63"), lw=3); ell(c, 0, yb + 4, 20, 6, fill=hx("#4cc9f0"), line=None)
    for j in range(3):
        u = (T * 1.5 + j / 3) % 1; ell(c, -10 + j * 10, yb + 44 + u * 40, 5, 8, fill=hx("#4cc9f0"), line=None, a=1 - u)
    c.restore()

def school_icon(c, x, y, s, T):
    c.save(); c.translate(x, y); c.scale(s, s)
    ell(c, 0, 150, 230, 24, fill=hx("#7bbf6a"), line=None)
    rrect(c, -170, -20, 340, 170, 8, fill=hx("#c96f4a"), lw=4)
    poly(c, [(-195, -10), (0, -120), (195, -10)], fill=hx("#a83a2a"), lw=4)
    rrect(c, -40, -200, 80, 100, 6, fill=hx("#e9d8b4"), lw=4)
    poly(c, [(-55, -195), (0, -250), (55, -195)], fill=hx("#a83a2a"), lw=4)
    c.save(); c.translate(0, -160); c.rotate(0.35 * math.sin(T * 5))
    poly(c, [(-18, -10), (18, -10), (24, 22), (-24, 22)], fill=GOLD, lw=3); ell(c, 0, 26, 6, fill=hx("#6d4c41"), line=None)
    c.restore()
    rrect(c, -35, 60, 70, 90, 6, fill=hx("#6d4c41"), lw=4)
    for xx in (-140, -90, 50, 100): rrect(c, xx, 20, 40, 60, 4, fill=hx("#8ecae6"), lw=3)
    c.restore()


def mars_icon(c, x, y, s, T):
    c.save(); c.translate(x, y); c.scale(s, s)
    ell(c, 0, 0, 230, fill=hx("#1b1f3b"), line=None)
    for k in range(14):
        r = random.Random(k); ell(c, r.uniform(-200, 200), r.uniform(-200, 40), r.uniform(2, 5), fill=WHITE, line=None, a=0.5 + 0.5 * math.sin(T * 3 + k))
    ell(c, 140, -130, 40, fill=hx("#f4a261"), lw=3)
    poly(c, [(-230, 90), (-120, 40), (-20, 70), (100, 20), (230, 80), (230, 200), (-230, 200)], fill=hx("#c1440e"), lw=4)
    for dx, r_ in ((-90, 70), (40, 52)):
        c.new_path(); c.arc(dx, 110, r_, math.pi, 0); c.close_path(); c.set_source_rgba(*hx("#bde0fe"), 0.9); c.fill_preserve(); c.set_source_rgb(*OUT); c.set_line_width(4); c.stroke()
        ell(c, dx, 110 - r_ * 0.55, r_ * 0.25, r_ * 0.12, fill=WHITE, line=None, a=0.7)
    yb = 30 - 25 * ((T * 0.6) % 1.4)
    poly(c, [(160, yb - 120), (185, yb - 70), (185, yb + 10), (135, yb + 10), (135, yb - 70)], fill=WHITE, lw=4)
    poly(c, [(135, yb - 10), (115, yb + 20), (135, yb + 10)], fill=hx("#e63946"), lw=3); poly(c, [(185, yb - 10), (205, yb + 20), (185, yb + 10)], fill=hx("#e63946"), lw=3)
    ell(c, 160, yb + 30, 14, 26, fill=hx("#ffb703"), line=None)
    c.restore()

def dam_icon(c, x, y, s, T):
    c.save(); c.translate(x, y); c.scale(s, s)
    poly(c, [(-230, -150), (-120, -60), (-120, 200), (-230, 200)], fill=hx("#8d6e63"), lw=4)
    poly(c, [(230, -150), (120, -60), (120, 200), (230, 200)], fill=hx("#8d6e63"), lw=4)
    rrect(c, -230, -100, 140, 300, 0, fill=hx("#4cc9f0"), line=None, a=0.85)
    poly(c, [(-130, -110), (130, -110), (150, 200), (-150, 200)], fill=hx("#ced4da"), lw=5)
    for k in range(3):
        xx = -60 + k * 60; rrect(c, xx - 16, 60, 32, 26, 6, fill=hx("#495057"), lw=3)
        for j in range(4):
            u = (T * 1.8 + j / 4 + k * 0.2) % 1
            ell(c, xx + 6 * math.sin(j), 90 + u * 110, 12, 18, fill=hx("#90e0ef"), line=None, a=1 - u * 0.7)
    rrect(c, -135, -128, 270, 22, 6, fill=hx("#adb5bd"), lw=4)
    ell(c, 0, 210, 200, 18, fill=hx("#4cc9f0"), line=None)
    c.restore()

ICONS = {"BLACKSMITH": forge_icon, "WELL": well_icon, "SCHOOL": school_icon, "MARS BASE": mars_icon, "GIANT DAM": dam_icon}

def cta_overlay(c, T, lt, words, A, B, wA, wB, wOr, wTell, subA="", subB=""):
    def at(k): return words[min(k, len(words) - 1)][1]
    shade(c, (0.03, 0.04, 0.08), 0.45 * prog(lt, 0.0, 0.5))
    title(c, "WHAT'S NEXT?", VW / 2, 150, 110, GOLD, pop=prog(lt, 0.1, 0.45))
    for k, (nm, sub, w, x) in enumerate(((A, subA, wA, VW / 2 - 400), (B, subB, wB, VW / 2 + 400))):
        p = prog(lt, at(w) - 0.25, 0.4)
        if p <= 0: continue
        kk = pop_k(p); c.save(); c.translate(x, 560); c.scale(kk, kk); c.rotate(0.03 * math.sin(T * 2 + k))
        rrect(c, -270 + 8, -300 + 12, 540, 620, 40, fill=(0, 0, 0), line=None, a=0.3)
        rrect(c, -270, -300, 540, 620, 40, fill=CREAM, lw=8)
        ICONS[nm](c, 0, -20, 0.95, T)
        label(c, "AB"[k], -200, -235, 70, col=WHITE, bg=RED if k == 0 else BLUE)
        text(c, nm, 0, 215, 64, OUT, font=FONT_T, bold=False)
        if sub: text(c, sub, 0, 272, 34, (0.35, 0.35, 0.42), font=FONT_S)
        c.restore()
    p = prog(lt, at(wOr), 0.3)
    if p > 0: title(c, "OR", VW / 2, 560, 100, WHITE, pop=p)
    p = prog(lt, at(wTell), 0.35)
    if p > 0: label(c, "TELL ME IN THE COMMENTS!", VW / 2, 960, 56, col=WHITE, bg=RED, pop=p)

def share_btn(c, x, y, p, T):
    if p <= 0: return
    k = pop_k(p) * (1 + 0.04 * math.sin(T * 6)); c.save(); c.translate(x, y); c.scale(k, k)
    rrect(c, -190, -60, 380, 120, 60, fill=GREEN, lw=6)
    c.save(); c.translate(-105, 0); poly(c, [(-28, 18), (-28, -2), (8, -22), (8, -40), (40, -10), (8, 20), (8, 4), (-10, 6)], fill=WHITE, lw=3); c.restore()
    text(c, "SHARE", 45, 2, 62, WHITE, font=FONT_T, stroke=OUT, sw=6, bold=False); c.restore()

def like_sub(c, x, y, p1, p2, T):
    if p1 > 0:
        k = pop_k(p1); c.save(); c.translate(x, y); c.scale(k, k)
        rrect(c, -170, -55, 340, 110, 55, fill=BLUE, lw=6)
        poly(c, [(-120, 25), (-120, -15), (-95, -15), (-75, -45), (-60, -40), (-68, -15), (-40, -15), (-45, 25)], fill=WHITE, lw=3)
        text(c, "LIKE", 40, 2, 58, WHITE, font=FONT_T, stroke=OUT, sw=6, bold=False); c.restore()
    if p2 > 0:
        k = pop_k(p2); c.save(); c.translate(x, y + 140); c.scale(k, k)
        rrect(c, -210, -55, 420, 110, 55, fill=RED, lw=6)
        poly(c, [(-160, -25), (-160, 25), (-120, 0)], fill=WHITE, lw=3)
        text(c, "SUBSCRIBE", 30, 2, 54, WHITE, font=FONT_T, stroke=OUT, sw=6, bold=False)
        if p2 >= 1:
            u = (T * 1.2) % 1.6
            if u < 1: c.save(); c.translate(160, 40 - 20 * u); ell(c, 0, 0, 22, fill=WHITE, lw=3, a=1 - u * 0.5); c.restore()
        c.restore()

def comments_panel(c, lt, t0, T, demo, prompt, x0=1180, y0=230, w=660, h=600):
    """demo = [(initial, 'Your name', 'text', col), ...]  - placeholders labelled 'examples' (never real names)"""
    a = prog(lt, t0, 0.4)
    if a <= 0: return
    c.save(); c.translate(0, (1 - a) * 60)
    rrect(c, x0, y0, w, h, 34, fill=hx("#0f1422"), lw=5, a=0.92 * a)
    text(c, "COMMENTS", x0 + 40, y0 + 52, 40, WHITE, font=FONT_T, anchor="l", a=a, bold=False)
    text(c, "examples", x0 + w - 40, y0 + 52, 26, (0.6, 0.65, 0.75), anchor="r", a=a)
    for k, (ini, nm_, bn, col) in enumerate(demo):
        b = prog(lt, t0 + 0.4 + k * 0.4, 0.25)
        if b <= 0: continue
        yy = y0 + 125 + k * 88
        ell(c, x0 + 70, yy, 28, fill=col, lw=3, a=b); text(c, ini, x0 + 70, yy + 2, 32, WHITE, font=FONT_T, a=b, bold=False)
        text(c, nm_, x0 + 115, yy - 14, 30, GOLD, anchor="l", a=b); text(c, bn, x0 + 115, yy + 20, 28, (0.85, 0.88, 0.95), anchor="l", a=b)
    b = prog(lt, t0 + 2.4, 0.3)
    if b > 0:
        yy = y0 + h - 70
        rrect(c, x0 + 30, yy - 38, w - 60, 76, 30, fill=hx("#1f2740"), line=GOLD, lw=4, a=b)
        n = int(clamp((lt - t0 - 2.7) / 1.6) * len(prompt)); txt = prompt[:n] + ("|" if int(T * 3) % 2 else "")
        text(c, txt, x0 + 55, yy + 3, 32, WHITE, font=FONT_T, anchor="l", a=b, bold=False)
    c.restore()

def congrats(c, lt, what):
    a = prog(lt, 0.0, 0.4)
    title(c, "CONGRATULATIONS!", VW / 2, 150, 100, GOLD, pop=a)
    label(c, "YOU'VE BUILT " + what, VW / 2, 260, 48, col=WHITE, bg=RED, pop=prog(lt, 0.5, 0.4))
    r = random.Random(3)
    for k in range(70):                       # confetti
        x = r.uniform(0, VW); sp = r.uniform(250, 500); y = -40 + (lt * sp + r.uniform(0, 300)) % (VH + 80)
        c.save(); c.translate(x + 30 * math.sin(lt * 3 + k), y); c.rotate(lt * 4 + k)
        rrect(c, -8, -4, 16, 8, 2, fill=[GOLD, RED, BLUE, GREEN, WHITE][k % 5], line=None, a=a); c.restore()

def island_icon(c, x, y, s, T):
    c.save(); c.translate(x, y); c.scale(s, s)
    ell(c, 0, 0, 230, fill=hx("#4cc9f0"), line=None)
    for k in range(5):
        u = (T * 0.4 + k / 5) % 1; ell(c, 0, 40, 120 + u * 110, 50 + u * 50, fill=None, line=WHITE, lw=4, a=0.6 * (1 - u))
    ell(c, 0, 40, 130, 60, fill=hx("#f4d58d"), lw=5)
    ell(c, 0, 30, 95, 38, fill=hx("#7cc46a"), line=None)
    for dx in (-40, 10, 50): rrect(c, dx - 14, -40, 28, 70, 4, fill=hx("#e9ecef"), lw=3)
    poly(c, [(150, -60), (190, -20), (110, -20)], fill=hx("#e63946"), lw=3); rrect(c, 120, -20, 70, 30, 8, fill=hx("#495057"), lw=3)
    yb = -130 + 8 * math.sin(T * 2); poly(c, [(-150, yb), (-60, yb - 10), (-80, yb + 8)], fill=WHITE, lw=3)
    c.restore()

def lock_icon(c, x, y, s, T):
    c.save(); c.translate(x, y); c.scale(s, s)
    rrect(c, -230, -170, 460, 340, 20, fill=hx("#adb5bd"), lw=4)
    lv = 60 * math.sin(T * 0.9)
    rrect(c, -220, -60, 200, 220, 6, fill=hx("#4cc9f0"), line=None, a=0.9)
    rrect(c, 20, -60 + lv, 200, 220 - lv, 6, fill=hx("#4cc9f0"), line=None, a=0.9)
    rrect(c, -20, -170, 40, 330, 4, fill=hx("#6d4c41"), lw=4)
    rrect(c, 40, -110 + lv, 160, 46, 12, fill=hx("#e63946"), lw=4); rrect(c, 90, -140 + lv, 50, 34, 6, fill=WHITE, lw=3)
    for k in range(3):
        u = (T * 1.2 + k / 3) % 1; arrow2d(c, 120, 120 - u * 60 + lv * 0.3, 40, WHITE, -math.pi / 2, a=1 - u)
    c.restore()

ICONS["ISLAND"] = island_icon; ICONS["CANAL LOCK"] = lock_icon

def floatcity_icon(c, x, y, s, T):
    c.save(); c.translate(x, y); c.scale(s, s)
    ell(c, 0, 0, 230, fill=hx("#4cc9f0"), line=None)
    bob = 6 * math.sin(T * 1.5)
    for k, (dx, dy) in enumerate(((-90, 40), (90, 40), (0, -40))):
        yy = dy + bob * (1 if k % 2 else -1)
        poly(c, [(dx + 80 * math.cos(a), yy + 34 * math.sin(a)) for a in [TAU * q / 6 for q in range(6)]], fill=hx("#e9ecef"), lw=4)
        for j, h in enumerate((60, 90, 50)): rrect(c, dx - 45 + j * 32, yy - h, 24, h, 3, fill=[hx("#90e0ef"), hx("#caf0f8"), hx("#ade8f4")][j], lw=3)
        ell(c, dx + 50, yy - 10, 14, fill=hx("#52b788"), lw=2)
    for k in range(3):
        u = (T * 0.4 + k / 3) % 1; ell(c, 0, 150, 60 + 150 * u, 20 + 30 * u, fill=None, line=WHITE, lw=4, a=0.6 * (1 - u))
    c.restore()

def quake_icon(c, x, y, s, T):
    c.save(); c.translate(x, y); c.scale(s, s)
    sh = 14 * math.sin(T * 9)
    rrect(c, -220, 150, 440, 50, 10, fill=hx("#8d6e63"), lw=4)
    for k in range(4): c.set_source_rgba(*OUT, 1); c.set_line_width(5); c.move_to(-180 + k * 110 + sh, 150); c.line_to(-160 + k * 110 - sh, 200); c.stroke()
    poly(c, [(-70 + sh, 150), (70 + sh, 150), (35, -200), (-35, -200)], fill=hx("#90e0ef"), lw=5)
    for k in range(8): c.set_source_rgba(*OUT, 0.6); c.set_line_width(3); y_ = 120 - k * 40; c.move_to(-62 + k * 3.5 + sh * (1 - k / 8), y_); c.line_to(62 - k * 3.5 + sh * (1 - k / 8), y_); c.stroke()
    ell(c, 0, -60, 30, fill=GOLD, lw=4); c.set_source_rgba(*OUT, 1); c.set_line_width(5); c.move_to(0, -200); c.line_to(0, -90); c.stroke()
    for sg in (-1, 1): arrow2d(c, sg * 160, 60, 50, RED, 0 if sg > 0 else math.pi)
    c.restore()

def solar_icon(c, x, y, s, T):
    c.save(); c.translate(x, y); c.scale(s, s)
    ell(c, 150, -150, 50, fill=GOLD, lw=4)
    for k in range(9):
        a = TAU * k / 9 + T * 0.3
        c.set_source_rgba(*GOLD, 1); c.set_line_width(6); c.move_to(150 + 62 * math.cos(a), -150 + 62 * math.sin(a)); c.line_to(150 + 85 * math.cos(a), -150 + 85 * math.sin(a)); c.stroke()
    rrect(c, -20, -170, 40, 330, 6, fill=hx("#adb5bd"), lw=4)
    rrect(c, -35, -200, 70, 50, 10, fill=hx("#ff7b00"), lw=4); glow(c, 0, -175, 80, hx("#ffb703"), 0.5)
    for k in range(7):
        a = math.pi * (0.1 + 0.8 * k / 6); px, py = -10 + 200 * math.cos(a) * 1.05, 190 - 60 * math.sin(a)
        poly(c, [(px - 28, py - 12), (px + 28, py - 12), (px + 22, py + 12), (px - 22, py + 12)], fill=hx("#4361ee"), lw=3)
        c.set_source_rgba(*GOLD, 0.6); c.set_line_width(2); c.move_to(px, py - 12); c.line_to(0, -170); c.stroke()
    c.restore()

def cruise_icon(c, x, y, s, T):
    c.save(); c.translate(x, y); c.scale(s, s); b = 6 * math.sin(T * 1.6)
    rrect(c, -240, 110, 480, 90, 10, fill=hx("#4cc9f0"), line=None)
    poly(c, [(-230, 30 + b), (230, 30 + b), (190, 130 + b), (-200, 130 + b)], fill=hx("#1d3557"), lw=5)
    for k, w in enumerate((380, 330, 280, 200)):
        rrect(c, -w / 2 - 10, -15 - k * 45 + b, w, 45, 6, fill=WHITE, lw=4)
        for q in range(int(w / 30)): rrect(c, -w / 2 + q * 30, -2 - k * 45 + b, 16, 14, 3, fill=hx("#90e0ef"), line=None)
    rrect(c, 60, -230 + b, 50, 60, 8, fill=RED, lw=4)
    for k in range(3): u = (T * 0.5 + k / 3) % 1; ell(c, 85 + 30 * u, -250 + b - 60 * u, 18 + 20 * u, fill=(0.85, 0.85, 0.88), line=None, a=0.7 * (1 - u))
    c.restore()

def sewer_icon(c, x, y, s, T):
    c.save(); c.translate(x, y); c.scale(s, s)
    ell(c, 0, 0, 230, fill=hx("#6c757d"), lw=5); ell(c, 0, 0, 190, fill=hx("#adb5bd"), lw=4)
    ell(c, 0, 0, 150, fill=hx("#343a40"), lw=4)
    for k in range(6): ell(c, 0, 0, 150 - k * 22, fill=None, line=hx("#495057"), lw=3, a=0.8)
    rrect(c, -150, 60, 300, 90, 10, fill=hx("#52796f"), line=None, a=0.95)
    for k in range(4): u = (T * 0.8 + k / 4) % 1; arrow2d(c, -120 + 240 * u, 100, 30, WHITE, 0, a=0.8 * (1 - abs(u - 0.5) * 2))
    for a in range(12): ang = TAU * a / 12; ell(c, 210 * math.cos(ang), 210 * math.sin(ang), 8, fill=hx("#495057"), line=None)
    c.restore()

def icehotel_icon(c, x, y, s, T):
    c.save(); c.translate(x, y); c.scale(s, s)
    rrect(c, -240, 140, 480, 60, 10, fill=WHITE, lw=4)
    c.new_path(); c.move_to(-200, 150); c.curve_to(-200, -230, 200, -230, 200, 150); c.close_path()
    c.set_source_rgba(*hx("#caf0f8"), 1); c.fill_preserve(); c.set_source_rgba(*OUT, 1); c.set_line_width(5); c.stroke()
    for r in (60, 120): c.set_source_rgba(*hx("#90e0ef"), 1); c.set_line_width(3); c.arc(0, 150, 200 - r * 0.0, math.pi, 0) if False else None
    for k in range(4): c.set_source_rgba(*hx("#90e0ef"), 1); c.set_line_width(3); c.move_to(-190 + k * 4, 80 - k * 70); c.line_to(190 - k * 4, 80 - k * 70); c.stroke()
    c.new_path(); c.move_to(-50, 150); c.curve_to(-50, 30, 50, 30, 50, 150); c.close_path(); c.set_source_rgba(*hx("#ffb703"), 1); c.fill(); glow(c, 0, 110, 70, hx("#ffd166"), 0.5)
    for k in range(6): u = (T * 0.25 + k / 6) % 1; ell(c, -200 + 400 * ((k * 0.37) % 1), -200 + 360 * u, 6, fill=WHITE, line=None, a=0.9)
    c.restore()

def atom_icon(c, x, y, s, T):
    c.save(); c.translate(x, y); c.scale(s, s)
    ell(c, 0, 0, 220, fill=None, line=hx("#6c757d"), lw=40); ell(c, 0, 0, 220, fill=None, line=hx("#adb5bd"), lw=26)
    for k, sg in enumerate((1, -1)):
        a = T * 2.4 * sg + k * math.pi; px, py = 220 * math.cos(a), 220 * math.sin(a)
        glow(c, px, py, 50, hx("#4cc9f0") if k else hx("#f72585"), 0.8); ell(c, px, py, 16, fill=WHITE, lw=3)
    ell(c, 0, 0, 70, fill=hx("#ffd166"), lw=5)
    for k in range(10):
        a = TAU * k / 10 + T; c.set_source_rgba(*hx("#ff7b00"), 1); c.set_line_width(6); c.move_to(80 * math.cos(a), 80 * math.sin(a)); c.line_to(130 * math.cos(a), 130 * math.sin(a)); c.stroke()
    c.restore()

ICONS.update({"FLOATING CITY": floatcity_icon, "QUAKE TOWER": quake_icon, "SOLAR TOWER": solar_icon, "CRUISE SHIP": cruise_icon,
              "SEWER TUNNELS": sewer_icon, "ICE HOTEL": icehotel_icon, "ATOM SMASHER": atom_icon})

def granary_icon(c, x, y, s, T):
    c.save(); c.translate(x, y); c.scale(s, s)
    ell(c, 0, 150, 220, 22, fill=hx("#7bbf6a"), line=None)
    for xx in (-110, -40, 40, 110): rrect(c, xx - 16, 90, 32, 60, 6, fill=hx("#868e96"), lw=3)        # stone legs keep rats out
    rrect(c, -150, 70, 300, 26, 8, fill=hx("#adb5bd"), lw=4)
    rrect(c, -130, -70, 260, 145, 10, fill=hx("#e9c46a"), lw=4)
    for j in range(4):
        for i in range(5): rrect(c, -124 + i * 50 + (25 if j % 2 else 0) - 2, -64 + j * 34, 46, 30, 4, fill=hx("#f1d58a") if (i + j) % 2 else hx("#e0bb5c"), lw=2)
    poly(c, [(-170, -60), (0, -190), (170, -60)], fill=hx("#c0392b"), lw=4)
    rrect(c, -34, -20, 68, 95, 8, fill=hx("#6d4c41"), lw=4)
    for xx in (-200, 200):                                                                          # grain sacks
        ell(c, xx, 118, 30, 34, fill=hx("#d4a373"), lw=3); rrect(c, xx - 10, 78, 20, 12, 4, fill=hx("#b08350"), lw=2)
    c.restore()
ICONS["GRANARY"] = granary_icon

def runway_icon(c, x, y, s, T):
    c.save(); c.translate(x, y); c.scale(s, s)
    poly(c, [(-90, 200), (90, 200), (40, -170), (-40, -170)], fill=hx("#495057"), lw=5)
    for k in range(6):
        y0 = 170 - k * 60; w = 6 - k * 0.6; c.set_source_rgba(1, 1, 1, 1); c.set_line_width(w)
        c.move_to(0, y0); c.line_to(0, y0 - 30); c.stroke()
    for sg in (-1, 1):
        for k in range(7): ell(c, sg * (85 - k * 7), 190 - k * 58, 7, fill=GOLD, line=None)
    text(c, "27", 0, 120, 60, WHITE, font=FONT_T, bold=False)
    u = (T * 0.35) % 1; px, py = -160 + 330 * u, -40 - 140 * u
    c.save(); c.translate(px, py); c.rotate(-0.4)
    rrect(c, -70, -12, 140, 24, 12, fill=WHITE, lw=4); poly(c, [(-10, 0), (30, 0), (-10, -70), (-30, -70)], fill=hx("#a8dadc"), lw=3)
    poly(c, [(-10, 0), (30, 0), (-10, 70), (-30, 70)], fill=hx("#a8dadc"), lw=3); poly(c, [(-70, 0), (-50, 0), (-62, -36), (-74, -36)], fill=RED, lw=3)
    c.restore(); c.restore()

def launchpad_icon(c, x, y, s, T):
    c.save(); c.translate(x, y); c.scale(s, s)
    rrect(c, -230, 150, 460, 50, 8, fill=hx("#adb5bd"), lw=4)
    rrect(c, 90, -200, 36, 350, 4, fill=hx("#e63946"), lw=4)
    for k in range(7): c.set_source_rgba(*OUT, 0.7); c.set_line_width(3); c.move_to(90, -180 + k * 48); c.line_to(126, -156 + k * 48); c.stroke()
    rrect(c, 20, -150, 70, 14, 4, fill=hx("#e63946"), lw=3)
    rrect(c, -30, -190, 60, 300, 26, fill=WHITE, lw=5); poly(c, [(-30, -160), (0, -240), (30, -160)], fill=hx("#1d3557"), lw=4)
    for sg in (-1, 1): poly(c, [(sg * 30, 40), (sg * 70, 110), (sg * 30, 100)], fill=hx("#1d3557"), lw=4)
    for k in range(10):
        u = (T * 0.9 + k / 10) % 1; sg = -1 if k % 2 else 1
        ell(c, sg * (40 + 180 * u), 150 - 30 * u, 30 + 50 * u, 24 + 30 * u, fill=(0.95, 0.95, 0.97), line=None, a=0.85 * (1 - u))
    c.restore()
ICONS["RUNWAY"] = runway_icon; ICONS["LAUNCH PAD"] = launchpad_icon

def healer_icon(c, x, y, s, T):
    c.save(); c.translate(x, y); c.scale(s, s)
    ell(c, 0, 150, 220, 22, fill=hx("#7bbf6a"), line=None)
    rrect(c, -140, -40, 280, 190, 10, fill=hx("#f4e1c1"), lw=4)                          # cottage
    poly(c, [(-170, -30), (0, -170), (170, -30)], fill=hx("#8d6e63"), lw=4)              # thatch roof
    for q in range(5): c.set_source_rgb(*hx("#6d4c41")); c.set_line_width(3); c.move_to(-150 + q * 75, -30); c.line_to(-40 + q * 20, -150); c.stroke()
    rrect(c, -30, 40, 60, 110, 8, fill=hx("#6d4c41"), lw=4)                              # door
    rrect(c, -115, 10, 60, 50, 6, fill=hx("#a8dadc"), lw=4)                              # window
    for q in range(3):                                                                   # herbs drying under the eave
        xx = 55 + q * 30; c.set_source_rgb(*OUT); c.set_line_width(3); c.move_to(xx, -30); c.line_to(xx, 0); c.stroke()
        for j in range(4): ell(c, xx + (j % 2) * 10 - 5, 5 + j * 10, 9, 6, fill=hx("#52b788") if q % 2 else hx("#2d6a4f"), lw=2)
    poly(c, [(150, 150), (160, 95), (250, 95), (260, 150)], fill=hx("#adb5bd"), lw=4)    # mortar + pestle
    rrect(c, 215, 30 + 4 * math.sin(T * 3), 18, 80, 8, fill=hx("#ced4da"), lw=3, a=1.0)
    for j in range(3): ell(c, 180 + j * 22, 92, 10, 6, fill=hx("#52b788"), lw=2)
    c.restore()
ICONS["HEALER"] = healer_icon
def mammoth_icon(c, x, y, s, T):
    c.save(); c.translate(x, y); c.scale(s, s)
    ell(c, 0, 150, 230, 22, fill=hx("#dfe7ef"), line=None)                                # snowy ground
    for lx in (-90, -40, 40, 90): rrect(c, lx - 24, 40, 48, 110, 14, fill=hx("#7a4e2d"), lw=4)   # legs
    ell(c, 0, 0, 150, 95, fill=hx("#8b5a33"), lw=4)                                       # shaggy body
    ell(c, -20, -70, 70, 50, fill=hx("#8b5a33"), line=None)                               # shoulder hump
    ell(c, -140, -30, 70, 70, fill=hx("#8b5a33"), lw=4)                                   # head
    c.set_source_rgb(*hx("#7a4e2d")); c.set_line_width(34); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(-180, 0); c.curve_to(-200, 60, -210, 110, -185, 140 + 6 * math.sin(T * 2)); c.stroke()   # trunk
    c.set_source_rgb(*hx("#fff3d6")); c.set_line_width(16)
    c.move_to(-160, 20); c.curve_to(-230, 70, -260, 20, -235, -30); c.stroke()            # tusk
    ell(c, -150, -50, 9, fill=OUT, line=None)
    for q in range(9): c.set_source_rgb(*hx("#5e3b22")); c.set_line_width(3); c.move_to(-90 + q * 22, 60); c.line_to(-96 + q * 22, 95); c.stroke()
    c.restore()
def dinotanks_icon(c, x, y, s, T):
    c.save(); c.translate(x, y); c.scale(s, s)
    ell(c, 0, 150, 230, 22, fill=hx("#9bc06b"), line=None)
    for lx in (-100, -40, 30, 90): rrect(c, lx - 20, 50, 40, 100, 12, fill=hx("#5f8f4e"), lw=4)
    ell(c, 0, 20, 150, 75, fill=hx("#6aa35a"), lw=4)                                      # body
    poly(c, [(-130, -20), (-230, -110), (-240, 20)], fill=hx("#e9c46a"), lw=4)           # frill
    ell(c, -200, 30, 60, 42, fill=hx("#6aa35a"), lw=4)                                    # head
    for hx_, hy_, l in ((-210, -10, 70), (-180, -15, 70)): poly(c, [(hx_ - 8, hy_), (hx_ - 40, hy_ - l), (hx_ + 8, hy_)], fill=hx("#fff3d6"), lw=3)
    poly(c, [(-262, 25), (-290, 10), (-262, 45)], fill=hx("#fff3d6"), lw=3)              # nose horn
    ell(c, -205, 18, 7, fill=OUT, line=None)
    for q in range(6): poly(c, [(-100 + q * 40, -45), (-80 + q * 40, -80), (-60 + q * 40, -45)], fill=hx("#8d6e63"), lw=3)   # plates hint
    c.set_source_rgb(*hx("#5f8f4e")); c.set_line_width(26); c.move_to(140, 20); c.line_to(220, 0); c.stroke()
    ell(c, 230, 0, 30, 24, fill=hx("#8d6e63"), lw=4)                                      # tail club
    c.restore()
ICONS["MAMMOTH"] = mammoth_icon; ICONS["DINO TANKS"] = dinotanks_icon
