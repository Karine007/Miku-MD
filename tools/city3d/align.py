"""Trim + align + check voice lines.
python3 align.py <episode_dir> <audio_dir> [idx,...]
 - trims leading/trailing silence of lineNN.wav (keeps 60 ms pads) and checks for clipped ends
 - word timings: faster-whisper word timestamps mapped onto the script words (difflib)
 - writes <audio_dir>/lines.json  {k: {dur, words:[[word,start,end],...]}}
 - prints a check: word match per line (small) and flags lines < 92% (re-check with base.en)"""
import os, sys, json, re, difflib, subprocess, numpy as np
from tts import load_lines
from faster_whisper import WhisperModel
SR = 16000
def load(path, sr=SR):
    a = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "1", "-ar", str(sr), "-"], capture_output=True).stdout
    return np.frombuffer(a, np.float32).copy()
def norm(w): return re.sub(r"[^a-z0-9']", "", w.lower().replace("’", "'"))
def trim(path):
    x = load(path, 24000); env = np.convolve(np.abs(x), np.ones(240) / 240, "same"); thr = max(0.004, env.max() * 0.02)
    idx = np.where(env > thr)[0]; a = max(0, idx[0] - 1440); b = min(len(x), idx[-1] + 2400)
    tail = env[max(0, idx[-1] - 240):idx[-1]].mean() / env.max()     # loud right at the end -> maybe clipped
    y = x[a:b]; fade = min(480, len(y) // 4); y[-fade:] *= np.linspace(1, 0, fade); y[:120] *= np.linspace(0, 1, 120)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", "24000", "-ac", "1", "-i", "-", "-c:a", "pcm_s16le", path], input=y.astype(np.float32).tobytes(), check=True)
    return len(y) / 24000, tail
if __name__ == "__main__" and len(sys.argv) > 3 and sys.argv[3] == "provisional":
    pass
elif __name__ == "__main__":
    ep, ad = sys.argv[1], sys.argv[2]; L = load_lines(ep)
    only = [int(x) for x in sys.argv[3].split(",")] if len(sys.argv) > 3 else range(len(L))
    jp = os.path.join(ad, "lines.json"); J = json.load(open(jp)) if os.path.exists(jp) else {}
    m = WhisperModel("small", device="cpu", compute_type="int8"); bad = []
    for k in only:
        v, text, nm = L[k]; p = os.path.join(ad, f"line{k:02d}.wav")
        dur, tail = trim(p); x = load(p)
        segs, _ = m.transcribe(x, language="en", word_timestamps=True, initial_prompt=None, beam_size=5)
        hw = [(w.word.strip(), w.start, w.end) for s in segs for w in s.words]
        sw = text.split(); A = [norm(w) for w in sw]; B = [norm(w[0]) for w in hw]
        sm = difflib.SequenceMatcher(None, A, B, autojunk=False); times = [None] * len(sw)
        for tag, i1, i2, j1, j2 in sm.get_opcodes():
            if tag == "equal":
                for d in range(i2 - i1): times[i1 + d] = (hw[j1 + d][1], hw[j1 + d][2])
            elif tag == "replace" and j2 > j1:
                t0, t1 = hw[j1][1], hw[j2 - 1][2]
                for d in range(i2 - i1): times[i1 + d] = (t0 + (t1 - t0) * d / (i2 - i1), t0 + (t1 - t0) * (d + 1) / (i2 - i1))
        # fill gaps by interpolation
        known = [i for i, t in enumerate(times) if t]
        for i in range(len(sw)):
            if times[i] is None:
                lo = max([j for j in known if j < i], default=None); hi = min([j for j in known if j > i], default=None)
                t0 = times[lo][1] if lo is not None else 0.05; t1 = times[hi][0] if hi is not None else dur - 0.05
                n = (hi if hi is not None else len(sw)) - (lo if lo is not None else -1)
                pos = i - (lo if lo is not None else -1)
                times[i] = (t0 + (t1 - t0) * (pos - 1) / n, t0 + (t1 - t0) * pos / n)
        J[str(k)] = {"dur": round(dur, 3), "words": [[w, round(t[0], 3), round(t[1], 3)] for w, t in zip(sw, times)]}
        score = sm.ratio()
        flag = "" if score >= 0.92 else "  <-- CHECK"
        if tail > 0.35: flag += "  <-- END MAY BE CLIPPED"
        if flag: bad.append(k)
        print(f"{k:2d} {nm:9s} {dur:5.2f}s {score*100:5.1f}%  heard: {' '.join(w[0] for w in hw)}{flag}", flush=True)
    json.dump(J, open(jp, "w"), indent=0)
    print("flagged:", bad)

def provisional(ep, ad):
    """estimated timings for lines that have no audio yet (scene work before voices exist)"""
    L = load_lines(ep); jp = os.path.join(ad, "lines.json"); J = json.load(open(jp)) if os.path.exists(jp) else {}
    for k, (v, text, nm) in enumerate(L):
        if str(k) in J and not J[str(k)].get("est"): continue
        ws = text.split(); t = 0.12; out = []
        for w in ws:
            d = 0.12 + 0.055 * len(w); out.append([w, round(t, 3), round(t + d, 3)]); t += d + (0.35 if w[-1] in ".,!?" else 0.04)
        J[str(k)] = {"dur": round(t + 0.1, 3), "words": out, "est": True}
    json.dump(J, open(jp, "w"), indent=0); print("provisional ok")

if __name__ == "__main__" and len(sys.argv) > 3 and sys.argv[3] == "provisional": provisional(sys.argv[1], sys.argv[2])
