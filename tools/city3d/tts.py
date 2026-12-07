"""Gemini TTS: python3 tts.py <episode_dir> <out_audio_dir> [only_idx,...]  -> lineNN.wav (24 kHz mono)"""
import os, sys, json, base64, time, subprocess, urllib.request, importlib.util
VOICES = {"N": "Charon", "J": "Charon", "M": "Zephyr"}
STYLE = {"N": "Narrate warmly and clearly, like a documentary storyteller for kids", "J": "Say this like an excited, friendly YouTube host",
         "M": "Say this like an excited little girl, about eight years old"}
def load_lines(ep):
    sp = importlib.util.spec_from_file_location("script", os.path.join(ep, "script.py")); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m.LINES
def say(text, voice, style, out):
    body = {"contents": [{"parts": [{"text": f"{style}: {text}"}]}],
            "generationConfig": {"responseModalities": ["AUDIO"], "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice}}}}}
    for attempt in range(6):
        try:
            r = urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-preview-tts:generateContent",
                                       data=json.dumps(body).encode(), headers={"Content-Type": "application/json", "x-goog-api-key": os.environ["GEMINI_API_KEY"]})
            d = json.load(urllib.request.urlopen(r, timeout=180))
            pcm = base64.b64decode(d["candidates"][0]["content"]["parts"][0]["inlineData"]["data"])
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", "24000", "-ac", "1", "-i", "-", out], input=pcm, check=True); return
        except Exception as e:
            print("retry", attempt, str(e)[:120], flush=True); time.sleep(8 * (attempt + 1))
    raise SystemExit("TTS failed: " + text)
if __name__ == "__main__" and sys.argv[1] != "batch":
    ep, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
    L = load_lines(ep); only = [int(x) for x in sys.argv[3].split(",")] if len(sys.argv) > 3 else range(len(L))
    for k in only:
        v, t, nm = L[k]; say(t, VOICES[v], STYLE[v], os.path.join(out, f"line{k:02d}.wav")); print("ok", k, nm, flush=True)

# ------------------------------------------------------------------ batch mode (free tier = 10 requests/day: record many lines per request)
def batch(ep, out, idxs, max_per=9):
    """python3 tts.py batch <ep> <out> i,j,k...  - groups lines by voice, records each group in ONE request,
    then splits the audio back into lineNN.wav using whisper word timestamps + the quietest point between lines."""
    import numpy as np, re, difflib
    from faster_whisper import WhisperModel
    L = load_lines(ep); m = WhisperModel("small", device="cpu", compute_type="int8")
    groups = {}
    for k in idxs: groups.setdefault(L[k][0], []).append(k)
    def norm_(w): return re.sub(r"[^a-z0-9']", "", w.lower())
    for vo, ks in groups.items():
        for g0 in range(0, len(ks), max_per):
            ks_ = ks[g0:g0 + max_per]; tmp = os.path.join(out, f"_batch_{vo}_{ks_[0]:02d}.wav")
            if not os.path.exists(tmp):
                txt = "\n\n".join(L[k][1] for k in ks_)
                say(txt, VOICES[vo], STYLE[vo] + ", with a clear pause of about one second between paragraphs", tmp)
            a = subprocess.run(["ffmpeg", "-v", "error", "-i", tmp, "-f", "f32le", "-ac", "1", "-ar", "24000", "-"], capture_output=True).stdout
            x = np.frombuffer(a, np.float32).copy(); x16 = x[::3] if False else None
            a16 = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", tmp, "-f", "f32le", "-ac", "1", "-ar", "16000", "-"], capture_output=True).stdout, np.float32)
            segs, _ = m.transcribe(a16, language="en", word_timestamps=True, beam_size=5)
            hw = [(w.word.strip(), w.start, w.end) for s in segs for w in s.words]
            sw = []; owner = []
            for k in ks_:
                for w in L[k][1].split(): sw.append(norm_(w)); owner.append(k)
            sm = difflib.SequenceMatcher(None, sw, [norm_(w[0]) for w in hw], autojunk=False)
            first = {}; last = {}
            for tag, i1, i2, j1, j2 in sm.get_opcodes():
                if tag != "equal": continue
                for d in range(i2 - i1):
                    k = owner[i1 + d]; t0, t1 = hw[j1 + d][1], hw[j1 + d][2]
                    first[k] = min(first.get(k, 1e9), t0); last[k] = max(last.get(k, -1), t1)
            env = np.convolve(np.abs(x), np.ones(480) / 480, "same")
            cuts = [0]
            for a_, b_ in zip(ks_, ks_[1:]):
                lo, hi = int(last.get(a_, 0) * 24000), int(first.get(b_, len(x) / 24000) * 24000)
                if hi <= lo: hi = lo + 2400
                cuts.append(lo + int(np.argmin(env[lo:hi]))) 
            cuts.append(len(x))
            for n_, k in enumerate(ks_):
                seg = x[cuts[n_]:cuts[n_ + 1]]
                subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", "24000", "-ac", "1", "-i", "-", "-c:a", "pcm_s16le", os.path.join(out, f"line{k:02d}.wav")], input=seg.astype(np.float32).tobytes(), check=True)
                print("split", k, L[k][2], round(len(seg) / 24000, 2), "s", flush=True)

if __name__ == "__main__" and sys.argv[1] == "batch":
    batch(sys.argv[2], sys.argv[3], [int(x) for x in sys.argv[4].split(",")])
