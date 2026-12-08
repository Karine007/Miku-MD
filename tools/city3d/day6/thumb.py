import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE))
OUT_ARG = sys.argv[1] if len(sys.argv) > 1 else "."
sys.argv = ["x"]
import day6 as D
from engine import *
from world import name_tag
from PIL import Image, ImageEnhance
OUTD = OUT_ARG
D.G["cover"] = True
def shot(nm, fr, out):
    i = D.IDX[nm]; T = D.TL[i][0] + (D.TL[i][1] - D.TL[i][0]) * fr
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, 1920, 1080); c = cairo.Context(s); D.frame(c, int(T * 30)); s.write_to_png(out)
shot("problem", 0.5, "_a.png"); shot("write", 0.8, "_b.png")
A = ImageEnhance.Color(Image.open("_a.png").convert("RGB")).enhance(1.2); B = ImageEnhance.Color(Image.open("_b.png").convert("RGB")).enhance(1.35)
out = Image.new("RGB", (1920, 1080)); out.paste(A.crop((480, 0, 1440, 1080)), (0, 0)); out.paste(B.crop((480, 0, 1440, 1080)), (960, 0)); out.save("_c.png")
s = cairo.ImageSurface.create_from_png("_c.png"); c = cairo.Context(s)
c.set_source_rgb(1, 1, 1); c.move_to(960, 0); c.line_to(960, 1080); c.set_line_width(14); c.stroke()
label(c, "NOBODY CAN READ", 480, 120, 80, col=WHITE, bg=RED)
label(c, "FIRST SCHOOL!", 1440, 120, 80, col=OUT, bg=GOLD)
c.save(); c.translate(960, 560)
c.move_to(-120, -70); c.line_to(40, -70); c.line_to(40, -140); c.line_to(170, 0); c.line_to(40, 140); c.line_to(40, 70); c.line_to(-120, 70); c.close_path()
c.set_source_rgb(*RED); c.fill_preserve(); c.set_source_rgb(1, 1, 1); c.set_line_width(10); c.stroke(); c.restore()
title(c, "WE BUILT A SCHOOL!", 960, 930, 120, GOLD)
c.save(); c.translate(1520, 330); c.rotate(0.08); name_tag(c, 0, 0, "YOUR DESK?", 1.0); c.restore()
s.write_to_png("_t.png")
Image.open("_t.png").convert("RGB").resize((1280, 720), Image.LANCZOS).save(os.path.join(OUTD, "thumbnail-build-a-city-day-6-1280x720.jpg"), quality=93)
print("thumb ok")
