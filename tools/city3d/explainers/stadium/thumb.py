"""Covers: ENGINE_SIZE=1920x1080 -> thumbnail 1280x720 ; ENGINE_SIZE=1080x1920 -> vertical cover.   python3 thumb.py <outdir>"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
out = sys.argv[1]; sys.argv = ["x"]
import stadium as D
from stadium import *
from PIL import Image
wide = VW > VH
surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, VW, VH); c = cairo.Context(surf)
D.cam.__init__(VW, VH, fov=38 if wide else 56)
D.cam.orbit(V(0, 18, 0), 0.62 if wide else 1.38, 0.42 if wide else 0.62, 360 if wide else 420)
s = dict(site=1, piles=1, pitch=1, t1=1, t2=1, fac=1, seats=1, ring=1, roof=1, truss=1, skel=1, memb=1, opn=0.55, crowd=1, cranes=0, load=None, rain=0, film=0, wind=0, gold=0.35, wheels=0)
gold = 0.35; top = lc((0.22, 0.45, 0.85), (0.25, 0.25, 0.5), gold); mid = lc((0.52, 0.72, 0.94), (0.9, 0.55, 0.42), gold); hor = lc((0.86, 0.91, 0.95), (1.0, 0.74, 0.48), gold)
sun = lc((-0.5, 0.62, 0.6), (0.9, 0.25, 0.3), gold)
sky(c, D.cam, top, mid, hor, sun_dir=sun); mountains(c, D.cam, hor); clouds(c, D.cam, 3.0)
sc = Scene(D.cam, light=sun, amb=0.5, fog=hor, fog_d=0.0006, shadow_a=0.25)
surroundings(sc, 3.0); pitch(sc, s); bowl(sc, s, 3.0); roof_fixed(sc, s); trusses(sc, s); panels(sc, s, 3.0)
sc.render(c); vignette(c, 0.35)
for sgn in ((1,) if wide else (-1, 1)):
    q = D.cam.proj(V(sgn * (PAN_SHIFT * 0.55 + 60), 70, 0)); q0 = D.cam.proj(V(sgn * (PAN_SHIFT * 0.55 + 20), 70, 0))
    if q and q0: arrow2d(c, q[0], q[1], 160 if wide else 140, GREEN, math.atan2(q[1] - q0[1], q[0] - q0[0]))
if wide:
    title(c, "HOW TO BUILD A", 520, 110, 84, WHITE); title(c, "STADIUM", 520, 230, 170, GOLD)
    label(c, "ROOF THAT OPENS!", 1500, 960, 70, col=WHITE, bg=RED)
    fn = "thumbnail-how-to-build-a-stadium-1280x720.jpg"
else:
    title(c, "HOW TO BUILD A", VW / 2, 250, 90, WHITE); title(c, "STADIUM", VW / 2, 390, 170, GOLD)
    label(c, "WITH A ROOF THAT OPENS!", VW / 2, 1540, 60, col=WHITE, bg=RED)
    label(c, "= 20 JUMBO JETS", VW / 2, 1680, 54, col=OUT, bg=GOLD)
    fn = "cover-how-to-build-a-stadium-1080x1920.jpg"
surf.write_to_png(os.path.join(out, "_cov.png")); im = Image.open(os.path.join(out, "_cov.png")).convert("RGB")
if wide: im = im.resize((1280, 720), Image.LANCZOS)
im.save(os.path.join(out, fn), quality=92); os.remove(os.path.join(out, "_cov.png")); print(fn)
