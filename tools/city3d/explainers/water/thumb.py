"""Covers: ENGINE_SIZE=1920x1080 -> thumbnail 1280x720 ; ENGINE_SIZE=1080x1920 -> vertical cover.   python3 thumb.py <outdir>"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
out = sys.argv[1]; sys.argv = ["x"]
import water as D
from water import *
from PIL import Image
wide = VW > VH
surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, VW, VH); c = cairo.Context(surf)
D.cam.__init__(VW, VH, fov=40 if wide else 58)
s = {k: 1.0 for k in STAGES}; s.update(gold=0, clear=0, roof=0, flow=1, fish=0, cut=None, glow=None)
if wide: D.cam.orbit(V(230, -10, 0), -1.95, 0.4, 400)
else: D.cam.orbit(V(240, -40, 0), -1.9, 0.42, 440)
top, mid, hor = (0.2, 0.45, 0.85), (0.5, 0.72, 0.95), (0.86, 0.92, 0.97); sun = (-0.45, 0.62, 0.6)
sky(c, D.cam, top, mid, hor, sun_dir=sun); mountains(c, D.cam, hor); clouds(c, D.cam, 3.0)
sc = Scene(D.cam, light=sun, amb=0.52, fog=hor, fog_d=0.00045, shadow_a=0.22)
scenery(sc, 3.0, s); intake(sc, s, 3.0); screens(sc, s, 3.0); filters(sc, s, 3.0); pumps(sc, s, 3.0); ro_hall(sc, s, 3.0); brine(sc, s, 3.0)
minerals(sc, s, 3.0); lab(sc, s, 3.0); city_pipe(sc, s, 3.0); process_pipes(sc, s, 3.0)
sc.render(c); vignette(c, 0.3)
def glass(x, y, k):
    c.save(); c.translate(x, y); c.scale(k, k)
    poly(c, [(-80, -130), (80, -130), (62, 130), (-62, 130)], fill=hx("#caf0f8"), lw=7)
    poly(c, [(-72, -60), (72, -60), (62, 125), (-62, 125)], fill=hx("#4cc9f0"), line=None)
    ell(c, -30, -10, 10, fill=WHITE, line=None, a=0.8); ell(c, 20, 40, 7, fill=WHITE, line=None, a=0.8); c.restore()
if wide:
    title(c, "SEAWATER", 520, 120, 150, hx("#4cc9f0")); title(c, "TO DRINKING WATER", 520, 245, 76, GOLD)
    glass(1700, 640, 1.3); arrow2d(c, 1480, 640, 120, GREEN, 0)
    label(c, "HOW IT'S MADE", 1500, 975, 66, col=WHITE, bg=RED)
    fn = "thumbnail-seawater-into-drinking-water-1280x720.jpg"
else:
    title(c, "HOW TO TURN", VW / 2, 240, 84, WHITE); title(c, "SEAWATER", VW / 2, 370, 150, hx("#4cc9f0")); title(c, "INTO DRINKING WATER", VW / 2, 490, 66, GOLD)
    glass(VW - 190, 1290, 1.0)
    label(c, "DRINK THE OCEAN?!", VW / 2, 1560, 62, col=WHITE, bg=RED)
    label(c, "HERE'S HOW", VW / 2, 1690, 54, col=OUT, bg=GOLD)
    fn = "cover-seawater-into-drinking-water-1080x1920.jpg"
surf.write_to_png(os.path.join(out, "_cov.png")); im = Image.open(os.path.join(out, "_cov.png")).convert("RGB")
if wide: im = im.resize((1280, 720), Image.LANCZOS)
im.save(os.path.join(out, fn), quality=92); os.remove(os.path.join(out, "_cov.png")); print(fn)
