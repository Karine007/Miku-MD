"""Covers: ENGINE_SIZE=1920x1080 -> thumbnail 1280x720 ; ENGINE_SIZE=1080x1920 -> vertical cover.   python3 thumb.py <outdir>"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
out = sys.argv[1]; sys.argv = ["x"]
import canal as D
from canal import *
from PIL import Image
wide = VW > VH
surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, VW, VH); c = cairo.Context(surf)
D.cam.__init__(VW, VH, fov=40 if wide else 58)
s = dict(dig=1, walls=1, gates=1, culv=0, w=[LV[0] + 4.5, LV[2], LV[3]], g=[0, 1, 0, 0], ship=(-120, LV[0] + 4.5), mules=1, basins=0, gold=0, foam=0.8, cut=0,
         excav=0, cranes=0, flow=0, meter=None, wet=1)
if wide: D.cam.orbit(V(-40, 4, 0), -2.05, 0.36, 260)
else: D.cam.orbit(V(-20, -10, 0), -1.75, 0.42, 300)
top, mid, hor = (0.2, 0.45, 0.85), (0.5, 0.72, 0.95), (0.86, 0.92, 0.97); sun = (-0.45, 0.62, 0.6)
sky(c, D.cam, top, mid, hor, sun_dir=sun); mountains(c, D.cam, hor); clouds(c, D.cam, 3.0)
sc = Scene(D.cam, light=sun, amb=0.52, fog=hor, fog_d=0.00045, shadow_a=0.22)
landscape(sc, 3.0, s); chambers(sc, s, 3.0); water(sc, s, 3.0)
for j in range(4): gate_pair(sc, s, j, 3.0)
ship(sc, s, 3.0)
sc.render(c); vignette(c, 0.3)
q = D.cam.proj(V(-120, LV[0] + 30, 0))
if wide:
    title(c, "HOW TO BUILD A", 560, 110, 84, WHITE); title(c, "CANAL LOCK", 560, 235, 150, GOLD)
    if q: arrow2d(c, q[0] + 260, q[1] - 40, 150, GREEN, -math.pi / 2)
    label(c, "SHIPS CLIMB A MOUNTAIN!", 1420, 960, 66, col=WHITE, bg=RED)
    fn = "thumbnail-how-to-build-a-canal-lock-1280x720.jpg"
else:
    title(c, "HOW TO BUILD A", VW / 2, 250, 86, WHITE); title(c, "CANAL LOCK", VW / 2, 390, 140, GOLD)
    if q: arrow2d(c, min(VW - 120, q[0] + 300), q[1] - 30, 130, GREEN, -math.pi / 2)
    label(c, "SHIPS CLIMB A MOUNTAIN!", VW / 2, 1560, 58, col=WHITE, bg=RED)
    label(c, "USING ONLY WATER", VW / 2, 1690, 54, col=OUT, bg=GOLD)
    fn = "cover-how-to-build-a-canal-lock-1080x1920.jpg"
surf.write_to_png(os.path.join(out, "_cov.png")); im = Image.open(os.path.join(out, "_cov.png")).convert("RGB")
if wide: im = im.resize((1280, 720), Image.LANCZOS)
im.save(os.path.join(out, fn), quality=92); os.remove(os.path.join(out, "_cov.png")); print(fn)
