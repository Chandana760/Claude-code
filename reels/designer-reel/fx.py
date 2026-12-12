"""Sound effects track for the reel (mix.sh picks up ad_audio.wav):
- the ad's own music + whooshes (ad/xmas3/audio/ad_audio_13s.wav) at the ad span
- the phone buzz before "He replied" (taken from the reference: one 0.75 s vibration at 180 Hz, starting on the cut to her phone, where it visibly vibrates)"""
import json, subprocess, numpy as np
SR = 48000
J = json.load(open('lines.json')); L = J['lines']; N = int(J['duration'] * SR)
rd = lambda p, a=[]: np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error'] + a + ['-i', p, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32).reshape(-1, 2)
out = np.zeros((N, 2), np.float32)
ad = rd('ad/xmas3/audio/ad_audio_13s.wav'); s = int(J['ad'][0] * SR); out[s:s + len(ad)] += ad[:N - s] * 0.55
bz = rd('ref.mp3', ['-ss', '28.02', '-to', '28.86']).copy(); f = int(0.012 * SR); bz[:f] *= np.linspace(0, 1, f)[:, None]; bz[-f:] *= np.linspace(1, 0, f)[:, None]
bz *= 10 ** (-23 / 20) / np.sqrt((bz ** 2).mean())        # about -23 dBFS rms: clearly heard, about as loud as her voice
import importlib.util
sp = importlib.util.spec_from_file_location('ep', 'script.py'); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
end6 = L[6]['t'] + L[6]['d']; cut7 = L[7]['t'] - 0.20 - m.CUT_EARLY.get(7, 0.0)
b0 = cut7 + 1 / 24; s = int(b0 * SR); out[s:s + len(bz)] += bz        # buzz lands on the cut to her phone (the phone shakes with it, script.POST_BUILD)
print(f'buzz {b0:.2f}-{b0 + len(bz) / SR:.2f}  (line 6 ends {end6:.2f}, cut to phone {cut7:.2f})')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', 'ad_audio.wav'], input=out.tobytes(), check=True)
