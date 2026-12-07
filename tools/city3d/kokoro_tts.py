"""Kokoro TTS (free, open-source, runs locally, no API key, no daily limit).
   python3 kokoro_tts.py <episode_dir> <out_audio_dir> [only_idx,...]  -> lineNN.wav (24 kHz mono), same layout as tts.py
   Voices: KOKORO_N / KOKORO_J / KOKORO_M env vars override the defaults below. The child (M) voice is pitched up.
   Setup (once per container):  pip install kokoro-onnx soundfile   (model files download automatically to $KOKORO_DIR)"""
import os, sys, subprocess, urllib.request
from tts import load_lines
KDIR = os.environ.get("KOKORO_DIR", "/tmp/claude-0/s/512809031977/scratchpad/kokoro")
URL = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/"
VOICES = {"N": os.environ.get("KOKORO_N", "am_michael"), "J": os.environ.get("KOKORO_J", "am_michael"), "M": os.environ.get("KOKORO_M", "af_bella")}
SPEED = {"N": 0.95, "J": 1.05, "M": 1.05}
CHILD_PITCH = 1.18          # M lines: pitch up for a younger voice
def model():
    os.makedirs(KDIR, exist_ok=True)
    for f in ("kokoro-v1.0.onnx", "voices-v1.0.bin"):
        p = os.path.join(KDIR, f)
        if not os.path.exists(p): print("downloading", f, flush=True); urllib.request.urlretrieve(URL + f, p)
    from kokoro_onnx import Kokoro
    return Kokoro(os.path.join(KDIR, "kokoro-v1.0.onnx"), os.path.join(KDIR, "voices-v1.0.bin"))
def say(k, text, vo, out):
    import soundfile as sf
    v = VOICES[vo]; a, sr = k.create(text, voice=v, speed=SPEED[vo], lang="en-gb" if v.startswith("b") else "en-us")
    tmp = out + ".raw.wav"; sf.write(tmp, a, sr)
    af = f"asetrate={sr}*{CHILD_PITCH},aresample=24000,atempo={1 / CHILD_PITCH * 1.06:.4f}" if vo == "M" else "aresample=24000"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-af", af, "-ac", "1", out], check=True); os.remove(tmp)
if __name__ == "__main__":
    ep, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
    L = load_lines(ep); only = [int(x) for x in sys.argv[3].split(",")] if len(sys.argv) > 3 else range(len(L))
    k = model()
    for i in only:
        vo, t, nm = L[i]; say(k, t, vo, os.path.join(out, f"line{i:02d}.wav")); print("ok", i, nm, flush=True)
