"""Synthesised stereo score on the same clock as film.py. Writes score.wav (48 kHz, 16-bit)."""
import wave
import numpy as np
import film as F

SR = 48000
N = int(F.DUR * SR)
t = np.arange(N) / SR
rng = np.random.default_rng(3)
L = np.zeros(N)
R = np.zeros(N)


def band(x, lo, hi):
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(x.size, 1 / SR)
    m = ((f >= lo) & (f <= hi)).astype(float)
    # soft edges
    m = np.convolve(m, np.hanning(41) / np.hanning(41).sum(), 'same')
    return np.fft.irfft(X * m, x.size)


def env(t0, a, d, length=None):
    """attack/decay envelope over the whole timeline, starting at t0."""
    x = t - t0
    e = np.where(x < 0, 0, np.where(x < a, x / max(a, 1e-4), np.exp(-(x - a) / d)))
    if length is not None:
        e *= np.clip((t0 + length - t) / 0.05, 0, 1)
    return e


def win(t0, t1, fade=0.05):
    return np.clip((t - t0) / fade, 0, 1) * np.clip((t1 - t) / fade, 0, 1)


def add(sig, pan=0.0, gain=1.0):
    """pan -1 left .. +1 right (scalar or array)."""
    global L, R
    p = (np.asarray(pan) + 1) * np.pi / 4
    L += sig * np.cos(p) * gain
    R += sig * np.sin(p) * gain


def norm(x):
    return x / (np.max(np.abs(x)) + 1e-9)


def voice(t0, dur, f0a, f0b, formants, gain=1.0, breath=0.3):
    """Additive vowel: harmonics of a gliding pitch weighted by formant peaks."""
    m = (t >= t0) & (t < t0 + dur)
    tt = t[m] - t0
    k = tt / dur
    f0 = f0a * (f0b / f0a) ** k + 4 * np.sin(tt * 30)
    ph = 2 * np.pi * np.cumsum(f0) / SR
    out = np.zeros(tt.size)
    for h in range(1, 40):
        fh = h * f0
        amp = np.zeros(tt.size)
        for (fc, bw, g) in formants:
            amp += g / (1 + ((fh - fc) / bw) ** 2)
        amp *= (fh < 9000)
        out += amp * np.sin(h * ph) / h ** 0.3
    shape = np.clip(tt / 0.04, 0, 1) * np.clip((dur - tt) / 0.08, 0, 1)
    sig = np.zeros(N)
    sig[m] = norm(out) * shape
    br = band(rng.standard_normal(N), 600, 5000) * win(t0, t0 + dur, 0.04)
    return (sig + breath * norm(br) * win(t0, t0 + dur, 0.04)) * gain


A_VOWEL = [(800, 120, 1.0), (1200, 150, 0.6), (2600, 250, 0.25)]
OO_VOWEL = [(320, 80, 1.0), (850, 120, 0.45), (2300, 250, 0.1)]
M_VOWEL = [(250, 60, 1.0), (1000, 200, 0.15)]

noise = rng.standard_normal(N)

# wind bed
wind = band(noise, 120, 1400)
wmod = 0.6 + 0.4 * np.sin(t * 0.7) * np.sin(t * 0.31 + 1)
wind = norm(wind) * wmod * (0.07 + 0.05 * win(6.6, 9.8, 0.6))
add(wind, pan=np.sin(t * 0.4) * 0.5)

# sleepy snores: low buzzing inhale + breathy exhale, on the breath cycle
for k in range(2):
    ti = -0.4 + k * 1.5
    add(voice(max(ti, 0.0), 0.65, 70, 62, M_VOWEL, 0.12, breath=0.8), pan=-0.25)
    add(norm(band(noise, 300, 1800)) * win(0.2 + k * 1.5, 0.9 + k * 1.5, 0.15) * 0.06, pan=-0.2)

# the flake lands: a tiny bell
for fr, g in ((2637, 1.0), (3951, 0.5), (5274, 0.25)):
    add(np.sin(2 * np.pi * fr * t) * env(F.T_FLAKE_LAND, 0.003, 0.35) * 0.09 * g, pan=-0.1)
# nose twitch sniffs
for ts in (2.12, 2.24, 2.36):
    add(norm(band(noise, 1500, 6000)) * env(ts, 0.01, 0.04) * 0.12, pan=-0.1)
# waking grunt
add(voice(2.5, 0.35, 150, 120, M_VOWEL, 0.22, 0.4), pan=-0.2)
# snow sliding off and plopping
add(norm(band(noise, 400, 3000)) * win(2.7, 3.2, 0.08) * 0.12, pan=-0.3)
for k in range(9):
    tp = 2.95 + 0.06 * k + 0.04 * rng.random()
    thump = np.sin(2 * np.pi * (90 + 40 * rng.random()) * (t - tp)) * env(tp, 0.002, 0.06)
    add((thump * 0.5 + norm(band(noise, 200, 1500)) * env(tp, 0.002, 0.05) * 0.5) * 0.18, pan=-0.6 + 0.12 * k)
# a little boing as it settles upright
add(np.sin(2 * np.pi * (180 + 60 * np.exp(-(t - 3.15) * 6)) * t) * env(3.15, 0.01, 0.15) * 0.06, pan=-0.2)

# ah... ah... AAH...
add(voice(3.75, 0.32, 220, 260, A_VOWEL, 0.26, 0.35), pan=-0.15)
add(voice(4.45, 0.36, 250, 300, A_VOWEL, 0.3, 0.35), pan=-0.15)
add(voice(5.05, 0.52, 280, 400, A_VOWEL, 0.36, 0.45), pan=-0.15)
# sharp inhales before each ah
for ts, d in ((3.55, 0.18), (4.25, 0.18), (4.82, 0.22)):
    add(norm(band(noise, 1200, 7000)) * win(ts, ts + d, 0.05) * 0.1, pan=-0.15)

# CHOO
tc = F.T_CHOO
add(norm(band(noise, 1800, 8000)) * env(tc, 0.005, 0.06) * 0.6, pan=-0.1)
add(voice(tc + 0.04, 0.3, 420, 190, OO_VOWEL, 0.5, 0.6), pan=-0.05)
boom = np.sin(2 * np.pi * (55 + 40 * np.exp(-(t - tc) * 8)) * (t - tc)) * env(tc, 0.004, 0.25)
add(boom * 0.45, pan=0.0)
# the blast whooshes from the monster across to the mountain
whoosh = norm(band(noise, 300, 6000)) * env(tc + 0.02, 0.04, 0.35)
add(whoosh * 0.35, pan=np.clip((t - tc) / 0.45, 0, 1) * 1.4 - 0.4)
# impact on the face
imp = np.sin(2 * np.pi * 48 * (t - F.T_IMPACT)) * env(F.T_IMPACT, 0.003, 0.2)
add((imp * 0.5 + norm(band(noise, 100, 2500)) * env(F.T_IMPACT, 0.003, 0.15) * 0.4) * 0.6, pan=0.6)
# crack running across the slab
for k in range(14):
    tk = F.T_CRACK0 + (F.T_CRACK1 - F.T_CRACK0) * (k / 13) ** 0.8 + 0.01 * rng.random()
    add(norm(band(noise, 800, 9000)) * env(tk, 0.0005, 0.012) * (0.35 + 0.25 * rng.random()), pan=0.5 + 0.035 * k)
# small held breath after the crack: near silence 6.45-6.6 (wind only)

# the avalanche: deep rumble + roar, swelling then rolling toward camera
rum = norm(band(noise, 20, 160))
rum_env = np.clip((t - F.T_RELEASE) / 0.6, 0, 1) ** 1.5 * np.clip((9.9 - t) / 1.4, 0, 1)
add(rum * rum_env * 0.55, pan=np.clip(0.7 - (t - 6.6) * 0.25, 0.0, 0.7))
roar = norm(band(noise, 160, 2500))
roar_env = np.clip((t - 6.75) / 0.6, 0, 1) * np.clip((9.4 - t) / 1.2, 0, 1)
add(roar * roar_env * 0.22, pan=np.clip(0.8 - (t - 6.6) * 0.35, -0.2, 0.8))
# tumbling chunks
for k in range(30):
    tk = 6.7 + 1.8 * rng.random()
    add(np.sin(2 * np.pi * (40 + 50 * rng.random()) * (t - tk)) * env(tk, 0.004, 0.12) * 0.18, pan=0.3 + 0.5 * rng.random())
# powder wash over the ledge
add(norm(band(noise, 500, 7000)) * win(8.0, 9.2, 0.4) * 0.12, pan=np.clip(0.6 - (t - 8.0), -0.6, 0.6))

# dusted: a tiny sniff and a blink
add(norm(band(noise, 1500, 6000)) * env(9.15, 0.01, 0.05) * 0.1, pan=-0.05)
add(np.sin(2 * np.pi * (900 + 600 * np.exp(-(t - F.T_END_BLINK) * 30)) * t) * env(F.T_END_BLINK, 0.002, 0.05) * 0.08, pan=0.0)

# master: gentle fade in/out, peak at -3 dBFS before encoding
fade = np.clip(t / 0.3, 0, 1) * np.clip((F.DUR - t) / 0.35, 0, 1)
L *= fade
R *= fade
pk = max(np.abs(L).max(), np.abs(R).max())
g = 10 ** (-3 / 20) / pk
st = np.stack([L * g, R * g], 1)
with wave.open('score.wav', 'wb') as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes((st * 32767).astype('<i2').tobytes())
print('score.wav', N / SR, 's')
