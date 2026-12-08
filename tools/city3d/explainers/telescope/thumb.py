"""Covers: ENGINE_SIZE=1920x1080 -> thumbnail 1280x720 ; ENGINE_SIZE=1080x1920 -> vertical cover.   python3 thumb.py <outdir>"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
out = sys.argv[1]; sys.argv = ["x"]
import telescope as D
from telescope import *
from PIL import Image
wide = VW > VH
surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, VW, VH); c = cairo.Context(surf)
D.cam.__init__(VW, VH, fov=44 if wide else 60)
s = dict(site=1, tel=1, segs=1, coated=1, truss=1, alt=0.35, az=1.6, oil=0, dome=1, dome_rot=math.pi / 2 - 1.6, slit=1, laser=1, chill=0, night=1,
         clouds=1, trucks=0, city=0, crane=0, gold=0)
if wide: D.cam.orbit(V(0, SUMMIT + 40, 0), 1.75, -0.08, 150)
else: D.cam.orbit(V(0, SUMMIT + 55, 0), 1.75, -0.2, 150)
night_sky(c, 2.0)
for (x, y, sz, col) in (((0.72, 0.3, 110, (0.85, 0.8, 1.0)), (0.86, 0.55, 70, (1, 0.85, 0.7))) if wide else ((0.25, 0.36, 120, (0.85, 0.8, 1.0)), (0.78, 0.5, 80, (1, 0.85, 0.7)))):
    galaxy(c, VW * x, VH * y, sz, 0.6, col)
sc = Scene(D.cam, light=(-0.4, 0.7, 0.5), amb=0.55, fog=(0.08, 0.09, 0.2), fog_d=0.0004, sun=(0.45, 0.5, 0.75), shadow_a=0.0)
mountain(sc, 2.0, s); summit_buildings(sc, s, 2.0); telescope(sc, s, 2.0); dome(sc, s, 2.0)
sc.render(c)
p = D.cam.proj(V(0, SUMMIT + 30, 0))
if p: glow(c, p[0], p[1], 160, (1.0, 0.75, 0.35), 0.22)
vignette(c, 0.3)
if wide:
    title(c, "HOW TO BUILD A", 470, 110, 80, WHITE); title(c, "GIANT", 470, 230, 150, GOLD); title(c, "TELESCOPE", 470, 360, 130, GOLD)
    label(c, "MIRROR > A HOUSE!", 1500, 980, 68, col=OUT, bg=GOLD)
    fn = "thumbnail-how-to-build-a-giant-telescope-1280x720.jpg"
else:
    title(c, "HOW TO BUILD A", VW / 2, 250, 86, WHITE); title(c, "GIANT", VW / 2, 385, 150, GOLD); title(c, "TELESCOPE", VW / 2, 520, 130, GOLD)
    label(c, "MIRROR > A HOUSE!", VW / 2, 1560, 62, col=OUT, bg=GOLD)
    label(c, "SEES BILLIONS OF LIGHT YEARS", VW / 2, 1690, 48, col=WHITE, bg=BLUE)
    fn = "cover-how-to-build-a-giant-telescope-1080x1920.jpg"
surf.write_to_png(os.path.join(out, "_cov.png")); im = Image.open(os.path.join(out, "_cov.png")).convert("RGB")
if wide: im = im.resize((1280, 720), Image.LANCZOS)
im.save(os.path.join(out, fn), quality=92); os.remove(os.path.join(out, "_cov.png")); print(fn)
