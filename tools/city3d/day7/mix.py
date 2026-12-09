import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE))
sys.argv = ["x"]
import day7 as D
from mixer import Mix
M = Mix(D.AUDIO, chords=[[196.0, 246.94, 293.66], [220.0, 261.63, 329.63], [174.61, 220.0, 261.63], [261.63, 329.63, 392.0]], bar=2.7, music_gain=0.06, fx_duck=0.5)
fr = lambda nm, f: M.start(nm) + f * (M.end(nm) - M.start(nm))
M.bed(M.wind(), 0.03, 0, M.TOT)
M.birds(M.start("prev1"), M.start("idea"), 0.8); M.birds(M.start("ch1"), M.start("ch2"), 0.8); M.birds(M.start("share"), M.start("rats"), 0.6)
# river
M.bed(M.lp(M.noise, 3) * 1.4, 0.05, M.start("need"), M.end("tummy"))
M.kids(M.start("need"), M.end("sick"), 0.015)
# underground: soft low rumble + digging
M.bed(M.lp(M.noise, 30) * 2.5, 0.03, M.start("idea"), M.end("gravel"))
for nm, n in (("dig", 14), ("lining", 10), ("deeper", 10), ("dry", 9)):
    for k in range(n): M.put(fr(nm, 0.06) + k * (M.end(nm) - M.start(nm)) * 0.85 / n, M.thud(110 + 20 * (k % 3), 0.25), 0.1)
for k in range(8): M.put(fr("cave", 0.2) + k * 0.06, M.thud(70, 0.4), 0.12)
for k in range(10): M.put(fr("cave", 0.6) + k * 0.25, M.clank(900 + 60 * (k % 3), 0.2), 0.04)
for k in range(14): M.put(fr("seep", 0.15) + k * 0.28, M.ding(2600 + 200 * (k % 4), 0.25), 0.02)
for k in range(12): M.put(fr("dry", 0.3) + k * 0.33, M.ding(2400 + 150 * (k % 5), 0.25), 0.015)
for k in range(10): M.put(fr("gravel", 0.3) + k * 0.08, M.clank(3000, 0.06), 0.03)
# building the top
for nm in ("wall", "apron"):
    for k in range(12): M.put(fr(nm, 0.08) + k * 0.32, M.clank(1100 + 80 * (k % 3), 0.25), 0.04)
for k in range(8): M.put(fr("roof", 0.1) + k * 0.25, M.thud(140), 0.08)
for k in range(6): M.put(fr("crank", 0.6) + k * 0.35, M.clank(420, 0.3), 0.05)
for k in range(10): M.put(fr("turn", 0.3) + k * 0.33, M.clank(400 + 30 * (k % 2), 0.3), 0.05)
M.bed(M.hp(M.noise, 6) * 0.8, 0.03, fr("clear", 0.0), fr("clear", 0.5))
M.kids(M.start("ch4"), M.end("drink"), 0.02); M.kids(M.start("later"), M.end("end2"), 0.02); M.kids(M.start("sub"), M.end("sub"), 0.015)
M.kids(M.start("grow"), M.end("grow"), 0.012)
M.bed(M.lp(M.noise, 20) * 2.5, 0.05, fr("rats", 0.5), M.end("rats"))
for k in range(6): M.put(fr("rats", 0.15) + k * 0.22, M.chirp(4200, 0.08), 0.03)
# pops / hits
M.pops([("spot", 6), ("clue", 13), ("dig", 12), ("lining", 13), ("wall", 6), ("apron", 4), ("roof", 2), ("crank", 6)])
M.put(M.at("sick", 5), M.pop(700), 0.15)
M.put(M.at("join1", 8), M.pop(1000), 0.15)
for k in range(4): M.put(M.at("join1", 21) + 0.4 + k * 0.4, M.pop(1600), 0.08)
M.put(M.at("share", 8), M.pop(1000), 0.2); M.put(M.at("join0", 2), M.ding(1046), 0.08)
M.put(M.at("sub", 3), M.pop(900), 0.2); M.put(M.at("sub", 4), M.pop(1200), 0.2)
M.put(M.start("end2"), M.ding(1318), 0.1); M.put(M.start("drink") + 0.2, M.ding(1568), 0.1); M.put(M.start("later") + 1.0, M.ding(1568), 0.08)
for nm in ("ch1", "ch2", "ch3", "ch4", "title"): M.put(M.start(nm) + 0.05, M.boom(1.6, 55), 0.2); M.put(M.start(nm) + 0.1, M.whoosh(0.8), 0.15)
M.render("mix.wav")
