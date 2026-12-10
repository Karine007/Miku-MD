"""Covers: ENGINE_SIZE=1920x1080 -> thumbnail 1280x720 ; ENGINE_SIZE=1080x1920 -> vertical cover.   python3 thumb.py <outdir>"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
out = sys.argv[1]; sys.argv = ["x"]
import solar as D
from solar import *
from PIL import Image
wide = VW > VH
surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, VW, VH); c = cairo.Context(surf)
D.cam.__init__(VW, VH, fov=44 if wide else 60)
s = D.state("outro", D.IDX["outro"], 1.0); s.update(gold=0.55, sun=D.SUN_TRACK(1.3))
if wide: D.cam.orbit(V(0, 110, 0), 0.9, 0.16, 620)
else: D.cam.orbit(V(0, 140, 0), 0.9, 0.24, 700)
sun = s["sun"]
sky(c, D.cam, lc((0.16, 0.42, 0.85), (0.25, 0.25, 0.5), 0.55), lc((0.48, 0.7, 0.95), (0.95, 0.55, 0.4), 0.55), lc((0.95, 0.88, 0.76), (1.0, 0.72, 0.48), 0.55), sun_dir=sun)
mountains(c, D.cam, (0.98, 0.8, 0.6))
sc = Scene(D.cam, light=sun, amb=0.52, fog=(0.98, 0.8, 0.6), fog_d=0.00022, sun=(1.0, 0.86, 0.72), shadow_a=0.2)
S = D.ground_static(); sc.ground(S["G"]); sc.ground(S["road"])
D.tower(sc, s, 2.0); D.heliostats(sc, s, 2.0); D.tanks(sc, s, 2.0)
sc.render(c); vignette(c, 0.3)
if wide:
    title(c, "HOW TO BUILD A", 470, 110, 80, WHITE); title(c, "SOLAR POWER", 470, 235, 130, GOLD); title(c, "TOWER", 470, 375, 150, GOLD)
    label(c, "HOTTER THAN LAVA!", 1480, 980, 68, col=WHITE, bg=RED)
    fn = "thumbnail-how-to-build-a-solar-power-tower-1280x720.jpg"
else:
    title(c, "HOW TO BUILD A", VW / 2, 250, 86, WHITE); title(c, "SOLAR POWER", VW / 2, 385, 130, GOLD); title(c, "TOWER", VW / 2, 525, 160, GOLD)
    label(c, "HOTTER THAN LAVA!", VW / 2, 1560, 62, col=WHITE, bg=RED)
    label(c, "POWER EVEN AT NIGHT", VW / 2, 1690, 50, col=OUT, bg=GOLD)
    fn = "cover-how-to-build-a-solar-power-tower-1080x1920.jpg"
surf.write_to_png(os.path.join(out, "_cov.png")); im = Image.open(os.path.join(out, "_cov.png")).convert("RGB")
if wide: im = im.resize((1280, 720), Image.LANCZOS)
im.save(os.path.join(out, fn), quality=92); os.remove(os.path.join(out, "_cov.png")); print(fn)
