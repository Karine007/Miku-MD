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
