"""Seawater-to-drinking-water explainer sound: surf, gulls, bubbles, pumps hum, flowing water.   (cd <work>; AUDIO=... python3 mix.py)"""
import os, sys, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
sys.argv = ["x"]
import water as D
from mixer import Mix, SR
M = Mix(D.AUDIO, chords=[[261.63, 329.63, 392.0], [293.66, 349.23, 440.0], [220.0, 261.63, 329.63], [246.94, 293.66, 392.0]], bar=2.4, music_gain=0.07, fx_duck=0.6)
fr = lambda nm, f: M.start(nm) + f * (M.end(nm) - M.start(nm))
tt = np.arange(M.N) / SR
M.bed(M.lp(M.noise, 6) * 1.6 * (0.6 + 0.4 * np.sin(tt * 2 * np.pi * 0.12)), 0.022, 0, M.TOT)
M.birds(0, M.end("why"), dens=0.6, g=0.014); M.birds(M.start("big"), M.TOT, dens=0.5, g=0.012)
def hum(d, f=60):
    y = M.y(d); return (np.sin(2 * np.pi * f * y) * 0.5 + np.sin(2 * np.pi * f * 3.01 * y) * 0.2 + M.lp(M.noise[:len(y)], 20) * 2).astype(np.float32)
for nm in ("intake", "brine"):                      # underwater: muffled rumble + bubbles
    M.bed(M.lp(M.noise, 2) * 2.2, 0.03, M.start(nm), M.end(nm))
    for k in range(14): M.put(fr(nm, 0.05) + k * 0.33, M.pop(300 + 60 * (k % 5), 0.1), 0.05)
for k in range(8): M.put(fr("screens", 0.15) + k * 0.5, M.clank(1300, 0.2), 0.02)
M.bed(M.lp(M.noise, 3) * 1.6, 0.03, M.start("filters"), M.end("filters"))
for nm in ("pumps", "membrane", "strainer", "tubes", "energy"):
    M.bed(hum(M.end(nm) - M.start(nm) + 0.5, 58 if nm == "pumps" else 62), 0.035 if nm == "pumps" else 0.022, M.start(nm), M.end(nm))
for k in range(4): M.put(fr("pumps", 0.2) + k * 0.4, M.clank(400, 0.4), 0.04)
for k in range(10): M.put(fr("energy", 0.2) + k * 0.15, M.chirp(1800, 0.05), 0.012)
for k in range(8): M.put(fr("minerals", 0.3) + k * 0.12, M.pop(2400, 0.05), 0.03)
M.put(fr("test", 0.5), M.ding(1568, 0.8), 0.05)
M.bed(M.lp(M.noise, 3) * 1.4, 0.025, M.start("big"), M.end("big"))
M.put(M.start("strainer") + 0.1, M.ding(1046, 0.7), 0.04); M.put(M.start("drink") + 0.1, M.ding(1318, 0.7), 0.04)
for w in ("long", "powerful", "super"): M.put(M.at("outro", D.widx(D.META[D.IDX["outro"]]["words"], w)), M.ding(1568, 0.6), 0.05)
W = lambda nm, key: (nm, D.widx(D.META[D.IDX[nm]]["words"], key))
cw = D.META[D.IDX["cta"]]["words"]
M.pops([W("hook", "ocean"), W("hook", "machine"), W("why", "loses"), W("intake", "cap"), W("screens", "seaweed"), W("filters", "fine"), W("pumps", "thirty"),
        W("brine", "brine"), W("brine", "spread"), W("minerals", "minerals"), W("big", "millions"),
        ("cta", D.widx(cw, "giant") - 2), ("cta", D.widx(cw, "hotel") - 2), ("cta", D.widx(cw, "tell")), ("sub", 0), ("sub", 2)])
M.render("mix.wav")
