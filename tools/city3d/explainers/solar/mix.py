"""Solar tower sound: desert wind, construction, mirror motors, heat hum, salt pumps, steam and turbine, night crickets, robot sprays.   (cd <work>; AUDIO=... python3 mix.py)"""
import os, sys, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
sys.argv = ["x"]
import solar as D
from mixer import Mix, SR
M = Mix(D.AUDIO, chords=[[293.66, 369.99, 440.0], [246.94, 311.13, 369.99], [196.0, 246.94, 293.66], [220.0, 277.18, 329.63]], bar=2.6, music_gain=0.075, fx_duck=0.6)
fr = lambda nm, f: M.start(nm) + f * (M.end(nm) - M.start(nm))
tt = np.arange(M.N) / SR
M.bed(M.wind(), 0.014, 0, M.TOT)
def hum(d, f=60):
    y = M.y(d); return (np.sin(2 * np.pi * f * y) * 0.5 + np.sin(2 * np.pi * f * 3.01 * y) * 0.2 + M.lp(M.noise[:len(y)], 20) * 2).astype(np.float32)
def crickets(a, b, g=0.008):
    for k in range(int((b - a) * 3)):
        t = a + k / 3 + M.rng.uniform(0, 0.2)
        for j in range(3): M.put(t + j * 0.06, M.chirp(4200, 0.04), g)
for k in range(10): M.put(fr("tower", 0.1) + k * 0.4, M.clank(700, 0.3), 0.03)
for k in range(12): M.put(fr("mirrors", 0.15) + k * 0.3, M.clank(1800, 0.12), 0.02)
for k in range(10): M.put(fr("track", 0.2) + k * 0.35, M.chirp(900 + 60 * (k % 3), 0.12), 0.015)
M.bed(hum(M.end("hot") - M.start("hot") + 0.5, 70), 0.03, M.start("hook"), M.end("hook"))
M.bed(hum(M.end("hot") - M.start("hot") + 0.5, 70), 0.035, M.start("hot"), M.end("hot"))
M.put(M.start("glass") + 0.1, M.ding(1568, 0.8), 0.05)
M.bed(hum(M.end("salt") - M.start("salt") + 0.5, 48), 0.025, M.start("salt"), M.end("loop"))
M.bed(M.hp(M.noise, 4) * 1.4, 0.03, fr("steam", 0.2), M.end("steam"))
M.bed(hum(M.end("steam") - M.start("steam") + 0.5, 110), 0.02, fr("steam", 0.4), M.end("loop"))
for nm in ("night", "shift"): crickets(M.start(nm), M.end(nm))
M.put(M.start("shift") + 0.1, M.ding(1046, 0.8), 0.05)
M.bed(M.hp(M.noise, 5) * 1.2, 0.02, fr("robots", 0.2), M.end("robots"))
M.put(fr("homes", 0.4), M.bell(660, 2.0), 0.04)
for w in ("sunny", "thousands", "tank"): M.put(M.at("outro", D.widx(D.META[D.IDX["outro"]]["words"], w)), M.ding(1568, 0.6), 0.05)
W = lambda nm, key: (nm, D.widx(D.META[D.IDX[nm]]["words"], key))
cw = D.META[D.IDX["cta"]]["words"]
M.pops([W("hook", "lava"), W("desert", "flat"), W("desert", "clear"), W("tower", "taller"), W("receiver", "black"), W("mirrors", "heliostats"), W("mirrors", "thousands"),
        W("hot", "hotter"), W("salt", "salt"), W("steam", "turbine"), W("loop", "cooler"), W("loop", "again"), W("night", "hours"), W("night", "night"),
        W("robots", "robots"), W("robots", "dust"), W("homes", "tens"), ("cta", D.widx(cw, "tower") - 2), ("cta", D.widx(cw, "airport") - 2), ("cta", D.widx(cw, "tell")), ("sub", 0), ("sub", 2)])
M.render("mix.wav")
