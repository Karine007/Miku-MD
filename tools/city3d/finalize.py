"""Concatenate clips/part*.mp4 + mix.wav -> out.mp4, then transcribe the result and report the word match vs the script.
run from the episode work dir:  python3 finalize.py <episode_dir> <out.mp4>"""
import os, sys, glob, subprocess, re, difflib, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tts import load_lines
ep, out = sys.argv[1], sys.argv[2]
parts = sorted(glob.glob("clips/part*.mp4")); open("list.txt", "w").write("".join(f"file '{p}'\n" for p in parts))
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", "list.txt", "-i", "mix.wav", "-map", "0:v", "-map", "1:a",
                "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], check=True)
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", out], capture_output=True, text=True).stdout)
print("video", out, round(dur, 1), "s", os.path.getsize(out) // 1024, "KB")
from faster_whisper import WhisperModel
a = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", out, "-f", "f32le", "-ac", "1", "-ar", "16000", "-"], capture_output=True).stdout, np.float32)
segs, _ = WhisperModel("small", device="cpu", compute_type="int8").transcribe(a, language="en")
heard = " ".join(s.text for s in segs)
def toks(s): return [w for w in re.sub(r"[^a-z0-9' ]", " ", s.lower().replace("-", " ")).split() if w]
A = toks(" ".join(t for _, t, _ in load_lines(ep))); B = toks(heard)
sm = difflib.SequenceMatcher(None, A, B, autojunk=False); print(f"word match: {sm.ratio() * 100:.1f}%")
for tag, i1, i2, j1, j2 in sm.get_opcodes():
    if tag != "equal": print(f"   {tag} {' '.join(A[i1:i2])} -> {' '.join(B[j1:j2])}")
