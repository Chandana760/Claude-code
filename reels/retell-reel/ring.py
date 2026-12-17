"""Outgoing-call ringback (two soft rings) before the agent answers, plus a tiny pick-up click -> ring.wav (48 kHz mono)."""
import numpy as np, wave
import json
_E = json.load(open('lines.json')); SR = 48000; DUR = _E['duration']; T8 = _E['lines'][8]['t']   # agent picks up on line 8
x = np.zeros(int(SR * DUR))
def ring(t0, d=1.0):
    n = int(d * SR); tt = np.arange(n) / SR
    s = 0.5 * (np.sin(2 * np.pi * 440 * tt) + np.sin(2 * np.pi * 480 * tt))
    env = np.minimum(1, np.minimum(tt / 0.03, (d - tt) / 0.05))
    i = int(t0 * SR); x[i:i + n] += s * env * 0.18
ring(T8 - 1.75); ring(T8 - 0.65, 0.40)         # ring... ring- (picked up)
i = int((T8 - 0.15) * SR); x[i:i + 240] += np.random.default_rng(1).normal(0, 0.05, 240) * np.linspace(1, 0, 240)
w = wave.open('ring.wav', 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
