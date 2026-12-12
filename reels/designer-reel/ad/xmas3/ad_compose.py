"""OpenArt ad video (clips/openart_full.mp4, 13 s) + card text in the card fonts + music + soft whooshes -> ad_final.mp4 (1080x1920, 24 fps).
Text pops in (fade + small rise) at the start of each shot and fades just before the cut. Also writes ad_audio_13s.wav for the reel mix."""
import subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H, FPS = 1080, 1920, 24
SRC = 'clips/openart_full.mp4'
CUTS = [0.0, 2.0, 5.0, 8.0, 10.958, 13.0]       # measured shot boundaries in the OpenArt video
Fi = lambda w, s: ImageFont.truetype(f'/usr/share/fonts/opentype/inter/Inter-{w}.otf', s)
T = lambda n, s: ImageFont.truetype(f'fonts/{n}.ttf', s)

def layer(items):
    """items: (text, font, y, fill) centred -> RGBA layer with soft shadow"""
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d, ds = ImageDraw.Draw(im), ImageDraw.Draw(sh)
    for t, f, y, c in items:
        ds.text((W // 2, y + 4), t, font=f, fill=(60, 0, 8, 200), anchor='mm'); d.text((W // 2, y), t, font=f, fill=c, anchor='mm')
    sh = sh.filter(ImageFilter.GaussianBlur(9)); sh.alpha_composite(im); return sh

def fit(t, fam, size, maxw):
    while ImageDraw.Draw(Image.new('L', (1, 1))).textlength(t, font=fam(size)) > maxw: size -= 2
    return fam(size)

def card(who, name, line):
    fl = Fi('SemiBold', 40); words, cur, rows = line.split(), '', []
    for w in words:
        if ImageDraw.Draw(Image.new('L', (1, 1))).textlength(cur + ' ' + w, font=fl) > W - 200 and cur: rows.append(cur); cur = w
        else: cur = (cur + ' ' + w).strip()
    rows.append(cur)
    it = [(who, Fi('Light', 54), 215, 'white'), (name, fit(name, lambda s: Fi('Black', s), 104, W - 110), 300, 'white')]
    return layer(it + [(r, fl, 380 + k * 50, (255, 240, 235)) for k, r in enumerate(rows)])

L = [layer([('Meet the Drinks of', T('Fredoka-SemiBold', 74), 300, 'white'),
            ('Christmas Present', fit('Christmas Present', lambda s: T('TitanOne-Regular', s), 150, W - 70), 420, 'white'),
            ('Three drinks. Three festive personalities.', T('Fredoka-Medium', 46), 545, 'white'),
            ("Which one's you?", T('Fredoka-Medium', 46), 607, 'white')]),
     card('The Grinch Before Coffee', 'OG COLD COFFEE', 'Cold heart, colder brew. Talk to him after the first sip.'),
     card('The Big Warm Hug', 'HOT CHOCOLATE', "Everyone's favourite. Fixes any bad day in one sip."),
     card('The Cheeky Elf', 'ORANGE ZEST LATTE', 'Zesty, spontaneous, a little bit naughty. Mostly nice.'),
     layer([('MISTLEBREW', T('TitanOne-Regular', 130), 330, 'white'), ("Which one's you?", T('Fredoka-SemiBold', 64), 450, 'white')])]
for k, l in enumerate(L): l.save(f'audio/../ovl_{k}.png')
# top shade so white text reads over the bokeh lights
g = np.zeros((H, W, 4), np.uint8); a = np.clip(1 - np.arange(H) / 760, 0, 1) ** 1.6 * 120; g[..., 0] = 70; g[..., 3] = a[:, None]
SHADE = Image.fromarray(g, 'RGBA')

def ease(x): x = min(max(x, 0), 1); return 1 - (1 - x) ** 3
dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', SRC, '-vf', f'scale={W}:{H}:flags=lanczos', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                        '-c:v', 'libx264', '-crf', '16', '-preset', 'slow', '-pix_fmt', 'yuv420p', 'audio/ad_video_noaudio.mp4'], stdin=subprocess.PIPE)
n = 0
while True:
    b = dec.stdout.read(W * H * 3)
    if len(b) < W * H * 3: break
    t = n / FPS; k = max(i for i in range(5) if CUTS[i] <= t + 1e-6); t0, t1 = CUTS[k], CUTS[k + 1]
    fr = Image.frombuffer('RGB', (W, H), b).convert('RGBA'); fr.alpha_composite(SHADE)
    din = ease((t - t0 - 0.15) / 0.45); dout = 1.0 if k == 4 else min(1, max(0, (t1 - t) / 0.18))
    al = din * dout
    if al > 0:
        ov = L[k].copy(); ov.putalpha(ov.getchannel('A').point(lambda v: int(v * al)))
        fr.alpha_composite(ov, (0, int(30 * (1 - din))))
    enc.stdin.write(fr.convert('RGB').tobytes()); n += 1
enc.stdin.close(); enc.wait(); print('frames', n)

# audio: music + soft whooshes into each cut + a little sparkle on the finale
sr = 48000; dur = 13.0; N = int(sr * dur)
mus = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', 'audio/music_el.mp3', '-ac', '2', '-ar', str(sr), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32).reshape(-1, 2)[:N]
out = np.zeros((N, 2), np.float32); out[:len(mus)] = mus * 0.9
rng = np.random.default_rng(7)
def whoosh(tc, ln=0.55, g=0.10):
    m = int(ln * sr); x = rng.standard_normal(m)
    X = np.fft.rfft(x); f = np.fft.rfftfreq(m, 1 / sr); X *= np.exp(-((f - 1400) / 1500) ** 2); x = np.fft.irfft(X, m)
    env = np.sin(np.linspace(0, np.pi, m)) ** 2 * np.linspace(0.4, 1, m); x = x / np.abs(x).max() * env * g
    s = int((tc - ln * 0.7) * sr); pan = np.linspace(0.2, 0.8, m)
    out[s:s + m, 0] += x * (1 - pan); out[s:s + m, 1] += x * pan
for c in CUTS[1:5]: whoosh(c)
def bell(tc, f0, g=0.05):
    m = int(1.4 * sr); tt = np.arange(m) / sr; x = sum(np.sin(2 * np.pi * f0 * h * tt) * np.exp(-tt * (3 + 2 * h)) / h for h in (1, 2.76, 5.4))
    s = int(tc * sr); out[s:s + m] += (x * g)[:, None][:N - s]
for i, f0 in enumerate((1568, 2093, 2637)): bell(11.05 + i * 0.09, f0)
pk = np.abs(out).max(); out /= max(pk / 0.89, 1)
open('audio/ad_mix.f32', 'wb').write(out.astype(np.float32).tobytes())
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(sr), '-ac', '2', '-i', 'audio/ad_mix.f32', '-af', 'loudnorm=I=-15:TP=-1.5', '-ar', '48000', 'audio/ad_audio_13s.wav'], check=True)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', 'audio/ad_video_noaudio.mp4', '-i', 'audio/ad_audio_13s.wav', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', 'ad_final.mp4'], check=True)
print('ok')
