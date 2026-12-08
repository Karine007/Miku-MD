"""Shared 2D overlays for the vertical 'How to Build' explainers (1080x1920)."""
from engine import *
from cta import ICONS

def stepper(c, n, txt, lt):
    p = prog(lt, 0.05, 0.35)
    if p <= 0: return
    label(c, f"STEP {n}", VW / 2, 215, 44, col=WHITE, bg=RED, pop=p)
    title(c, txt, VW / 2, 330, 84 if len(txt) < 14 else 70, WHITE, pop=prog(lt, 0.2, 0.35))
def check(c, x, y, s, good, a=1.0):
    if s <= 0: return
    ell(c, x, y, s, fill=GREEN if good else RED, lw=max(3, s * 0.09), a=a)
    c.set_source_rgba(*WHITE, a); c.set_line_width(s * 0.22); c.set_line_cap(cairo.LINE_CAP_ROUND)
    if good: c.move_to(x - s * 0.45, y); c.line_to(x - s * 0.1, y + s * 0.38); c.line_to(x + s * 0.5, y - s * 0.38)
    else: c.move_to(x - s * 0.4, y - s * 0.4); c.line_to(x + s * 0.4, y + s * 0.4); c.move_to(x + s * 0.4, y - s * 0.4); c.line_to(x - s * 0.4, y + s * 0.4)
    c.stroke()
def bolt(c, x, y, s, a=1.0):
    poly(c, [(x + s * 0.15, y - s), (x - s * 0.45, y + s * 0.1), (x - s * 0.02, y + s * 0.1), (x - s * 0.2, y + s), (x + s * 0.45, y - s * 0.15), (x + s * 0.02, y - s * 0.15)], fill=GOLD, lw=max(3, s * 0.08), a=a)
def panel(c, x, y, w, h, a=1.0):
    rrect(c, x + 8, y + 12, w, h, 44, fill=(0, 0, 0), line=None, a=0.3 * a)
    rrect(c, x, y, w, h, 44, fill=CREAM, lw=8, a=a)
def cta_vertical(c, T, lt, words, A, B, subA, subB, wA, wB, wOr, wTell):
    def at(k): return words[min(k, len(words) - 1)][1]
    shade(c, (0.03, 0.04, 0.08), 0.5 * prog(lt, 0.0, 0.5))
    title(c, "WHAT'S NEXT?", VW / 2, 230, 110, GOLD, pop=prog(lt, 0.1, 0.45))
    for k, (nm, sub, w, y) in enumerate(((A, subA, wA, 690), (B, subB, wB, 1290))):
        p = prog(lt, at(w) - 0.25, 0.4)
        if p <= 0: continue
        kk = pop_k(p); c.save(); c.translate(VW / 2, y); c.scale(kk, kk); c.rotate(0.02 * math.sin(T * 2 + k))
        rrect(c, -420 + 8, -250 + 12, 840, 500, 40, fill=(0, 0, 0), line=None, a=0.3)
        rrect(c, -420, -250, 840, 500, 40, fill=CREAM, lw=8)
        ICONS[nm](c, -150, -10, 0.78, T)
        label(c, "AB"[k], -340, -175, 70, col=WHITE, bg=RED if k == 0 else BLUE)
        ws = nm.split();
        for j, wd in enumerate(ws): text(c, wd, 230, -40 + (j - (len(ws) - 2) / 2) * 85 - (42 if len(ws) == 1 else 0), 72, OUT, font=FONT_T, bold=False)
        text(c, sub, 230, 125, 30, (0.35, 0.35, 0.42), font=FONT_S)
        c.restore()
    p = prog(lt, at(wOr), 0.3)
    if p > 0: title(c, "OR", VW / 2, 990, 100, WHITE, pop=p)
    p = prog(lt, at(wTell), 0.35)
    if p > 0: label(c, "TELL ME IN THE COMMENTS!", VW / 2, 1640, 50, col=WHITE, bg=RED, pop=p)
def widx(words, key, nth=0):
    """index of the nth word starting with `key` (case-insensitive, punctuation ignored)"""
    key = key.lower(); n = 0
    for k, w in enumerate(words):
        if w[0].lower().strip(".,!?'\"").startswith(key):
            if n == nth: return k
            n += 1
    return 0
def wat(words, key, nth=0): return words[widx(words, key, nth)][1]
def sea_chart(c, x0, y0, w, h, lt, i, pts, a, ylab="", col=None):
    """small line chart in a panel; pts are (u, v) in 0..1 revealed over the line"""
    panel(c, x0, y0, w, h, a)
    c.set_source_rgba(0.2, 0.2, 0.28, a); c.set_line_width(4); c.move_to(x0 + 60, y0 + 40); c.line_to(x0 + 60, y0 + h - 50); c.line_to(x0 + w - 40, y0 + h - 50); c.stroke()
    rev = clamp((lt - F_(i, 0.15)) / F_(i, 0.6)); n = max(2, int(len(pts) * rev))
    c.set_source_rgba(*(col or RED), a); c.set_line_width(8); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for k, (u, v) in enumerate(pts[:n]):
        X = x0 + 60 + u * (w - 110); Y = y0 + 40 + v * (h - 100)
        c.move_to(X, Y) if k == 0 else c.line_to(X, Y)
    c.stroke()
    if ylab: text(c, ylab, x0 + 80, y0 + 30, 30, OUT, font=FONT_T, anchor="l", bold=False, a=a)
