"""Cruise ship sound: factory hall welding, crane clanks, flooding dock, propeller hum, thruster wash, sea and gulls, ship horn.   (cd <work>; AUDIO=... python3 mix.py)"""
import os, sys, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
sys.argv = ["x"]
import cruise as D
from mixer import Mix, SR
M = Mix(D.AUDIO, chords=[[293.66, 369.99, 440.0], [246.94, 293.66, 369.99], [196.0, 246.94, 293.66], [220.0, 277.18, 329.63]], bar=2.6, music_gain=0.075, fx_duck=0.6)
fr = lambda nm, f: M.start(nm) + f * (M.end(nm) - M.start(nm))
tt = np.arange(M.N) / SR
surf = (M.lp(M.noise, 6) * (0.6 + 0.4 * np.sin(tt * 2 * np.pi * 0.12))).astype(np.float32)
for nm in ("hook", "park", "city", "outro"): M.bed(surf * 2.0, 0.02, M.start(nm), M.end(nm))
M.bed(surf * 2.0, 0.02, M.start("cta"), M.TOT)
def gulls(a, b, g=0.012):
    for k in range(int((b - a) / 2.2)):
        t = a + k * 2.2 + M.rng.uniform(0, 0.8); M.put(t, M.chirp(2200, 0.18), g); M.put(t + 0.22, M.chirp(1900, 0.22), g * 0.8)
for nm in ("hook", "park", "city", "outro"): gulls(M.start(nm), M.end(nm))
horn = lambda d: M.bell(98, d)
M.put(fr("hook", 0.05), horn(2.0), 0.08); M.put(fr("hook", 0.05), M.bell(147, 2.0), 0.04)
M.bed(M.hp(M.noise, 2) * 0.8, 0.012, M.start("blocks"), M.end("fitted"))             # factory hall buzz
for k in range(14): M.put(fr("blocks", 0.05) + k * 0.5, M.clank(1500 + 200 * (k % 3), 0.12), 0.02)
for k in range(8): M.put(fr("fitted", 0.1) + k * 0.6, M.clank(700, 0.25), 0.025)
for k in range(6): M.put(fr("crane", 0.1) + k * 0.9, M.clank(400, 0.5), 0.04); M.put(fr("crane", 0.15) + k * 0.9, M.thud(80, 0.4), 0.05)
for k in range(10): M.put(fr("crane", 0.3) + k * 0.35, M.clank(2400, 0.08), 0.015)
for k in range(5): M.put(fr("hull", 0.1) + k * 0.8, M.thud(110, 0.4), 0.05)
M.put(fr("hull", 0.75), M.ding(1318, 0.6), 0.05)
M.put(fr("float", 0.6), M.whoosh(1.0), 0.04)
M.bed(M.lp(M.noise, 40) * 3, 0.03, M.start("engines"), M.end("engines"))           # propeller hum
M.bed(M.lp(M.noise, 18) * 3, 0.05, fr("thrusters", 0.1), M.end("park"))            # thruster wash
M.put(M.start("park") + 0.1, M.ding(1568, 0.8), 0.05)
for k in range(10): M.put(fr("cabins", 0.1) + k * 0.45, M.thud(160, 0.25), 0.03)
for k in range(6): M.put(fr("fun", 0.15) + k * 0.4, M.whoosh(0.3), 0.015)
M.put(fr("fins", 0.4), M.whoosh(0.8), 0.03)
for k in range(8): M.put(fr("lifeboats", 0.1) + k * 0.4, M.clank(1100, 0.15), 0.025)
M.bed(M.lp(M.noise, 14) * 3, 0.06, M.start("flood"), fr("flood", 0.8))            # dock flooding
M.put(fr("flood", 0.85), M.ding(1568, 0.8), 0.05)
M.put(M.start("city") + 0.1, horn(1.6), 0.07); M.put(M.start("city") + 0.1, M.bell(147, 1.6), 0.035)
for w in ("steel", "double", "propellers"): M.put(M.at("outro", D.widx(D.META[D.IDX["outro"]]["words"], w)), M.ding(1568, 0.6), 0.05)
W = lambda nm, key: (nm, D.widx(D.META[D.IDX[nm]]["words"], key))
cw = D.META[D.IDX["cta"]]["words"]
M.pops([W("hook", "three"), W("hook", "slides"), W("blocks", "house"), W("fitted", "pipes"), W("fitted", "wires"), W("fitted", "walls"), W("crane", "cranes"),
        W("crane", "welders"), W("hull", "double"), W("float", "pushes"), W("engines", "electricity"), W("engines", "spin"), W("thrusters", "sideways"),
        W("cabins", "eighteen"), W("cabins", "ready"), W("fun", "pools"), W("fun", "slides"), W("fun", "park"), W("lifeboats", "enough"),
        ("cta", D.widx(cw, "airport") - 2), ("cta", D.widx(cw, "launch") - 2), ("cta", D.widx(cw, "tell")), ("sub", 0), ("sub", 2)])
M.render("mix.wav")
