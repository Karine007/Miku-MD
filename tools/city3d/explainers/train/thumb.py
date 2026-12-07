"""Covers: ENGINE_SIZE=1920x1080 -> thumbnail 1280x720 ; ENGINE_SIZE=1080x1920 -> vertical cover.   python3 thumb.py <outdir>"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
out = sys.argv[1]; sys.argv = ["x"]
import train as D
from train import *
from PIL import Image
wide = VW > VH
c_surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, VW, VH); c = cairo.Context(c_surf)
D.cam.__init__(VW, VH, fov=40 if wide else 58)
xf = 40.0
D.cam.orbit(V(xf - (14 if wide else 6), RT + 2.0, TZ), 1.05 if wide else 0.95, 0.13, 30 if wide else 36)
cam = D.cam
top, mid, hor = (0.22, 0.45, 0.85), (0.52, 0.72, 0.94), (0.86, 0.91, 0.95); sun = (-0.5, 0.62, 0.6)
sky(c, cam, top, mid, hor, sun_dir=sun); mountains(c, cam, hor); clouds(c, cam, 0.0)
sc = Scene(cam, light=sun, amb=0.5, fog=hor, fog_d=0.0011, shadow_a=0.28)
sc.ground(terrain_faces()); trees(sc, cam); houses(sc); portal(sc); deck(sc, cam); masts(sc, cam, sides=(-1,) if not wide else (-1, 1))
S = train(sc, xf); lights(sc, S, 0.0, spark=1.0)
sc.render(c)
r = random.Random(4); c.set_line_width(5)
for k in range(30):
    y = r.uniform(VH * 0.35, VH * 0.85); x = r.uniform(0, VW); L = r.uniform(120, 360); c.move_to(x, y); c.line_to(x - L, y)
c.set_source_rgba(1, 1, 1, 0.3); c.stroke()
vignette(c, 0.35)
if wide:
    title(c, "HOW TO BUILD A", 560, 120, 96, WHITE); title(c, "BULLET TRAIN", 580, 260, 150, GOLD)
    c.save(); c.translate(1580, 860); rrect(c, -260, -100, 520, 200, 50, fill=(0.06, 0.08, 0.14), line=GOLD, lw=8, a=0.92)
    text(c, "320", -60, -6, 130, GOLD, font=FONT_T, bold=False, stroke=OUT, sw=10); text(c, "km/h", 150, 28, 54, WHITE, font=FONT_T, bold=False); c.restore()
    fn = "thumbnail-how-to-build-a-bullet-train-1280x720.jpg"
else:
    title(c, "HOW TO BUILD A", VW / 2, 260, 96, WHITE); title(c, "BULLET TRAIN", VW / 2, 400, 140, GOLD)
    c.save(); c.translate(VW / 2, 1560); rrect(c, -280, -110, 560, 220, 55, fill=(0.06, 0.08, 0.14), line=GOLD, lw=8, a=0.92)
    text(c, "320", -60, -6, 140, GOLD, font=FONT_T, bold=False, stroke=OUT, sw=10); text(c, "km/h", 160, 30, 58, WHITE, font=FONT_T, bold=False); c.restore()
    fn = "cover-how-to-build-a-bullet-train-1080x1920.jpg"
c_surf.write_to_png("/tmp/_cov.png"); im = Image.open("/tmp/_cov.png").convert("RGB")
if wide: im = im.resize((1280, 720), Image.LANCZOS)
im.save(os.path.join(out, fn), quality=92); print(fn)
