"""Whole script in ONE Gemini request (two-speaker mode: Narrator=Charon, Kid=Zephyr), then split into lineNN.wav.
   python3 tts_one.py <episode_dir> <out_audio_dir>            -> 1 request per video (free tier = 10 requests/day)
   The raw take is kept as _full.wav and reused if it exists (re-running never spends another request)."""
import os, sys, json, base64, time, subprocess, urllib.request, re, difflib
import numpy as np
from tts import load_lines
MODEL = "gemini-2.5-flash-preview-tts"
SPK = {"N": "Narrator", "J": "Narrator", "M": "Kid"}
VOICE = {"Narrator": "Charon", "Kid": "Zephyr"}
DIRECTION = ("Read this kids' engineering documentary. The Narrator sounds warm, relaxed and natural, like a friendly teacher "
             "telling a fascinating story: clear, not rushed, real human pauses, never robotic or overly dramatic. "
             "The Kid is an excited, curious little girl about eight years old. Leave a short natural pause between lines.")
def request(text, out):
    body = {"contents": [{"parts": [{"text": text}]}],
            "generationConfig": {"responseModalities": ["AUDIO"], "speechConfig": {"multiSpeakerVoiceConfig": {"speakerVoiceConfigs": [
                {"speaker": s, "voiceConfig": {"prebuiltVoiceConfig": {"voiceName": v}}} for s, v in VOICE.items()]}}}}
    for attempt in range(3):                       # retry only on transient errors; a 429 stops at once (no wasted calls)
        try:
            r = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent",
                                       data=json.dumps(body).encode(), headers={"Content-Type": "application/json", "x-goog-api-key": os.environ["GEMINI_API_KEY"]})
            d = json.load(urllib.request.urlopen(r, timeout=300))
            pcm = base64.b64decode(d["candidates"][0]["content"]["parts"][0]["inlineData"]["data"])
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", "24000", "-ac", "1", "-i", "-", out], input=pcm, check=True); return
        except urllib.error.HTTPError as e:
            msg = e.read().decode()[:300]
            if e.code == 429: raise SystemExit("quota reached (429): " + msg)
            print("retry", attempt, e.code, msg, flush=True); time.sleep(10 * (attempt + 1))
        except Exception as e:
            print("retry", attempt, str(e)[:200], flush=True); time.sleep(10 * (attempt + 1))
    raise SystemExit("TTS failed")
def norm_(w): return re.sub(r"[^a-z0-9']", "", w.lower())
def split(full, L, out, idxs):
    from faster_whisper import WhisperModel
    m = WhisperModel("small", device="cpu", compute_type="int8")
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", full, "-f", "f32le", "-ac", "1", "-ar", "24000", "-"], capture_output=True).stdout, np.float32).copy()
    a16 = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", full, "-f", "f32le", "-ac", "1", "-ar", "16000", "-"], capture_output=True).stdout, np.float32)
    segs, _ = m.transcribe(a16, language="en", word_timestamps=True, beam_size=5)
    hw = [(w.word.strip(), w.start, w.end) for s in segs for w in s.words]
    sw, owner = [], []
    for k in idxs:
        for w in L[k][1].split(): sw.append(norm_(w)); owner.append(k)
    sm = difflib.SequenceMatcher(None, sw, [norm_(w[0]) for w in hw], autojunk=False); first, last = {}, {}
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag != "equal": continue
        for d in range(i2 - i1):
            k = owner[i1 + d]; first[k] = min(first.get(k, 1e9), hw[j1 + d][1]); last[k] = max(last.get(k, -1), hw[j1 + d][2])
    miss = [k for k in idxs if k not in first]
    if miss: print("WARNING lines not found in take:", miss)
    env = np.convolve(np.abs(x), np.ones(480) / 480, "same"); cuts = [0]
    for a_, b_ in zip(idxs, idxs[1:]):
        lo, hi = int(last.get(a_, 0) * 24000), int(first.get(b_, len(x) / 24000) * 24000)
        if hi <= lo: hi = lo + 2400
        cuts.append(lo + int(np.argmin(env[lo:hi])))
    cuts.append(len(x))
    for n_, k in enumerate(idxs):
        seg = x[cuts[n_]:cuts[n_ + 1]]
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", "24000", "-ac", "1", "-i", "-", "-c:a", "pcm_s16le", os.path.join(out, f"line{k:02d}.wav")], input=seg.tobytes(), check=True)
        print("split", k, L[k][2], round(len(seg) / 24000, 2), "s", flush=True)
if __name__ == "__main__":
    ep, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True); L = load_lines(ep)
    idxs = [int(v) for v in sys.argv[3].split(",")] if len(sys.argv) > 3 else list(range(len(L)))
    full = os.path.join(out, "_full.wav" if len(sys.argv) <= 3 else f"_part_{idxs[0]:02d}.wav")
    if not os.path.exists(full):
        text = DIRECTION + "\n\n" + "\n".join(f"{SPK[L[k][0]]}: {L[k][1]}" for k in idxs)
        request(text, full); print("recorded (1 request)", flush=True)
    split(full, L, out, idxs)
