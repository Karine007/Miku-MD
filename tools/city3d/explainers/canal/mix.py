"""Canal lock explainer sound: water, birds, machines, gates, rushing culverts, ship horn.   (cd <work>; AUDIO=... python3 mix.py)"""
import os, sys, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
sys.argv = ["x"]
import canal as D
from mixer import Mix, SR
M = Mix(D.AUDIO, chords=[[293.66, 369.99, 440.0], [246.94, 311.13, 369.99], [261.63, 329.63, 392.0], [220.0, 277.18, 329.63]], bar=2.4, music_gain=0.07, fx_duck=0.6)
fr = lambda nm, f: M.start(nm) + f * (M.end(nm) - M.start(nm))
tt = np.arange(M.N) / SR
M.bed(M.wind(), 0.008, 0, M.TOT)
M.birds(0, M.TOT, dens=0.5, g=0.012)
def engine(d, f=45):
    y = M.y(d); return (np.sin(2 * np.pi * f * y) * 0.5 + np.sin(2 * np.pi * f * 2.02 * y) * 0.22 + M.lp(M.noise[:len(y)], 15) * 2).astype(np.float32)
def horn(f=110, d=1.6):
    y = M.y(d); env = np.minimum(1, y * 8) * np.minimum(1, (d - y) * 3)
    return ((np.sin(2 * np.pi * f * y) + 0.5 * np.sin(2 * np.pi * f * 2 * y) + 0.3 * np.sin(2 * np.pi * f * 3 * y)) * env * 0.5).astype(np.float32)
M.put(fr("hook", 0.05), horn(), 0.05); M.put(fr("lake", 0.1), horn(98), 0.05)
for nm in ("hook", "enter", "rise", "bath", "next", "mules", "lake", "outro"):
    M.bed(engine(M.end(nm) - M.start(nm) + 0.5), 0.018, M.start(nm), M.end(nm))
for nm in ("hook", "fill", "rise"):
    M.bed(M.lp(M.noise, 3) * 2.0, 0.035, fr(nm, 0.15), M.end(nm))                     # rushing water
M.bed(M.lp(M.noise, 3) * 1.5, 0.025, fr("next", 0.35), fr("next", 0.6)); M.bed(M.lp(M.noise, 3) * 1.5, 0.025, fr("next", 0.84), M.end("next"))
for k in range(10): M.put(fr("dig", 0.1) + k * 0.45, M.thud(85), 0.08)
for k in range(9): M.put(fr("walls", 0.1) + k * 0.55, M.clank(900 + 150 * (k % 4), 0.3), 0.03)
for k in range(3): M.put(fr("gates", 0.15) + k * 0.9, M.clank(260, 0.7), 0.06)
M.put(fr("enter", 0.78), M.clank(220, 0.9), 0.07); M.put(fr("next", 0.05), M.clank(220, 0.9), 0.05); M.put(fr("mules", 0.05), M.clank(220, 0.9), 0.05)
for k in range(3): M.put(fr("fill", 0.22) + k * 0.25, M.clank(500, 0.3), 0.04)
for k in range(6): M.put(fr("mules", 0.2) + k * 0.5, M.chirp(2400, 0.08), 0.02)
M.put(M.start("bath") + 0.1, M.ding(1046, 0.7), 0.04)
for w in ("concrete", "giant", "gravity"): M.put(M.at("outro", D.widx(D.META[D.IDX["outro"]]["words"], w)), M.ding(1568, 0.6), 0.05)
W = lambda nm, key: (nm, D.widx(D.META[D.IDX[nm]]["words"], key))
cw = D.META[D.IDX["cta"]]["words"]
M.pops([W("hook", "climb"), W("hook", "water"), W("problem", "downhill"), W("idea", "staircase"), W("dig", "three"), W("walls", "lake"), W("gates", "hollow"),
        W("enter", "close"), W("fill", "gravity"), W("mules", "locomotives"), W("lake", "dam"), W("save", "basins"), W("save", "again"),
        ("cta", D.widx(cw, "tower") - 2), ("cta", D.widx(cw, "giant") - 2), ("cta", D.widx(cw, "tell")), ("sub", 0), ("sub", 2)])
M.render("mix.wav")
