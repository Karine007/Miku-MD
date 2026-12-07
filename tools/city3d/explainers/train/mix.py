"""Train explainer sound: rail hum + pass-by whooshes + sparks + boom + quake rumble.   (cd <work>; AUDIO=... python3 mix.py)"""
import os, sys, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
sys.argv = ["x"]
import train as D
from mixer import Mix, SR
M = Mix(D.AUDIO, chords=[[293.66, 369.99, 440.0], [246.94, 293.66, 369.99], [196.0, 246.94, 293.66], [220.0, 277.18, 329.63]], bar=2.4, music_gain=0.07, fx_duck=0.6)
fr = lambda nm, f: M.start(nm) + f * (M.end(nm) - M.start(nm))
M.bed(M.wind(), 0.01, 0, M.TOT)
def hum(d, f=95):
    y = M.y(d); return (np.sin(2 * np.pi * f * y) * 0.5 + np.sin(2 * np.pi * f * 2.01 * y) * 0.3 + M.lp(M.noise[:len(y)], 12) * 3).astype(np.float32)
def passby(d=2.4):
    y = M.y(d); env = np.exp(-((y - d / 2) / (d / 5)) ** 2)
    return (M.lp(M.rng.standard_normal(len(y)).astype(np.float32), 5) * 4 * env + np.sin(2 * np.pi * 110 * y * (1.08 - 0.16 * y / d)) * env * 0.4).astype(np.float32)
def zap(d=0.25):
    y = M.y(d); return (M.hp(M.rng.standard_normal(len(y)).astype(np.float32), 3) * (np.sin(2 * np.pi * 60 * y) > 0) * np.exp(-y / 0.08)).astype(np.float32)
# train running in these lines: rolling hum bed
for nm in ("hook", "straight", "viaduct", "tunnel", "panto", "motors", "beak", "brake", "quake", "outro"):
    M.bed(hum(M.end(nm) - M.start(nm) + 0.5), 0.022 if nm in ("hook", "panto", "beak") else 0.012, M.start(nm), M.end(nm), fade=0.4)
M.put(fr("hook", 0.22), passby(3.0), 0.25)
M.put(fr("gravel", 0.1), passby(3.2), 0.18)
for k in range(30): M.put(fr("gravel", 0.25) + k * 0.06 + 0.02 * np.sin(k), M.clank(3200 + 400 * (k % 3), 0.06), 0.015)
M.put(fr("tunnel", 0.45), M.whoosh(1.2), 0.25)
for k in range(6): M.put(fr("slab", 0.45) + k * 0.12, M.thud(70), 0.12)
M.bed(M.hp(M.noise, 2) * 0.8, 0.05, fr("weld", 0.15), fr("weld", 0.5), fade=0.1)
M.put(M.end("weld") - 1.3, passby(2.6), 0.15)
M.put(fr("bank", 0.4), M.whoosh(1.0), 0.15)
M.bed(M.hp(M.noise, 2) * 0.3 * (np.sin(np.arange(M.N) / SR * 2 * np.pi * 50) > 0.6), 0.04, M.start("wires"), M.end("wires") - 0.6)
for k in range(9): M.put(fr("panto", 0.2) + k * 0.47, zap(), 0.07)
for k in range(3): M.put(fr("motors", 0.35) + k * 0.25, M.pop(700 + 150 * k), 0.15)
M.put(fr("wheels", 0.5), M.whoosh(0.6), 0.15)
M.put(fr("boom", 0.6), M.whoosh(1.0), 0.2); M.put(fr("boom", 0.74), M.boom(1.8, 48), 0.55)
M.put(M.start("beak") - 0.7, M.whoosh(0.6), 0.12); M.put(M.end("beak") - 0.2, M.ding(1568, 0.8), 0.06)
M.put(fr("bird", 0.12), M.whoosh(0.6), 0.04); M.put(fr("bird", 0.38), M.pop(400), 0.08)
for k in range(5): M.put(fr("brake", 0.4) + k * 0.3, M.ding(1046 + 200 * k, 0.5), 0.04)
M.bed(M.hp(M.lp(M.noise, 120), 2000) * 9, 0.07, fr("quake", 0.3), fr("quake", 0.3) + 3.4, fade=0.6)
for k in range(3): M.put(fr("quake", 0.33) + k * 0.5, M.ding(880, 0.4), 0.035)
for w in (0, 2, 4, 7): M.put(M.at("outro", w), M.ding(1568, 0.6), 0.05)
M.pops([("straight", 6), ("viaduct", 13), ("tunnel", 8), ("gravel", 9), ("weld", 9), ("wires", 6), ("panto", 5), ("brake", 6), ("cta", 7), ("cta", 15), ("cta", 18), ("sub", 0), ("sub", 2)])
M.render("mix.wav")
