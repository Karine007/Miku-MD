"""Dino battle sound: jungle birds, river water, footstep thuds, kid-friendly roars, splashes, score dings.   (cd <work>; AUDIO=... python3 mix.py)"""
import os, sys, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
sys.argv = ["x"]
import dinobattle as D
from mixer import Mix, SR
M = Mix(D.AUDIO, chords=[[220.0, 261.63, 329.63], [174.61, 220.0, 261.63], [196.0, 246.94, 293.66], [164.81, 196.0, 246.94]], bar=2.4, music_gain=0.07, fx_duck=0.6)
fr = lambda nm, f: M.start(nm) + f * (M.end(nm) - M.start(nm))
W = lambda nm, key: M.at(nm, D.widx(D.META[D.IDX[nm]]["words"], key))
def roar(d=1.4, f=70):
    t = M.y(d); env = np.minimum(1, t / 0.15) * np.exp(-np.maximum(0, t - 0.5) * 2.2)
    n = M.lp(M.rng.standard_normal(len(t)).astype(np.float32), 8)
    am = 0.6 + 0.4 * np.sin(2 * np.pi * (18 + 6 * np.sin(t * 3)) * t)
    tone = np.sin(2 * np.pi * (f + 15 * np.sin(t * 5)) * t) + 0.5 * np.sin(2 * np.pi * 2 * f * t)
    return ((n * 3 + tone * 0.5) * am * env).astype(np.float32)
def splash(d=0.8): return (M.hp(M.rng.standard_normal(int(d * SR)).astype(np.float32), 3) * np.exp(-M.y(d) * 5)).astype(np.float32)
river = M.lp(M.noise, 10) * 2.5
M.birds(0, M.TOT, dens=0.6, g=0.018)
for nm in ("snout", "water", "deep", "depends"): M.bed(river, 0.03, M.start(nm), M.end(nm))
M.put(fr("hook", 0.02), roar(1.6, 62), 0.09); M.put(fr("hook", 0.3), roar(1.4, 80), 0.07)
for k in range(10): M.put(fr("land", 0.05) + k * 0.6, M.thud(55, 0.4), 0.06)
for k in range(6): M.put(fr("dry", 0.05) + k * 0.55, M.thud(55, 0.4), 0.06)
M.put(fr("bite", 0.15), roar(1.3, 68), 0.08); M.put(W("bite", "crunch"), M.clank(500, 0.2), 0.05)
for k in range(3): M.put(fr("wow", 0.2) + k * 0.35, M.thud(140, 0.15), 0.05)
M.put(W("snout", "fish"), splash(0.6), 0.04)
for k in range(4): M.put(fr("water", 0.1) + k * 1.4, splash(0.9), 0.025)
M.put(W("meet", "roar"), roar(1.5, 64), 0.09); M.put(W("meet", "roar") + 0.8, roar(1.3, 85), 0.07)
M.put(W("dry", "win"), roar(1.2, 64), 0.07)
M.put(fr("deep", 0.5), splash(1.2), 0.07); M.put(W("deep", "wins") , roar(1.2, 85), 0.06)
for nm in ("r1", "r2", "r3", "r4"): M.put(M.start(nm) + 0.05, M.boom(1.2, 60), 0.05); M.put(M.start(nm) + 0.1, M.whoosh(0.6), 0.03)
for nm, key in (("size", "strong"), ("bite", "bone"), ("arms", "thumb"), ("land", "clumsy"), ("water", "champion")): M.put(W(nm, key) + 0.3, M.ding(1568, 0.8), 0.05)
for w in ("size", "bite", "claws", "land", "river"): M.put(W("outro", w), M.ding(1318, 0.5), 0.04)
cw = D.META[D.IDX["cta"]]["words"]
M.pops([("hook", D.widx(D.META[0]["words"], "t-rex")), ("hook", D.widx(D.META[0]["words"], "spinosaurus")), ("hook", D.widx(D.META[0]["words"], "who")),
        ("cta", D.widx(cw, "woolly") - 2), ("cta", D.widx(cw, "triceratops") - 2), ("cta", D.widx(cw, "tell")), ("sub", 0), ("sub", 2)])
M.render("mix.wav")
