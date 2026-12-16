"""Outgoing-call ringback (two soft rings) before the agent answers, plus a tiny pick-up click -> ring.wav (48 kHz mono)."""
import numpy as np, wave
SR = 48000; DUR = 47.0
x = np.zeros(int(SR * DUR))
def ring(t0, d=1.0):
    n = int(d * SR); tt = np.arange(n) / SR
    s = 0.5 * (np.sin(2 * np.pi * 440 * tt) + np.sin(2 * np.pi * 480 * tt))
    env = np.minimum(1, np.minimum(tt / 0.03, (d - tt) / 0.05))
    i = int(t0 * SR); x[i:i + n] += s * env * 0.18
ring(20.45); ring(21.55, 0.40)                 # ring... ring- (picked up)
i = int(22.05 * SR); x[i:i + 240] += np.random.default_rng(1).normal(0, 0.05, 240) * np.linspace(1, 0, 240)
w = wave.open('ring.wav', 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
