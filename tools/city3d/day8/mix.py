import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE))
sys.argv = ["x"]
import day8 as D
from mixer import Mix
M = Mix(D.AUDIO, chords=[[220.0, 261.63, 329.63], [174.61, 220.0, 261.63], [196.0, 246.94, 293.66], [164.81, 207.65, 246.94]], bar=2.7, music_gain=0.06, fx_duck=0.5)
fr = lambda nm, f: M.start(nm) + f * (M.end(nm) - M.start(nm))
M.bed(M.wind(), 0.03, 0, M.TOT)
M.birds(M.start("prev1"), M.start("need"), 0.8); M.birds(M.start("idea"), M.start("winter"), 0.6); M.birds(M.start("end2"), M.TOT, 0.6)
M.kids(M.start("prev2"), M.end("prev3"), 0.012)
for k in range(10): M.put(fr("carve", 0.15) + k * 0.4, M.clank(2400 + 150 * (k % 3), 0.12), 0.04)          # chisel taps
# night in the market hall: rats, rain
for k in range(14): M.put(fr("rats", 0.1) + k * 0.28, M.chirp(4200 + 300 * (k % 3), 0.07), 0.025)
M.bed(M.hp(M.noise, 5) * 1.2, 0.05, fr("rats", 0.55), M.end("sad"))
for k in range(6): M.put(fr("sad", 0.0) + k * 0.25, M.chirp(4500, 0.07), 0.02)
M.put(M.at("math", 8), M.pop(700), 0.15)
for k in range(4): M.put(M.at("math", 15) + 0.15 * k, M.thud(60, 0.5), 0.12)
# building
for k in range(12): M.put(fr("legs", 0.2) + k * (M.end("legs") - M.start("legs")) * 0.6 / 12, M.thud(90 + 10 * (k % 3), 0.35), 0.09)
for k in range(12): M.put(fr("caps", 0.12) + k * 0.12, M.thud(130, 0.3), 0.06)
for k in range(10): M.put(fr("beams", 0.05) + k * 0.4, M.thud(150, 0.3), 0.08)
for k in range(12): M.put(fr("walls", 0.05) + k * 0.35, M.clank(1100 + 80 * (k % 3), 0.25), 0.04)
for k in range(6): M.put(fr("vents", 0.12) + k * 0.3, M.clank(1500, 0.15), 0.03)
for k in range(10): M.put(fr("roof", 0.05) + k * 0.3, M.clank(1800 + 100 * (k % 2), 0.12), 0.035)
M.put(fr("door", 0.1), M.thud(80, 0.6), 0.12); M.put(fr("door", 0.55), M.clank(500, 0.4), 0.08); M.put(fr("door", 0.75), M.thud(120, 0.3), 0.1)
for k in range(4): M.put(fr("steps", 0.06) + k * 0.15, M.thud(110, 0.3), 0.08)
for k in range(6): M.put(fr("bins", 0.06) + k * 0.4, M.thud(170, 0.25), 0.06)
# harvest + carrying
M.kids(M.start("ch4"), M.end("carry"), 0.015)
for k in range(16): M.put(fr("harvest", 0.3) + k * 0.3, M.thud(200 + 40 * (k % 2), 0.15), 0.05)
M.bed(M.hp(M.noise, 3) * 0.8, 0.025, fr("carry", 0.2), fr("carry", 0.95))
M.put(M.start("full") + 0.3, M.ding(1318), 0.08)
M.put(M.start("cat") + 0.2, M.chirp(900, 0.35), 0.05); M.put(M.start("cat") + 0.6, M.chirp(780, 0.4), 0.04)
M.bed(M.lp(M.noise, 20) * 2.5, 0.05, M.start("winter"), M.end("safe"))
M.put(M.at("safe", 1), M.ding(1568), 0.08); M.put(M.at("safe", 3), M.ding(1760), 0.08)
M.kids(M.start("end2"), M.end("end2"), 0.02); M.kids(M.start("grow"), M.end("grow"), 0.012); M.kids(M.start("sub"), M.end("sub"), 0.015)
for k in range(3): M.put(fr("plows", 0.25) + k * 0.12, M.thud(220, 0.12), 0.1)
M.put(fr("plows", 0.3), M.clank(700, 0.3), 0.08)
# pops / hits
M.put(M.at("join1", 6), M.pop(1000), 0.15)
for k in range(4): M.put(M.at("join1", 18) + 0.4 + k * 0.4, M.pop(1600), 0.08)
M.put(M.at("share", 10), M.pop(1000), 0.2); M.put(M.at("join0", 2), M.ding(1046), 0.08)
M.put(M.at("sub", 3), M.pop(900), 0.2); M.put(M.at("sub", 4), M.pop(1200), 0.2)
M.put(M.start("end2"), M.ding(1318), 0.1)
for nm in ("ch1", "ch2", "ch3", "ch4", "title"): M.put(M.start(nm) + 0.05, M.boom(1.6, 55), 0.2); M.put(M.start(nm) + 0.1, M.whoosh(0.8), 0.15)
M.render("mix.wav")
