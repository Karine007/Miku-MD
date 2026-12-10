"""Sewer sound: city traffic, flushing, flowing water, digging, tunnel machine grind, ring clanks, storm, pumps, bubbling tanks.   (cd <work>; AUDIO=... python3 mix.py)"""
import os, sys, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
sys.argv = ["x"]
import sewer as D
from mixer import Mix, SR
M = Mix(D.AUDIO, chords=[[220.0, 261.63, 329.63], [196.0, 246.94, 293.66], [174.61, 220.0, 261.63], [164.81, 207.65, 246.94]], bar=2.6, music_gain=0.075, fx_duck=0.6)
fr = lambda nm, f: M.start(nm) + f * (M.end(nm) - M.start(nm))
tt = np.arange(M.N) / SR
flow = (M.lp(M.noise, 10) * 2.2 + M.hp(M.noise, 2) * 0.3).astype(np.float32)
M.bed(flow, 0.018, 0, M.TOT)
M.bed(M.lp(M.noise, 3) * 1.5, 0.012, 0, M.end("branches"))
M.put(fr("why", 0.2), M.whoosh(1.4), 0.08); M.put(fr("why", 0.22), M.lp(M.noise[:SR], 12) * 2, 0.05)
for k in range(10): M.put(fr("shaft", 0.1) + k * 0.45, M.thud(80, 0.4), 0.06)
grind = (np.sin(2 * np.pi * 38 * tt) * 0.4 + M.lp(M.noise, 8) * 2.5).astype(np.float32)
M.bed(grind, 0.05, M.start("tbm"), M.end("rings"))
for k in range(7): M.put(fr("rings", 0.25) + k * 0.45, M.clank(600, 0.4), 0.05)
M.put(M.start("bus") + 0.1, M.ding(1568, 0.8), 0.05)
for k in range(8): M.put(fr("manhole", 0.15) + k * 0.4, M.clank(1500, 0.15), 0.025)
M.put(M.start("storm"), M.boom(1.4), 0.1); M.bed(M.hp(M.noise, 3) * 1.6, 0.04, M.start("storm"), M.end("storm"))
M.bed(M.lp(M.noise, 14) * 3, 0.04, fr("storm", 0.3), M.end("storm"))
def hum(d, f=60):
    y = M.y(d); return (np.sin(2 * np.pi * f * y) * 0.5 + np.sin(2 * np.pi * f * 3.01 * y) * 0.2 + M.lp(M.noise[:len(y)], 20) * 2).astype(np.float32)
M.bed(hum(M.end("pumps") - M.start("pumps") + 0.5, 52), 0.03, M.start("pumps"), M.end("pumps"))
for k in range(16): M.put(fr("bacteria", 0.0) + k * 0.25 + M.rng.uniform(0, 0.1), M.chirp(700 + 300 * M.rng.random(), 0.05), 0.012)
for k in range(10): M.put(fr("bugs", 0.0) + k * 0.2, M.chirp(900 + 300 * M.rng.random(), 0.05), 0.012)
M.put(M.start("bugs") + 0.1, M.ding(1046, 0.7), 0.04)
M.put(fr("clean", 0.4), M.bell(880, 2.0), 0.04)
for w in ("downhill", "giant", "hungry"): M.put(M.at("outro", D.widx(D.META[D.IDX["outro"]]["words"], w)), M.ding(1568, 0.6), 0.05)
W = lambda nm, key: (nm, D.widx(D.META[D.IDX[nm]]["words"], key))
cw = D.META[D.IDX["cta"]]["words"]
M.pops([W("hook", "hidden"), W("slope", "gravity"), W("branches", "small"), W("branches", "bigger"), W("shaft", "deeper"), W("tbm", "boring"), W("tbm", "day"),
        W("manhole", "manhole"), W("manhole", "check"), W("storm", "tanks"), W("storm", "flood"), W("pumps", "lift"), W("plant", "screens"), W("plant", "mud"),
        W("bacteria", "bacteria"), W("clean", "clean"), ("cta", D.widx(cw, "hotel") - 2), ("cta", D.widx(cw, "launch") - 2), ("cta", D.widx(cw, "tell")), ("sub", 0), ("sub", 2)])
M.render("mix.wav")
