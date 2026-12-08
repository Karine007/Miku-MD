"""Covers: ENGINE_SIZE=1920x1080 -> thumbnail 1280x720 ; ENGINE_SIZE=1080x1920 -> vertical cover.   python3 thumb.py <outdir>"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
out = sys.argv[1]; sys.argv = ["x"]
import island as D
from island import *
from PIL import Image
wide = VW > VH
surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, VW, VH); c = cairo.Context(surf)
D.cam.__init__(VW, VH, fov=40 if wide else 58)
# half-built island: sand jets still landing on one side, the city rising on the other
s = dict(wall=1, sand=4.5, sandk=1.0, drains=0, vibro=0, press=0, armor=1, roads=1, pipes=1, bldg=1, runway=1, dredgers=1, rainbow=1,
         survey=0, gold=0, storm=0, plane=1, cpt=0, raise_=0, compact=1, soft=0, mainbridge=1, cranes=0)
tgt = V(-30, 0, -20) if wide else V(-20, -30, -10)
D.TGT = tgt; D.cam.orbit(tgt, 0.25 if wide else 1.25, 0.38 if wide else 0.5, 520 if wide else 640)
top, mid, hor = (0.2, 0.45, 0.85), (0.5, 0.72, 0.95), (0.85, 0.92, 0.97); sun = (-0.5, 0.6, 0.62)
sky(c, D.cam, top, mid, hor, sun_dir=sun); mountains(c, D.cam, hor); clouds(c, D.cam, 3.0)
sc = Scene(D.cam, light=sun, amb=0.5, fog=hor, fog_d=0.0005, shadow_a=0.22)
G = sea_static(); sc.ground(G["bed"]); sc.ground(G["coast"]); sc.ground(G["sea"])
sand(sc, s, 3.0); seawall(sc, s); armor(sc, s, 3.0); waves(sc, 3.0)
city(sc, s, 3.0); plane(sc, -120, 60, -55, 0.0, 1.4, pitch=0.05)
D.DREDGERS[:] = [(-150, -230, 0.35), (170, -240, 2.6)]
dredgers(sc, s, 3.3, "layers")
sc.render(c); vignette(c, 0.3)
if wide:
    title(c, "HOW TO BUILD AN", 560, 110, 84, WHITE); title(c, "ISLAND", 560, 240, 190, GOLD)
    label(c, "MADE OF SAND!", 1500, 960, 76, col=OUT, bg=GOLD)
    fn = "thumbnail-how-to-build-an-island-1280x720.jpg"
else:
    title(c, "HOW TO BUILD AN", VW / 2, 250, 86, WHITE); title(c, "ISLAND", VW / 2, 400, 180, GOLD); title(c, "IN THE SEA", VW / 2, 530, 80, WHITE)
    label(c, "MADE OF SAND!", VW / 2, 1560, 66, col=OUT, bg=GOLD)
    label(c, "BY ENGINEERS", VW / 2, 1690, 54, col=WHITE, bg=BLUE)
    fn = "cover-how-to-build-an-island-1080x1920.jpg"
surf.write_to_png(os.path.join(out, "_cov.png")); im = Image.open(os.path.join(out, "_cov.png")).convert("RGB")
if wide: im = im.resize((1280, 720), Image.LANCZOS)
im.save(os.path.join(out, fn), quality=92); os.remove(os.path.join(out, "_cov.png")); print(fn)
