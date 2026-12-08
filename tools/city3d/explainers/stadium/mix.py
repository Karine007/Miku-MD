"""Stadium explainer sound: crowd, construction, drills, motor hum, rain, wind.   (cd <work>; AUDIO=... python3 mix.py)"""
import os, sys, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
sys.argv = ["x"]
import stadium as D
from mixer import Mix, SR
M = Mix(D.AUDIO, chords=[[261.63, 329.63, 392.0], [293.66, 369.99, 440.0], [220.0, 277.18, 329.63], [246.94, 311.13, 369.99]], bar=2.4, music_gain=0.07, fx_duck=0.6)
fr = lambda nm, f: M.start(nm) + f * (M.end(nm) - M.start(nm))
M.bed(M.wind(), 0.01, 0, M.TOT)
def crowd(d):
    n = int(d * SR); x = M.lp(M.hp(M.rng.standard_normal(n).astype(np.float32), 6), 3) * 2.2
    return x * (0.75 + 0.25 * np.sin(np.arange(n) / SR * 0.7))
def hum(d, f=70):
    y = M.y(d); return (np.sin(2 * np.pi * f * y) * 0.5 + np.sin(2 * np.pi * f * 3.02 * y) * 0.2 + M.lp(M.noise[:len(y)], 20) * 2).astype(np.float32)
for nm in ("hook", "outro", "cta", "sub"): M.bed(crowd(M.end(nm) - M.start(nm) + 0.5), 0.05, M.start(nm), M.end(nm), fade=0.8)
for k in range(5): M.put(fr("hook", 0.15) + k * 0.6, M.clank(420, 0.5), 0.03)
M.bed(hum(M.end("hook") - M.start("hook")), 0.03, fr("hook", 0.1), M.end("hook"))
# construction
for nm in ("piles",):
    M.bed(M.lp(M.noise, 3) * (0.6 + 0.4 * (np.sin(np.arange(M.N) / SR * 2 * np.pi * 9) > 0)), 0.04, fr(nm, 0.1), M.end(nm))
    for k in range(10): M.put(fr(nm, 0.15) + k * 0.6, M.thud(70), 0.12)
for k in range(4): M.put(fr("pitch", 0.2 + 0.18 * k), M.pop(500 + 120 * k), 0.12)
for nm in ("bowl", "precast", "ring", "trusses", "panels", "lift"):
    for k in range(9): M.put(fr(nm, 0.1) + k * 0.55, M.clank(900 + 160 * (k % 4), 0.3), 0.035)
for k in range(5): M.put(fr("precast", 0.35) + k * 0.4, M.thud(90), 0.12)
for k in range(24): M.put(fr("seats", 0.05) + k * 0.16, M.clank(2200, 0.06), 0.02)
for k in range(12): M.put(fr("lift", 0.2) + k * 0.25, M.chalk(0.2), 0.05)
M.put(M.start("ask") + 0.1, M.ding(1046, 0.7), 0.04)
# moving roof
M.bed(hum(M.end("wheels") - M.start("wheels") + 0.5, 55), 0.04, fr("wheels", 0.2), M.end("wheels"))
for k in range(8): M.put(fr("wheels", 0.25) + k * 0.6, M.clank(300, 0.4), 0.04)
M.bed(hum(M.end("door") - M.start("motors") + 0.5, 62), 0.05, M.start("motors"), M.end("door"))
M.bed(hum(M.end("sync") - M.start("sync") + 0.5, 62), 0.04, M.start("sync"), M.end("sync"))
for k in range(3): M.put(fr("sync", 0.3) + k * 0.6, M.ding(1318, 0.4), 0.04)
M.bed(M.lp(M.noise, 2) * 1.5, 0.05, M.start("rain"), M.end("rain"))
M.put(fr("film", 0.15), M.ding(1568, 1.0), 0.05)
M.bed(M.lp(M.noise, 40) * 5 * (0.6 + 0.4 * np.sin(np.arange(M.N) / SR * 1.3)), 0.06, M.start("wind"), M.end("wind"))
M.put(fr("wind", 0.62), M.clank(250, 0.6), 0.12)
for w in (0, 2, 5, 8): M.put(M.at("outro", w), M.ding(1568, 0.6), 0.05)
M.pops([("hook", 5), ("site", 10), ("site", 12), ("precast", 7), ("ring", 9), ("trusses", 17), ("wheels", 6), ("motors", 7), ("door", 0), ("rain", 14), ("film", 8), ("cta", 8), ("cta", 17), ("cta", 25), ("sub", 0), ("sub", 2)])
M.render("mix.wav")
