"""Giant telescope explainer sound: desert wind, trucks, furnace roar, polishing, vacuum hum, dome motors, night crickets.   (cd <work>; AUDIO=... python3 mix.py)"""
import os, sys, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
sys.argv = ["x"]
import telescope as D
from mixer import Mix, SR
M = Mix(D.AUDIO, chords=[[220.0, 277.18, 329.63], [196.0, 246.94, 293.66], [174.61, 220.0, 261.63], [196.0, 246.94, 329.63]], bar=2.6, music_gain=0.075, fx_duck=0.6)
fr = lambda nm, f: M.start(nm) + f * (M.end(nm) - M.start(nm))
tt = np.arange(M.N) / SR
M.bed(M.wind(), 0.012, 0, M.TOT)
def hum(d, f=60):
    y = M.y(d); return (np.sin(2 * np.pi * f * y) * 0.5 + np.sin(2 * np.pi * f * 3.01 * y) * 0.2 + M.lp(M.noise[:len(y)], 20) * 2).astype(np.float32)
def crickets(a, b, g=0.008):
    for k in range(int((b - a) * 3)):
        t = a + k / 3 + M.rng.uniform(0, 0.2)
        for j in range(3): M.put(t + j * 0.06, M.chirp(4200, 0.04), g)
for nm in ("hook", "laser", "adaptive", "wiggle", "galaxies", "outro"): crickets(M.start(nm), M.end(nm))
M.bed(hum(M.end("road") - M.start("road") + 0.5, 42), 0.025, M.start("road"), M.end("road"))
M.bed(M.lp(M.noise, 4) * 2.5, 0.04, M.start("cast"), M.end("cast"))                   # furnace roar
M.bed(hum(M.end("cast") - M.start("cast") + 0.5, 50), 0.02, M.start("cast"), M.end("cast"))
M.bed(M.lp(M.noise, 3) * 1.2, 0.012, M.start("cool"), M.end("cool"))
M.bed(M.hp(M.noise, 6) * (0.6 + 0.4 * np.sin(tt * 2 * np.pi * 0.9)), 0.02, M.start("polish"), M.end("polish"))
for k in range(6): M.put(fr("polish", 0.3) + k * 0.4, M.chirp(3000, 0.06), 0.015)
M.put(fr("coat", 0.05), M.thud(70, 0.6), 0.1); M.bed(hum(M.end("coat") - M.start("coat") + 0.5, 120), 0.015, fr("coat", 0.4), M.end("coat"))
M.put(M.start("shiny") + 0.1, M.ding(1568, 1.0), 0.05)
for k in range(8): M.put(fr("segments", 0.25) + k * 0.4, M.clank(1500, 0.25), 0.025)
M.bed(hum(M.end("mount") - M.start("mount") + 0.5, 55), 0.03, M.start("mount"), M.end("mount"))
M.bed(hum(M.end("dome") - M.start("dome") + 0.5, 48), 0.03, fr("dome", 0.5), M.end("dome"))
M.put(fr("dome", 0.5), M.clank(260, 0.8), 0.06)
M.bed(M.lp(M.noise, 30) * 3, 0.02, M.start("chill"), M.end("chill"))
M.put(fr("laser", 0.25), M.whoosh(1.0), 0.05)
for k in range(12): M.put(fr("adaptive", 0.2) + k * 0.12, M.chirp(2600 + 200 * (k % 3), 0.04), 0.012)
M.put(M.start("wiggle") + 0.1, M.ding(1046, 0.7), 0.04)
M.put(fr("galaxies", 0.3), M.bell(660, 3.0), 0.04)
for w in ("dark", "perfect", "spinning"): M.put(M.at("outro", D.widx(D.META[D.IDX["outro"]]["words"], w)), M.ding(1568, 0.6), 0.05)
W = lambda nm, key: (nm, D.widx(D.META[D.IDX[nm]]["words"], key))
cw = D.META[D.IDX["cta"]]["words"]
M.pops([W("hook", "house"), W("hook", "thousand"), W("mountain", "clouds"), W("mountain", "desert"), W("road", "slowly"), W("cast", "spinning"), W("coat", "aluminum"),
        W("mount", "oil"), W("dome", "slit"), W("chill", "cooled"), W("laser", "laser"), W("galaxies", "billions"),
        ("cta", D.widx(cw, "giant") - 2), ("cta", D.widx(cw, "base") - 2), ("cta", D.widx(cw, "tell")), ("sub", 0), ("sub", 2)])
M.render("mix.wav")
