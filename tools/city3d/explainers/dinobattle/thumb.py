"""Covers: ENGINE_SIZE=1920x1080 -> thumbnail 1280x720 ; ENGINE_SIZE=1080x1920 -> vertical cover.   python3 thumb.py <outdir>"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
out = sys.argv[1]; sys.argv = ["x"]
import dinobattle as D
from dinobattle import *
from PIL import Image
wide = VW > VH
surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, VW, VH); c = cairo.Context(surf)
D.cam.__init__(VW, VH, fov=50 if wide else 60)
T = 2.0
if wide: D.cam.orbit(V(0, 3.6, 0), 0.0, 0.0, 17)
else: D.cam.orbit(V(0, 3.0, 0), 0.0, -0.02, 19)
sun = (-0.45, 0.62, 0.62); hor = (0.95, 0.85, 0.7)
sky(c, D.cam, (0.25, 0.4, 0.8), (0.75, 0.65, 0.75), hor, sun_dir=sun); mountains(c, D.cam, hor); clouds(c, D.cam, T, a=0.7)
sc = Scene(D.cam, light=sun, amb=0.7, fog=hor, fog_d=0.0012, shadow_a=0.25)
D.scenery(sc, T, D.cam)
D.dino(sc, "trex", D.gp(-6.2, 0), 0.0, T, roar=1.0)
D.dino(sc, "spino", D.gp(7.6, 0), math.pi, T, roar=1.0)
sc.render(c); vignette(c, 0.35)
if wide:
    title(c, "T-REX", 330, 150, 150, hx("#a7c957")); title(c, "SPINOSAURUS", 1500, 150, 120, hx("#f4845f"))
    title(c, "VS", VW / 2, 170, 140, WHITE)
    label(c, "WHO WOULD WIN?", VW / 2, 970, 84, col=OUT, bg=GOLD)
    fn = "thumbnail-t-rex-vs-spinosaurus-1280x720.jpg"
else:
    label(c, "BEAST BATTLE", VW / 2, 200, 70, col=WHITE, bg=RED)
    title(c, "T-REX", VW / 2, 360, 160, hx("#a7c957")); title(c, "VS", VW / 2, 500, 110, WHITE); title(c, "SPINOSAURUS", VW / 2, 630, 112, hx("#f4845f"))
    label(c, "WHO WOULD WIN?", VW / 2, 1600, 76, col=OUT, bg=GOLD)
    fn = "cover-t-rex-vs-spinosaurus-1080x1920.jpg"
surf.write_to_png(os.path.join(out, "_cov.png")); im = Image.open(os.path.join(out, "_cov.png")).convert("RGB")
if wide: im = im.resize((1280, 720), Image.LANCZOS)
im.save(os.path.join(out, fn), quality=92); os.remove(os.path.join(out, "_cov.png")); print(fn)
