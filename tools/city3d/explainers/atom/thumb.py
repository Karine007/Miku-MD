"""Covers: ENGINE_SIZE=1920x1080 -> thumbnail 1280x720 ; ENGINE_SIZE=1080x1920 -> vertical cover.   python3 thumb.py <outdir>"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
out = sys.argv[1]; sys.argv = ["x"]
import atom as D
from atom import *
from PIL import Image
wide = VW > VH
surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, VW, VH); c = cairo.Context(surf)
D.cam.__init__(VW, VH, fov=44 if wide else 60)
s = D.state("detector", D.IDX["detector"], 99.0); s["event"] = 1
if wide: D.cam.orbit(D.DC + V(6, -2, 0), 1.35, 0.1, 40)
else: D.cam.orbit(D.DC + V(4, -8, 0), 1.35, 0.1, 50)
g = cairo.LinearGradient(0, 0, 0, VH); g.add_color_stop_rgb(0, 0.25, 0.26, 0.3); g.add_color_stop_rgb(1, 0.45, 0.46, 0.5); c.set_source(g); c.paint()
sc = Scene(D.cam, light=(-0.3, 0.9, 0.4), amb=0.68, fog=(0.4, 0.42, 0.46), fog_d=0.0015, shadow_a=0.0)
D.cavern(sc, s, 2.3); sc.render(c); vignette(c, 0.35)
if wide:
    title(c, "HOW TO BUILD AN", 1450, 330, 76, WHITE); title(c, "ATOM", 1450, 460, 170, GOLD); title(c, "SMASHER", 1450, 610, 150, GOLD)
    label(c, "A 27 KM RING!", 470, 980, 64, col=WHITE, bg=BLUE)
    fn = "thumbnail-how-to-build-an-atom-smasher-1280x720.jpg"
else:
    title(c, "HOW TO BUILD AN", VW / 2, 250, 84, WHITE); title(c, "ATOM", VW / 2, 390, 170, GOLD); title(c, "SMASHER", VW / 2, 540, 150, GOLD)
    label(c, "A 27 KM RING!", VW / 2, 1560, 60, col=WHITE, bg=BLUE)
    label(c, "ALMOST LIGHT SPEED", VW / 2, 1690, 50, col=OUT, bg=GOLD)
    fn = "cover-how-to-build-an-atom-smasher-1080x1920.jpg"
surf.write_to_png(os.path.join(out, "_cov.png")); im = Image.open(os.path.join(out, "_cov.png")).convert("RGB")
if wide: im = im.resize((1280, 720), Image.LANCZOS)
im.save(os.path.join(out, fn), quality=92); os.remove(os.path.join(out, "_cov.png")); print(fn)
