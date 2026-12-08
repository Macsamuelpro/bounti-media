"""Sound design and mix for the birthday film. usage: audio.py A|B|C -> aud/mix_{V}.wav (48k stereo, pre-loudnorm)"""
import sys, subprocess, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
ROOT = "/tmp/claude-0/s/749624265718/scratchpad/bday"
LIB = "/tmp/claude-0/s/749624265718/scratchpad/S/lib/sfx-kit/sounds"
SR, DUR = 48000, 190.5
V = sys.argv[1]
PACE = {"A": 1.0, "B": 0.55, "C": 0.85}[V]
MUS = {"A": "m1", "B": "m2", "C": "m3"}[V]
MUSDB = {"A": -17.0, "B": -16.0, "C": -17.5}[V]
N = int(SR * DUR)
rng = np.random.default_rng(7)

def dec(path, tempo=None):
    af = ["-af", f"atempo={tempo}"] if tempo else []
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, *af, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()

def bp(x, lo, hi): return sosfilt(butter(4, [lo, hi], "band", fs=SR, output="sos"), x)
def hp(x, f): return sosfilt(butter(4, f, "high", fs=SR, output="sos"), x)
def lp(x, f): return sosfilt(butter(4, f, "low", fs=SR, output="sos"), x)
def db(d): return 10 ** (d / 20)
def norm(x): return x / (np.abs(x).max() + 1e-9)

def pencil(d):
    n = int(SR * d); t = np.arange(n) / SR
    g = bp(rng.standard_normal(n), 2200, 7000)
    strokes = np.zeros(n); p = 0
    while p < n:  # short strokes with tiny gaps
        L = int(SR * rng.uniform(0.06, 0.16)); G = int(SR * rng.uniform(0.01, 0.05))
        e = np.sin(np.linspace(0, np.pi, min(L, n - p))) ** 0.6
        strokes[p:p + len(e)] = e * rng.uniform(0.6, 1); p += L + G
    grain = 0.6 + 0.4 * np.abs(lp(rng.standard_normal(n), 60)) * 4
    env = np.minimum(1, np.minimum(t / 0.03, (d - t) / 0.05).clip(0))
    return norm(g * strokes * grain.clip(0, 1.4) * env)

def flick():
    n = int(SR * 0.16); t = np.arange(n) / SR
    s = hp(rng.standard_normal(n), 1800) * np.exp(-t / 0.035) * np.minimum(1, t / 0.006)
    th = lp(rng.standard_normal(n), 300) * np.exp(-t / 0.03) * 0.5
    return norm(s + th)

def crackle(d, rate, lo, hi, shape):
    n = int(SR * d); t = np.arange(n) / SR
    imp = np.zeros(n); k = rng.poisson(rate * d)
    idx = rng.integers(0, n, k); imp[idx] = rng.uniform(-1, 1, k) * shape(t[idx])
    body = bp(rng.standard_normal(n), lo, hi) * shape(t) * 0.25
    return norm(bp(imp, lo, hi) + body)

def tear(d=0.38): return crackle(d, 900, 900, 9000, lambda t: np.sin(np.pi * np.clip(t / d, 0, 1)) ** 0.7)
def crumple(d=1.0): return crackle(d, 380, 600, 8000, lambda t: (0.4 + 0.6 * np.abs(np.sin(t * 9))) * np.minimum(1, (d - t) / 0.15).clip(0))

def drop():
    n = int(SR * 0.25); t = np.arange(n) / SR
    th = np.sin(2 * np.pi * 95 * t) * np.exp(-t / 0.045)
    sl = hp(rng.standard_normal(n), 1200) * np.exp(-t / 0.012) * 0.5
    return norm(th + sl)

def stamp():
    n = int(SR * 0.4); t = np.arange(n) / SR
    th = np.sin(2 * np.pi * (70 + 60 * np.exp(-t / 0.02)) * t) * np.exp(-t / 0.08)
    cl = bp(rng.standard_normal(n), 1500, 6000) * np.exp(-t / 0.01) * 0.6
    return norm(th + cl)

def lib(name): return dec(f"{LIB}/{name}").mean(1)

out = np.zeros((N, 2), np.float32)
def place(sig, t, gain_db, pan=0.0):
    i = int(t * SR); sig = np.asarray(sig, np.float32)[: max(0, N - i)]
    if i >= N or len(sig) == 0: return
    l, r = np.sqrt(0.5 * (1 - pan)), np.sqrt(0.5 * (1 + pan))
    out[i:i + len(sig), 0] += sig * db(gain_db) * l * 1.414
    out[i:i + len(sig), 1] += sig * db(gain_db) * r * 1.414

# --- events (times locked to the VO; durations follow the version's pace)
SC = [(0.0,"cut"),(6.9,"cut"),(10.85,"tear"),(15.55,"tear"),(21.8,"tear"),(28.0,"fade"),(30.4,"tear"),(36.4,"tear"),(42.95,"fade"),(47.95,"fade"),
      (53.05,"fade"),(55.25,"tear"),(66.4,"tear"),(85.55,"tear"),(104.9,"tear"),(115.55,"cut"),(118.55,"tear"),(120.0,"tear"),(134.9,"tear"),
      (138.3,"tear"),(139.8,"tear"),(150.05,"tear"),(155.85,"tear"),(158.5,"tear"),(161.2,"fade"),(164.1,"fade"),(166.6,"tear"),(182.45,"fade"),(185.3,"fade")]
for t, kind in SC:
    if kind == "tear": place(tear(0.38 if V != "B" else 0.26), t - 0.05, -27, rng.uniform(-0.3, 0.3))
PEN = [(0.7,1.7),(4.95,0.5),(5.4,0.9),(11.0,1.3),(13.05,0.8),(22.6,0.5),(23.0,0.9),(26.9,0.8),(28.6,0.9),(55.75,1.0),(59.45,1.0),(80.1,1.0),
       (106.4,0.9),(110.5,4.0),(151.7,1.0),(168.4,1.0),(185.55,1.6)]
PW = lib("writing-and-drawing/writing-pencil-write.wav")
def pen(d):
    n = int(SR * d); x = np.tile(PW, n // len(PW) + 1)[:n]
    e = np.minimum(1, np.minimum(np.arange(n) / (SR * 0.03), (n - np.arange(n)) / (SR * 0.08)))
    return norm(x * e)
for t, d in PEN: place(pen(max(0.35, d * PACE)), t, -30, -0.15)
tt = 15.55
PT = norm(lib("everyday-props/props-page-turn.wav"))
for d in [1.55, .78, .72, .85, .72, .8, .9]:
    tt += d; place(PT, tt - 0.42, -27, rng.uniform(-0.4, 0.4))
place(norm(lib("foley/foley-paper-touch.wav")), 28.3, -22); place(norm(lib("impacts/impact-light-soft.wav")), 28.35, -28)                       # hat lands
place(crumple(1.0), 115.55, -24)
place(crumple(0.75)[::-1].copy(), 116.95, -27)  # unfold
place(lib("booms-and-bass/boom-hit-soft.wav"), 117.6, -22)
ST = norm(lib("impacts/impact-deep-soft.wav"))
for t in [104.0, 171.2, 171.9, 172.8, 178.55]: place(stamp(), t, -24); place(ST, t, -24)
place(norm(lib("impacts/impact-light-soft.wav")), 101.25, -26)  # freeze
place(lib("booms-and-bass/boom-drop-soft.wav"), 185.3, -24)
if V == "B":  # fast cut: soft whooshes on the scene changes
    WH = norm(lib("whooshes/whoosh-fast-soft.wav"))
    for t, kind in SC[2:]:
        if kind == "tear": place(WH, t - 0.18, -30, rng.uniform(-0.3, 0.3))
place_sfx = out.copy()

# --- music: stretched to cover the film, faded, ducked under the voice
mraw = f"{ROOT}/music/{MUS}.wav"
mlen = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", mraw], capture_output=True, text=True).stdout)
tempo = max(0.9, min(1.0, mlen / (DUR + 1.0)))
mus = dec(mraw, tempo)[:N]
mus = np.pad(mus, ((0, N - len(mus)), (0, 0)))
t = np.arange(N) / SR
fade = np.clip(t / 1.2, 0, 1) * np.clip((DUR - t) / 4.0, 0, 1)
vo = dec(f"{ROOT}/in/birthday_film_handoff_updated/audio/approved_voiceover.mp3")
vo = np.pad(vo, ((0, max(0, N - len(vo))), (0, 0)))[:N]
win = int(SR * 0.05)
rms = np.sqrt(np.convolve(vo.mean(1) ** 2, np.ones(win) / win, "same"))
act = (rms > db(-42)).astype(np.float32)
# attack 60 ms, release 450 ms
duck = np.zeros(N, np.float32); g = 0.0; a, r = 1 - np.exp(-1 / (SR * 0.06)), 1 - np.exp(-1 / (SR * 0.45))
step = 48
for i in range(0, N, step):
    x = act[i]; g += ((a if x > g else r) * step) * (x - g); duck[i:i + step] = g
mgain = db(MUSDB) * (1 - duck * (1 - db(-7.0))) * fade
mix = vo * 1.0 + mus * mgain[:, None] + place_sfx * 1.0
pk = np.abs(mix).max()
if pk > 0.98: mix *= 0.98 / pk
sf.write(f"{ROOT}/aud/mix_{V}.wav", mix.astype(np.float32), SR, subtype="FLOAT")
print(V, "tempo", round(tempo, 4), "peak", round(float(pk), 3))
