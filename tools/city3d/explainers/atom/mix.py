"""Atom smasher sound: countryside birds, tunnel hum, vacuum pumps, magnet clanks, helium hiss, electric zaps, whooshing beams, collisions.   (cd <work>; AUDIO=... python3 mix.py)"""
import os, sys, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
sys.argv = ["x"]
import atom as D
from mixer import Mix, SR
M = Mix(D.AUDIO, chords=[[246.94, 311.13, 369.99], [220.0, 277.18, 329.63], [196.0, 246.94, 293.66], [220.0, 261.63, 329.63]], bar=2.6, music_gain=0.075, fx_duck=0.6)
fr = lambda nm, f: M.start(nm) + f * (M.end(nm) - M.start(nm))
def hum(d, f=60):
    y = M.y(d); return (np.sin(2 * np.pi * f * y) * 0.5 + np.sin(2 * np.pi * f * 3.01 * y) * 0.2 + M.lp(M.noise[:len(y)], 20) * 2).astype(np.float32)
for nm in ("hook", "tunnel", "boost", "speed", "smash", "outro"): M.birds(M.start(nm), M.end(nm), g=0.015)
for nm in ("rock", "pipes", "magnets", "cold", "brrr", "bottle", "push"): M.bed(hum(M.end(nm) - M.start(nm) + 0.5, 50), 0.025, M.start(nm), M.end(nm))
M.bed(M.lp(M.noise, 25) * 2.5, 0.03, fr("pipes", 0.5), M.end("pipes"))
for k in range(8): M.put(fr("magnets", 0.15) + k * 0.4, M.clank(400, 0.4), 0.04)
M.bed(M.hp(M.noise, 7) * 1.2, 0.025, M.start("cold"), M.end("brrr"))
M.put(M.start("brrr") + 0.1, M.ding(2093, 0.6), 0.04)
for k in range(5): M.put(fr("bottle", 0.5) + k * 0.12, M.chirp(3000, 0.05), 0.03)
for k in range(5): M.put(fr("boost", 0.1) + k * 0.6, M.whoosh(0.5), 0.03)
for k in range(10): M.put(fr("push", 0.1) + k * (0.5 - k * 0.035), M.whoosh(0.3), 0.03)
for k in range(12): M.put(fr("speed", 0.1) + k * 0.28, M.whoosh(0.25), 0.03)
for k in range(4): M.put(fr("smash", 0.55) + k * 0.4, M.boom(0.8), 0.06)
M.put(fr("detector", 0.6), M.boom(1.0), 0.08); M.put(M.start("discover") + 0.2, M.bell(880, 2.4), 0.05)
for w in ("ring", "cold", "camera"): M.put(M.at("outro", D.widx(D.META[D.IDX["outro"]]["words"], w)), M.ding(1568, 0.6), 0.05)
W = lambda nm, key: (nm, D.widx(D.META[D.IDX[nm]]["words"], key))
cw = D.META[D.IDX["cta"]]["words"]
M.pops([W("hook", "countries"), W("hook", "light"), W("tunnel", "twenty"), W("pipes", "air"), W("pipes", "emptier"), W("magnets", "thousand"), W("magnets", "bus"),
        W("cold", "helium"), W("cold", "colder"), W("boost", "smaller"), W("boost", "big"), W("push", "faster"), W("push", "bend"), W("speed", "eleven"),
        W("smash", "opposite"), W("smash", "four"), W("detector", "five"), W("detector", "millions"), ("cta", D.widx(cw, "base") - 2), ("cta", D.widx(cw, "tower") - 2), ("cta", D.widx(cw, "tell")), ("sub", 0), ("sub", 2)])
M.render("mix.wav")
