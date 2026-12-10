"""Floating city sound: sea and gulls, rock drops, concrete work, flooding dock, tug horns, pumps, storm and thunder.   (cd <work>; AUDIO=... python3 mix.py)"""
import os, sys, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
sys.argv = ["x"]
import floatcity as D
from mixer import Mix, SR
M = Mix(D.AUDIO, chords=[[261.63, 329.63, 392.0], [220.0, 277.18, 329.63], [174.61, 220.0, 261.63], [196.0, 246.94, 293.66]], bar=2.6, music_gain=0.075, fx_duck=0.6)
fr = lambda nm, f: M.start(nm) + f * (M.end(nm) - M.start(nm))
tt = np.arange(M.N) / SR
surf = (M.lp(M.noise, 6) * (0.6 + 0.4 * np.sin(tt * 2 * np.pi * 0.12))).astype(np.float32)
M.bed(surf * 2.0, 0.02, 0, M.TOT)
def gulls(a, b, g=0.012):
    for k in range(int((b - a) / 2.2)):
        t = a + k * 2.2 + M.rng.uniform(0, 0.8); M.put(t, M.chirp(2200, 0.18), g); M.put(t + 0.22, M.chirp(1900, 0.22), g * 0.8)
for nm in ("hook", "bay", "hex", "build", "power", "reef", "outro"): gulls(M.start(nm), M.end(nm))
for k in range(10): M.put(fr("breakwater", 0.1) + k * 0.6, M.thud(70, 0.5), 0.07); M.put(fr("breakwater", 0.12) + k * 0.6, M.whoosh(0.4), 0.02)
for k in range(8): M.put(fr("pontoon", 0.1) + k * 0.7, M.clank(900, 0.3), 0.03)
M.bed(M.lp(M.noise, 18) * 3, 0.05, fr("tow", 0.05), fr("tow", 0.5))
M.put(fr("tow", 0.55), M.bell(130, 1.6), 0.08); M.put(fr("tow", 0.7), M.bell(130, 1.0), 0.06)
M.put(M.start("boat") + 0.1, M.ding(1568, 0.8), 0.05)
for k in range(9): M.put(fr("hex", 0.15) + k * 0.45, M.clank(500, 0.4), 0.04)
for k in range(6): M.put(fr("anchor", 0.1) + k * 0.25, M.clank(1300, 0.15), 0.03)
for k in range(10): M.put(fr("build", 0.1) + k * 0.4, M.thud(160, 0.25), 0.03)
M.bed(M.lp(M.noise, 30) * 2, 0.02, fr("level", 0.2), fr("level", 0.8))
M.put(fr("level", 0.85), M.ding(1318, 0.6), 0.05)
M.put(M.start("storm"), M.boom(1.5), 0.12)
M.bed(M.wind(), 0.05, M.start("storm"), M.end("rise"))
M.bed(M.hp(M.noise, 3) * 1.5, 0.03, M.start("storm"), M.end("rise"))
M.put(fr("rise", 0.4), M.whoosh(1.2), 0.05); M.put(fr("rise", 0.7), M.ding(1568, 0.8), 0.05)
for w in ("calm", "floating", "strong"): M.put(M.at("outro", D.widx(D.META[D.IDX["outro"]]["words"], w)), M.ding(1568, 0.6), 0.05)
W = lambda nm, key: (nm, D.widx(D.META[D.IDX[nm]]["words"], key))
cw = D.META[D.IDX["cta"]]["words"]
M.pops([W("hook", "ground"), W("bay", "calm"), W("bay", "deep"), W("breakwater", "breakwater"), W("pontoon", "hollow"), W("pontoon", "dry"), W("why", "pushes"),
        W("tow", "flood"), W("tow", "tugboats"), W("hex", "honeycomb"), W("hex", "bendy"), W("anchor", "chains"), W("build", "few"), W("power", "solar"),
        W("reef", "gardens"), W("reef", "reef"), W("rise", "rises"), ("cta", D.widx(cw, "base") - 2), ("cta", D.widx(cw, "hotel") - 2), ("cta", D.widx(cw, "tell")), ("sub", 0), ("sub", 2)])
M.render("mix.wav")
