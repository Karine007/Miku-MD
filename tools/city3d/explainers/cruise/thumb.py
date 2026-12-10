"""Covers: ENGINE_SIZE=1920x1080 -> thumbnail 1280x720 ; ENGINE_SIZE=1080x1920 -> vertical cover.   python3 thumb.py <outdir>"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
out = sys.argv[1]; sys.argv = ["x"]
import cruise as D
from cruise import *
from PIL import Image
wide = VW > VH
surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, VW, VH); c = cairo.Context(surf)
D.cam.__init__(VW, VH, fov=44 if wide else 60)
i = D.IDX["hook"]; s = D.state("hook", i, 3.0); s.update(ship_x=0.0, ship_z=40.0)
if wide: D.cam.orbit(V(-10, 8, 40), 0.8, 0.2, 330)
else: D.cam.orbit(V(10, 32, 40), 0.85, 0.22, 300)
sun = (-0.45, 0.62, 0.62)
sky(c, D.cam, (0.2, 0.45, 0.85), (0.5, 0.72, 0.95), (0.85, 0.92, 0.97), sun_dir=sun); mountains(c, D.cam, (0.85, 0.92, 0.97)); clouds(c, D.cam, 2.0, a=0.85)
sc = Scene(D.cam, light=sun, amb=0.55, fog=(0.85, 0.92, 0.97), fog_d=0.0004, shadow_a=0.18)
dx, dz = D.sea_scene(sc, s, 2.0)
F = D.ship_faces(s, 2.0)
G = [f for f in F if D.f_ctr(f)[1] > -0.5 or abs(f.n[1]) > 0.5]
sc.faces(xform(G, lambda p: V(p[0] + dx, max(p[1], -0.3), p[2] + dz)))
D.sc_ship_extras(sc, dict(s, pods=0, fins=0, thr=0), 2.0, dx, dz, 0.0)
D.wake(sc, V(D.L0 + dx, 0, dz), V(1, 0, 0), 2.0, n=10, w=1.6)
sc.render(c); vignette(c, 0.3)
if wide:
    title(c, "HOW TO BUILD A", 470, 110, 80, WHITE); title(c, "GIANT", 470, 235, 150, GOLD); title(c, "CRUISE SHIP", 560, 380, 140, GOLD)
    label(c, "WATER SLIDES ON A SHIP!", 1440, 980, 64, col=WHITE, bg=BLUE)
    fn = "thumbnail-how-to-build-a-giant-cruise-ship-1280x720.jpg"
else:
    title(c, "HOW TO BUILD A", VW / 2, 250, 86, WHITE); title(c, "GIANT", VW / 2, 385, 150, GOLD); title(c, "CRUISE SHIP", VW / 2, 530, 130, GOLD)
    label(c, "3 FOOTBALL FIELDS LONG", VW / 2, 1560, 58, col=WHITE, bg=BLUE)
    label(c, "WATER SLIDES + A PARK", VW / 2, 1690, 50, col=OUT, bg=GOLD)
    fn = "cover-how-to-build-a-giant-cruise-ship-1080x1920.jpg"
surf.write_to_png(os.path.join(out, "_cov.png")); im = Image.open(os.path.join(out, "_cov.png")).convert("RGB")
if wide: im = im.resize((1280, 720), Image.LANCZOS)
im.save(os.path.join(out, fn), quality=92); os.remove(os.path.join(out, "_cov.png")); print(fn)
