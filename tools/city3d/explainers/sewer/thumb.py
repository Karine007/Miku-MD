"""Covers: ENGINE_SIZE=1920x1080 -> thumbnail 1280x720 ; ENGINE_SIZE=1080x1920 -> vertical cover.   python3 thumb.py <outdir>"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
out = sys.argv[1]; sys.argv = ["x"]
import sewer as D
from sewer import *
from PIL import Image
wide = VW > VH
surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, VW, VH); c = cairo.Context(surf)
D.cam.__init__(VW, VH, fov=44 if wide else 60)
s = D.state("outro", D.IDX["outro"], 1.0); s["gold"] = 0; s["bus"] = 1
if wide: D.cam.orbit(V(-60, -30, 0), -0.22, 0.04, 120)
else: D.cam.orbit(V(-60, -58, 0), -0.18, 0.04, 140)
sky(c, D.cam, (0.2, 0.45, 0.85), (0.5, 0.72, 0.95), (0.85, 0.92, 0.97), sun_dir=(-0.45, 0.62, 0.62)); mountains(c, D.cam, (0.85, 0.92, 0.97)); clouds(c, D.cam, 2.0, a=0.8)
sc = Scene(D.cam, light=(-0.45, 0.62, 0.62), amb=0.55, fog=(0.85, 0.92, 0.97), fog_d=0.0004, shadow_a=0.18)
S = D.static(); sc.ground(S["S"]); sc.ground(S["G"])
D.city(sc, s, 2.0); D.network(sc, s, 2.0); D.shaft(sc, s, 2.0); D.tunnel(sc, s, 2.0); D.storm_tank(sc, s, 2.0); D.manhole(sc, s, 2.0)
sc.render(c); vignette(c, 0.3)
if wide:
    title(c, "HOW TO BUILD THE", 1440, 380, 70, WHITE); title(c, "SEWERS", 1440, 500, 150, GOLD); title(c, "UNDER A CITY", 1440, 630, 100, GOLD)
    label(c, "A HIDDEN RIVER!", 470, 980, 68, col=WHITE, bg=BLUE)
    fn = "thumbnail-how-to-build-city-sewers-1280x720.jpg"
else:
    title(c, "HOW TO BUILD THE", VW / 2, 250, 80, WHITE); title(c, "SEWERS", VW / 2, 390, 160, GOLD); title(c, "UNDER A CITY", VW / 2, 530, 110, GOLD)
    label(c, "A HIDDEN RIVER!", VW / 2, 1560, 62, col=WHITE, bg=BLUE)
    label(c, "BIG ENOUGH FOR A BUS", VW / 2, 1690, 50, col=OUT, bg=GOLD)
    fn = "cover-how-to-build-city-sewers-1080x1920.jpg"
surf.write_to_png(os.path.join(out, "_cov.png")); im = Image.open(os.path.join(out, "_cov.png")).convert("RGB")
if wide: im = im.resize((1280, 720), Image.LANCZOS)
im.save(os.path.join(out, fn), quality=92); os.remove(os.path.join(out, "_cov.png")); print(fn)
