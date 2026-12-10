"""Covers: ENGINE_SIZE=1920x1080 -> thumbnail 1280x720 ; ENGINE_SIZE=1080x1920 -> vertical cover.   python3 thumb.py <outdir>"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
out = sys.argv[1]; sys.argv = ["x"]
import floatcity as D
from floatcity import *
from PIL import Image
wide = VW > VH
surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, VW, VH); c = cairo.Context(surf)
D.cam.__init__(VW, VH, fov=44 if wide else 60)
i = D.IDX["hook"]; s = D.state("hook", i, 3.0); D.CUR[0] = "hook"
if wide: D.cam.orbit(D.CITY + V(40, 0, 0), 0.75, 0.32, 300)
else: D.cam.orbit(D.CITY + V(0, 0, 40), 0.7, 0.42, 340)
sky(c, D.cam, (0.2, 0.45, 0.85), (0.5, 0.72, 0.95), (0.85, 0.92, 0.97), sun_dir=(-0.5, 0.6, 0.62)); mountains(c, D.cam, (0.85, 0.92, 0.97)); clouds(c, D.cam, 2.0, a=0.85)
sc = Scene(D.cam, light=(-0.5, 0.6, 0.62), amb=0.5, fog=(0.85, 0.92, 0.97), fog_d=0.00035, shadow_a=0.2)
D.bay(sc, s, 2.0); D.city(sc, s, 2.0)
sc.render(c); vignette(c, 0.3)
if wide:
    title(c, "HOW TO BUILD A", 470, 110, 80, WHITE); title(c, "FLOATING", 470, 235, 150, GOLD); title(c, "CITY", 470, 380, 160, GOLD)
    label(c, "NO GROUND UNDER IT!", 1480, 980, 68, col=WHITE, bg=BLUE)
    fn = "thumbnail-how-to-build-a-floating-city-1280x720.jpg"
else:
    title(c, "HOW TO BUILD A", VW / 2, 250, 86, WHITE); title(c, "FLOATING", VW / 2, 385, 150, GOLD); title(c, "CITY", VW / 2, 530, 160, GOLD)
    label(c, "NO GROUND UNDER IT!", VW / 2, 1560, 62, col=WHITE, bg=BLUE)
    label(c, "IT CAN NEVER FLOOD", VW / 2, 1690, 50, col=OUT, bg=GOLD)
    fn = "cover-how-to-build-a-floating-city-1080x1920.jpg"
surf.write_to_png(os.path.join(out, "_cov.png")); im = Image.open(os.path.join(out, "_cov.png")).convert("RGB")
if wide: im = im.resize((1280, 720), Image.LANCZOS)
im.save(os.path.join(out, fn), quality=92); os.remove(os.path.join(out, "_cov.png")); print(fn)
