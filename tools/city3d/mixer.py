"""Audio: voice lines on the visual timeline + soft music bed (ducked under voice) + synthesized SFX -> mix.wav (48 kHz stereo)"""
import subprocess, math, numpy as np
from engine import G
SR = 48000
def load_wav(path):
    a = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True).stdout
    return np.frombuffer(a, np.float32).copy()
class Mix:
    def __init__(self, audio_dir, chords, bar=2.8, music_gain=0.06, seed=1, fx_duck=0.0):
        self.fx_duck = fx_duck
        self.TL, self.META, self.ORDER = G["TL"], G["META"], G["ORDER"]; self.idx = {n: k for k, n in enumerate(self.ORDER)}
        self.TOT = G["TOTAL"]; self.N = int((self.TOT + 1.0) * SR); self.rng = np.random.default_rng(seed)
        self.voice = np.zeros(self.N, np.float32); self.fx = np.zeros(self.N, np.float32)
        for i in range(len(self.TL)):
            x = load_wav(f"{audio_dir}/line{i:02d}.wav"); a = int(self.TL[i][0] * SR); self.voice[a:a + len(x)] += x[:self.N - a] * 0.95
        self.chords, self.bar, self.music_gain = chords, bar, music_gain
        self.noise = self.rng.standard_normal(self.N).astype(np.float32)
    # timing
    def start(self, nm): return self.TL[self.idx[nm]][0]
    def end(self, nm): return self.TL[self.idx[nm]][1]
    def at(self, nm, w=0):
        i = self.idx[nm]; ws = self.META[i]["words"]; return self.TL[i][0] + ws[min(w, len(ws) - 1)][1]
    def y(self, d): return np.arange(int(d * SR)) / SR
    # placement
    def put(self, t, sig, g=1.0):
        a = int(t * SR)
        if a >= self.N or a < 0: return
        n = min(len(sig), self.N - a); self.fx[a:a + n] += np.asarray(sig[:n], np.float32) * g
    def bed(self, sig, g, a, b, fade=0.6):
        i0, i1 = int(a * SR), min(self.N, int(b * SR)); n = i1 - i0
        if n <= 0: return
        s = np.resize(np.asarray(sig, np.float32), n).copy(); f = min(int(fade * SR), n // 2)
        if f > 0: s[:f] *= np.linspace(0, 1, f); s[-f:] *= np.linspace(1, 0, f)
        self.fx[i0:i1] += s * g
    # dsp
    def lp(self, x, k):
        k = max(1, int(k)); c = np.cumsum(np.concatenate([np.zeros(k, np.float32), x])); return ((c[k:] - c[:-k]) / k).astype(np.float32)
    def hp(self, x, k): return (x - self.lp(x, k)).astype(np.float32)
    # sounds
    def wind(self, d=None):
        d = d or self.TOT; n = int(d * SR); w = self.lp(self.lp(self.noise[:n], 60), 40) * 6
        return w * (0.6 + 0.4 * np.sin(np.arange(n) / SR * 0.4))
    def thud(self, f=90, d=0.35):
        y = self.y(d); return (np.sin(2 * np.pi * f * y * (1 - 0.4 * y / d)) * np.exp(-y / 0.07) + self.lp(self.rng.standard_normal(len(y)).astype(np.float32), 30) * 2 * np.exp(-y / 0.03)).astype(np.float32)
    def clank(self, f=1200, d=0.4):
        y = self.y(d); return ((np.sin(2 * np.pi * f * y) + 0.6 * np.sin(2 * np.pi * f * 2.76 * y) + 0.3 * np.sin(2 * np.pi * f * 5.4 * y)) * np.exp(-y / 0.06) * 0.6).astype(np.float32)
    def ding(self, f=1318, d=1.2):
        y = self.y(d); return ((np.sin(2 * np.pi * f * y) + 0.5 * np.sin(2 * np.pi * f * 1.5 * y)) * np.exp(-y / 0.35)).astype(np.float32)
    def bell(self, f=660, d=3.0):
        y = self.y(d); parts = [(1, 1), (2.0, 0.6), (2.4, 0.45), (3.0, 0.3), (4.2, 0.2), (0.5, 0.5)]
        s = sum(a * np.sin(2 * np.pi * f * m * y) * np.exp(-y / (0.9 / m ** 0.5)) for m, a in parts); return (s * 0.35).astype(np.float32)
    def pop(self, f=1000, d=0.12):
        y = self.y(d); return (np.sin(2 * np.pi * f * y * (1 + 2 * y)) * np.exp(-y / 0.025)).astype(np.float32)
    def whoosh(self, d=0.7):
        y = self.y(d); n = self.lp(self.rng.standard_normal(len(y)).astype(np.float32), 8) * 3; return (n * np.sin(np.pi * y / d) ** 2).astype(np.float32)
    def boom(self, d=1.6, f=55):
        y = self.y(d); return (np.sin(2 * np.pi * f * y * (1 - 0.3 * y / d)) * np.exp(-y / 0.45) + self.lp(self.rng.standard_normal(len(y)).astype(np.float32), 80) * 4 * np.exp(-y / 0.2)).astype(np.float32)
    def chalk(self, d=0.5):
        y = self.y(d); n = self.hp(self.rng.standard_normal(len(y)).astype(np.float32), 6) * (0.5 + 0.5 * np.sin(2 * np.pi * 9 * y) ** 2)
        return (n * np.sin(np.pi * y / d) * 0.5).astype(np.float32)
    def chirp(self, f0=3200, d=0.12):
        y = self.y(d); f = f0 + 1800 * np.sin(np.pi * y / d); return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * y / d) * 0.5).astype(np.float32)
    def birds(self, a, b, dens=1.0, g=0.025):
        t = a; r = np.random.default_rng(int(a * 10) + 3)
        while t < b:
            for k in range(r.integers(2, 4)): self.put(t + k * 0.13, self.chirp(r.uniform(2600, 4200)), g)
            t += r.uniform(1.0, 2.5) / dens
    def kids(self, a, b, g=0.03):
        """children chatter: band-limited noise bursts with pitch-y formants"""
        r = np.random.default_rng(int(a * 7)); t = a
        while t < b:
            d = r.uniform(0.15, 0.4); y = self.y(d); f = r.uniform(280, 520)
            s = np.sin(2 * np.pi * f * y * (1 + 0.15 * np.sin(2 * np.pi * r.uniform(3, 7) * y))) * np.sin(np.pi * y / d) ** 2
            s = s + 0.5 * np.sin(2 * np.pi * f * 2.02 * y) * np.sin(np.pi * y / d) ** 2
            self.put(t, s.astype(np.float32), g * r.uniform(0.3, 1.0)); t += r.uniform(0.08, 0.3)
    def pops(self, items, g=0.22):
        for nm, w in items: self.put(self.at(nm, w) if w >= 0 else self.start(nm) + 0.6, self.pop(1100), g)
    # music
    def music(self):
        n = self.N; out = np.zeros(n, np.float32); t = np.arange(n) / SR
        nb = int(self.TOT / self.bar) + 2
        for b in range(nb):
            ch = self.chords[b % len(self.chords)]; a = int(b * self.bar * SR); L = int(self.bar * SR * 1.15)
            y = np.arange(min(L, n - a)) / SR
            if len(y) <= 0: break
            env = np.minimum(1, y / 0.5) * np.minimum(1, (self.bar * 1.15 - y) / 0.4)
            pad = sum(np.sin(2 * np.pi * f * y) + 0.3 * np.sin(2 * np.pi * f * 2 * y + 0.5) for f in ch) / len(ch)
            out[a:a + len(y)] += (pad * env * 0.5).astype(np.float32)
            for k in range(4):                     # plucked arpeggio
                f = ch[k % len(ch)] * (2 if k == 3 else 1); s = int(a + k * self.bar / 4 * SR)
                yy = np.arange(min(int(0.9 * SR), n - s)) / SR
                if len(yy) <= 0: continue
                out[s:s + len(yy)] += (np.sin(2 * np.pi * f * 2 * yy) * np.exp(-yy / 0.25) * 0.35).astype(np.float32)
            bs = ch[0] / 2; yy = np.arange(min(int(self.bar * SR), n - a)) / SR
            out[a:a + len(yy)] += (np.sin(2 * np.pi * bs * yy) * np.exp(-yy / 1.2) * 0.4).astype(np.float32)
        return out
    def render(self, out="mix.wav"):
        mus = self.music()
        env = self.lp(np.abs(self.voice), int(0.25 * SR)); duck = 1 - 0.55 * np.clip(env / (env.max() * 0.25 + 1e-6), 0, 1)
        fxduck = 1 - self.fx_duck * np.clip(env / (env.max() * 0.25 + 1e-6), 0, 1)
        mix = self.voice + self.fx * fxduck + mus * self.music_gain * duck * 3
        fade = int(2.0 * SR); mix[-fade:] *= np.linspace(1, 0, fade)
        mix = mix / max(1e-6, np.abs(mix).max()) * 0.9
        st = np.stack([mix, mix], 1).astype(np.float32)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_s16le", out], input=st.tobytes(), check=True)
        print("mix", round(self.TOT, 2))
