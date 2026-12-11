"""Gentle rain on a window, synthesised (no credits): a soft steady hiss with slow swells, plus
sparse quiet droplet ticks on the glass. Usage: python3 rain_sound.py <duration_s> -> rain.wav (48 kHz stereo)."""
import subprocess, sys
import numpy as np

SR = 48000
DUR = float(sys.argv[1]) if len(sys.argv) > 1 else 49.0
N = int(SR * DUR)
rng = np.random.default_rng(7)


def band(x, lo, hi):
    """band-pass with an FFT mask (smooth edges, no clicks)"""
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    m = np.clip((f - lo * 0.7) / (lo * 0.3), 0, 1) * np.clip((hi * 1.3 - f) / (hi * 0.3), 0, 1)
    return np.fft.irfft(X * m, len(x))


out = []
for ch in range(2):
    hiss = band(rng.standard_normal(N), 400, 6000)                  # steady rain
    body = band(rng.standard_normal(N), 120, 900) * 0.6             # low patter on the glass
    sw = band(rng.standard_normal(N), 0.05, 0.4); sw = 0.8 + 0.2 * sw / (np.abs(sw).max() or 1)   # slow swells
    x = (hiss + body) * sw
    for _ in range(int(DUR * 9)):                                    # sparse droplet ticks
        k = rng.integers(0, N - 2400); L = rng.integers(500, 2200)
        tick = band(rng.standard_normal(L), 1500, 5000) * np.exp(-np.linspace(0, 7, L))
        x[k:k + L] += tick * rng.uniform(1.5, 4.0)
    out.append(x)
st = np.stack(out, 1)
st[:SR] *= np.linspace(0, 1, SR)[:, None]; st[-SR:] *= np.linspace(1, 0, SR)[:, None]   # fade in/out
st = st / np.abs(st).max() * 0.9
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', 'rain.wav'],
               input=st.astype(np.float32).tobytes())
print('wrote rain.wav', DUR)
