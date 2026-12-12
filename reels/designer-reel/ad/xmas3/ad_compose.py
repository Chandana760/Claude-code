"""v2: camera moves (push-ins, punch-ins, whip-zoom cuts), light sweeps, snow, flash burst, light-up finale.
OpenArt ad video (clips/openart_full.mp4, 13 s) + card text in the card fonts + music + soft whooshes -> ad_final.mp4 (1080x1920, 24 fps).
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
def smooth(x): x = min(max(x, 0), 1); return x * x * (3 - 2 * x)
rng = np.random.default_rng(3)
# per shot: (scale at start, scale at end, anchor x, anchor y as fraction of the frame)
CAM = [(1.00, 1.12, 0.50, 0.62),    # intro: slow push-in, drifting down onto the elf and gifts
       (1.16, 1.02, 0.50, 0.42),    # cold coffee: punches in, settles, keeps drifting in on the glass
       (1.00, 1.18, 0.50, 0.40),    # hot chocolate: slow macro move-in onto the mug and steam
       (1.20, 1.03, 0.50, 0.45),    # orange zest latte: bursts in on a flash
       (1.10, 1.00, 0.50, 0.55)]    # finale: pulls back to the full line-up while the light comes up
def cam_scale(k, u, D):
    s0, s1, ax, ay = CAM[k]
    if k in (1, 3): s = s1 + (s0 - s1) * (1 - ease(u / 0.6)) - 0.04 * smooth(u / D)   # punch then settle
    else: s = s0 + (s1 - s0) * smooth(u / D)
    return s, ax, ay
def zoom(img, s, ax, ay):
    w, h = int(W / s), int(H / s); x0 = int(min(max(ax * W - w / 2, 0), W - w)); y0 = int(min(max(ay * H - h / 2, 0), H - h))
    return img.crop((x0, y0, x0 + w, y0 + h)).resize((W, H), Image.BICUBIC)
def zoom_blur(img, amt, ax, ay, n=6):
    acc = np.zeros((H, W, 3), np.float32)
    for i in range(n): acc += np.asarray(zoom(img, 1 + amt * i / (n - 1), ax, ay), np.float32)
    return Image.fromarray((acc / n).astype(np.uint8))
# light sweep (packshot reveal / glint across the glass)
X, Y = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
DIAG = X * 0.94 + Y * 0.34
SWEEP = {1: (0.7, 1.5), 2: (1.0, 1.9), 3: (0.9, 1.7), 4: (0.6, 1.5)}   # shot: (start, end) in shot time
def sweep(arr, p):
    c = -500 + p * (W * 0.94 + H * 0.34 + 1000)
    band = np.exp(-((DIAG - c) / 110) ** 2)[..., None]; lum = arr.mean(2, keepdims=True) / 255
    return 255 - (255 - arr) * (1 - band * (0.18 + 0.30 * lum))
# snow: gentle fall all the way through, burst of snow + gold sparks from the latte on the flash (the reference's splash)
NS = 170; sx, sy = rng.uniform(0, W, NS), rng.uniform(0, H, NS); sz = rng.uniform(2, 7, NS); sv = sz * 28; sph = rng.uniform(0, 6.3, NS)
def burst(n, cx, cy, sp, seed):
    r = np.random.default_rng(seed); ang = r.uniform(-np.pi * 0.95, -np.pi * 0.05, n); v = r.uniform(*sp, n)
    return dict(x=cx, y=cy, vx=np.cos(ang) * v, vy=np.sin(ang) * v, sz=r.uniform(5, 15, n), gold=r.random(n) < 0.45)
BURSTS = {2: (burst(150, 540, 820, (600, 1600), 1), 0.0), 3: (burst(360, 540, 760, (900, 2700), 2), 0.0), 4: (burst(140, 540, 1050, (600, 1700), 3), 0.25)}
def star(d, x, y, r, c, a):
    d.polygon([(x, y - r * 2.2), (x + r * 0.45, y - r * 0.45), (x + r * 2.2, y), (x + r * 0.45, y + r * 0.45), (x, y + r * 2.2),
               (x - r * 0.45, y + r * 0.45), (x - r * 2.2, y), (x - r * 0.45, y - r * 0.45)], fill=c + (int(a),))
def particles(t, k, u):
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    y = (sy + sv * t) % (H + 40) - 20; x = sx + 18 * np.sin(t * 1.3 + sph)
    for i in range(NS): d.ellipse((x[i] - sz[i] / 2, y[i] - sz[i] / 2, x[i] + sz[i] / 2, y[i] + sz[i] / 2), fill=(255, 255, 255, int(110 + 18 * sz[i])))
    if k in BURSTS:
        b, t0 = BURSTS[k]; uu = u - t0
        if 0 <= uu < 2.2:
            drag = np.exp(-1.6 * uu); px = b['x'] + b['vx'] * (1 - drag) / 1.6; py = b['y'] + b['vy'] * (1 - drag) / 1.6 + 0.5 * 900 * uu ** 2
            fade = max(0, 1 - uu / 2.2) * 255
            for i in range(len(px)):
                if b['gold'][i]: star(d, px[i], py[i], b['sz'][i] * 0.6, (255, 214, 120), fade)
                else: d.ellipse((px[i] - b['sz'][i] / 2, py[i] - b['sz'][i] / 2, px[i] + b['sz'][i] / 2, py[i] + b['sz'][i] / 2), fill=(255, 255, 255, int(fade)))
    if k == 4:   # twinkles around the line-up
        for i, (tx, ty) in enumerate(((210, 760), (880, 700), (330, 1180), (760, 1080), (560, 640), (950, 1300))):
            a = max(0, np.sin(t * 4 + i * 1.7)) ** 3 * 255 * smooth((u - 0.4) / 0.4)
            if a > 5: star(d, tx, ty, 7, (255, 236, 180), a)
    return lay.filter(ImageFilter.GaussianBlur(1.1))
dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', SRC, '-vf', f'scale={W}:{H}:flags=lanczos', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                        '-c:v', 'libx264', '-crf', '16', '-preset', 'slow', '-pix_fmt', 'yuv420p', 'audio/ad_video_noaudio.mp4'], stdin=subprocess.PIPE)
n = 0
while True:
    b = dec.stdout.read(W * H * 3)
    if len(b) < W * H * 3: break
    t = n / FPS; k = max(i for i in range(5) if CUTS[i] <= t + 1e-6); t0, t1 = CUTS[k], CUTS[k + 1]; u, D = t - t0, t1 - t0
    src = Image.frombuffer('RGB', (W, H), b).copy()
    s, ax, ay = cam_scale(k, u, D)
    wb_in = max(0, 1 - u / (4 / FPS)) if k > 0 else 0; wb_out = max(0, 1 - (t1 - t) / (4 / FPS)) if k < 4 else 0   # whip zoom over the cut
    if wb_out > 0: s *= 1 + 0.10 * wb_out ** 2
    fr = zoom(src, s, ax, ay)
    amt = 0.10 * max(wb_in, wb_out)
    if amt > 0.005: fr = zoom_blur(fr, amt, ax, ay)
    arr = np.asarray(fr, np.float32)
    if k in SWEEP and SWEEP[k][0] <= u <= SWEEP[k][1]: arr = sweep(arr, (u - SWEEP[k][0]) / (SWEEP[k][1] - SWEEP[k][0]))
    if k == 4: arr = arr * (0.35 + 0.65 * smooth(u / 0.7))                       # light comes up on the line-up (reference packshot)
    if k == 3 and u < 0.35: arr = arr + (255 - arr) * (0.9 * (1 - u / 0.35) ** 1.5)  # white flash into the burst (reference flash)
    if k == 0 and u < 0.4: arr = arr * (u / 0.4)                                  # opens from black
    fr = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).convert('RGBA')
    fr.alpha_composite(particles(t, k, u)); fr.alpha_composite(SHADE)
    din = ease((u - 0.15) / 0.45); dout = 1.0 if k == 4 else min(1, max(0, (t1 - t) / 0.18))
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
for i, f0 in enumerate((2349, 2794, 3136, 3520)): bell(8.0 + i * 0.06, f0, 0.035)   # sparkle on the flash burst
pk = np.abs(out).max(); out /= max(pk / 0.89, 1)
open('audio/ad_mix.f32', 'wb').write(out.astype(np.float32).tobytes())
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(sr), '-ac', '2', '-i', 'audio/ad_mix.f32', '-af', 'loudnorm=I=-15:TP=-1.5', '-ar', '48000', 'audio/ad_audio_13s.wav'], check=True)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', 'audio/ad_video_noaudio.mp4', '-i', 'audio/ad_audio_13s.wav', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', 'ad_final.mp4'], check=True)
print('ok')
