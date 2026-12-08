"""Island explainer sound: sea, gulls, dredgers, sand jets, machines, storm.   (cd <work>; AUDIO=... python3 mix.py)"""
import os, sys, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
sys.argv = ["x"]
import island as D
from mixer import Mix, SR
M = Mix(D.AUDIO, chords=[[261.63, 329.63, 392.0], [220.0, 277.18, 329.63], [293.66, 369.99, 440.0], [246.94, 311.13, 369.99]], bar=2.4, music_gain=0.07, fx_duck=0.6)
fr = lambda nm, f: M.start(nm) + f * (M.end(nm) - M.start(nm))
n = M.N; tt = np.arange(n) / SR
surf = M.lp(M.noise, 6) * 1.6 * (0.6 + 0.4 * np.sin(tt * 2 * np.pi * 0.12))
M.bed(surf, 0.025, 0, M.TOT)
M.bed(M.wind(), 0.008, 0, M.TOT)
M.birds(M.start("hook"), M.end("spot"), dens=0.6, g=0.015); M.birds(M.start("build"), M.end("sink"), dens=0.6, g=0.015)
def engine(d, f=48):
    y = M.y(d); return (np.sin(2 * np.pi * f * y) * 0.5 + np.sin(2 * np.pi * f * 2.01 * y) * 0.25 + M.lp(M.noise[:len(y)], 15) * 2).astype(np.float32)
for nm in ("dredge", "rainbow", "fountain", "layers"):
    M.bed(engine(M.end(nm) - M.start(nm) + 0.5), 0.03, M.start(nm), M.end(nm))
for nm in ("rainbow", "fountain", "layers"):
    M.bed(M.hp(M.noise, 4) * 0.8, 0.02, M.start(nm), M.end(nm))
for k in range(8): M.put(fr("wall", 0.1) + k * 0.55, M.thud(80), 0.1)
for k in range(10): M.put(fr("drains", 0.15) + k * 0.45, M.clank(700, 0.3), 0.03)
M.bed(M.lp(M.noise, 3) * (0.6 + 0.4 * (np.sin(tt * 2 * np.pi * 14) > 0)), 0.035, fr("vibro", 0.05), M.end("vibro"))
for k in range(6): M.put(fr("press", 0.2) + k * 0.6, M.thud(70), 0.09)
M.bed(M.lp(M.noise, 40) * 5 * (0.6 + 0.4 * np.sin(tt * 1.3)), 0.05, M.start("armor"), M.end("armor"))
for k in range(4): M.put(fr("armor", 0.15) + k * 1.0, M.boom(1.2, 50), 0.05)
for k in range(5): M.put(fr("test", 0.25) + k * 0.4, M.pop(800 + 100 * k), 0.06)
for k in range(9): M.put(fr("build", 0.08) + k * 0.5, M.clank(1000 + 150 * (k % 4), 0.3), 0.03)
M.put(fr("hook", 0.1), M.whoosh(1.5), 0.05); M.put(fr("wow", 0.05), M.whoosh(1.5), 0.05)
M.put(M.start("fountain") + 0.1, M.ding(1046, 0.7), 0.04); M.put(M.start("wow") + 0.1, M.ding(1318, 0.8), 0.04)
for w in ("rock", "millions", "drains", "shake"): M.put(M.at("outro", D.widx(D.META[D.IDX["outro"]]["words"], w)), M.ding(1568, 0.6), 0.05)
W = lambda nm, key: (nm, D.widx(D.META[D.IDX[nm]]["words"], key))
cw = D.META[D.IDX["cta"]]["words"]
M.pops([W("hook", "forty"), W("hook", "sand"), W("wall", "ring"), W("dredge", "suck"), W("rainbow", "rainbowing"), W("soft", "jelly"), W("press", "weight"),
        W("armor", "legs"), W("build", "roads"), W("build", "pipes"), W("build", "power"), W("build", "buildings"), W("sink", "raise"),
        ("cta", D.widx(cw, "city") - 2), ("cta", D.widx(cw, "tower") - 2), ("cta", D.widx(cw, "tell")), ("sub", 0), ("sub", 2)])
M.render("mix.wav")
