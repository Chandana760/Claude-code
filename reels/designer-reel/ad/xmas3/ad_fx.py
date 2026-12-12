"""Ad v3: the OpenArt video (clips/openart_full.mp4, 13 s) with real transitions and camera movement -> ad_final.mp4 (1080x1920, 24 fps)
+ audio/ad_audio_13s.wav (music + a whoosh designed for each transition + bells).

Every shot: zoom matched to the reference ad (hero push-in, macro creep, crash zoom, locked-off packshot), light handheld float, falling snow, drifting warm light leak, light sweep across the glass.
Transitions (each about 0.33 s across the cut, motion-blurred):
  intro -> cold coffee      ZOOM-THROUGH  (dives into the frame, comes out of the next one) + warm flash
  cold coffee -> hot choc   WHIP PAN      (both shots slide left, horizontal motion blur)
  hot choc -> latte         SPIN WHIP     (rotates out, white flash, rotates in) + snow/sparkle burst out of the glass
  latte -> finale           WHIP UP       (vertical whip, motion blur) + light-up reveal on the line-up
Text is kinetic (name pops with overshoot, lines rise in) and leaves with its shot through the transition."""
import subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H, FPS = 1080, 1920, 24
SRC = 'clips/openart_full.mp4'
CUTS = [0.0, 2.0, 5.0, 8.0, 10.958, 13.0]       # measured shot boundaries in the OpenArt video
CF = [int(round(c * FPS)) for c in CUTS]          # cut frames: 0, 48, 120, 192, 263, 312
TR = 4                                            # transition frames on each side of a cut
KIND = {1: 'zoom', 2: 'whip_x', 3: 'spin', 4: 'whip_y'}
Fi = lambda w, s: ImageFont.truetype(f'/usr/share/fonts/opentype/inter/Inter-{w}.otf', s)
T = lambda n, s: ImageFont.truetype(f'fonts/{n}.ttf', s)
_d = ImageDraw.Draw(Image.new('L', (1, 1)))

# ---------- text: one RGBA sprite per element, animated separately ----------
def sprite(t, f, fill):
    l, tp, r, b = _d.textbbox((0, 0), t, font=f); w, h = r - l + 40, b - tp + 40
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); sh = im.copy()
    ImageDraw.Draw(sh).text((20 - l, 24 - tp), t, font=f, fill=(60, 0, 8, 210)); sh = sh.filter(ImageFilter.GaussianBlur(8))
    ImageDraw.Draw(im).text((20 - l, 20 - tp), t, font=f, fill=fill); sh.alpha_composite(im); return sh
def fit(t, fam, size, maxw):
    while _d.textlength(t, font=fam(size)) > maxw: size -= 2
    return fam(size)
def wrap(line, f, maxw):
    rows, cur = [], ''
    for w in line.split():
        if _d.textlength(cur + ' ' + w, font=f) > maxw and cur: rows.append(cur); cur = w
        else: cur = (cur + ' ' + w).strip()
    return rows + [cur]
def balance(line, f):
    """two even lines (no lone word on the second)"""
    ws = line.split()
    return min(([' '.join(ws[:k]), ' '.join(ws[k:])] for k in range(1, len(ws))), key=lambda r: max(_d.textlength(x, font=f) for x in r))
def card(who, name, line):     # (sprite, centre y, role)
    fl = Fi('SemiBold', 37)     # inside the Instagram grid (y >= 285), below the Reels header
    return [(sprite(who, Fi('Light', 50), 'white'), 308, 'who'), (sprite(name, fit(name, lambda s: Fi('Black', s), 100, W - 110), 'white'), 388, 'name')] + \
           [(sprite(r, fl, (255, 240, 235)), 460 + k * 44, 'line') for k, r in enumerate(balance(line, fl))]
TEXT = [[(sprite('Meet the Drinks of', T('Fredoka-SemiBold', 74), 'white'), 300, 'who'),
         (sprite('Christmas Present', fit('Christmas Present', lambda s: T('TitanOne-Regular', s), 150, W - 70), 'white'), 420, 'name'),
         (sprite('Three drinks. Three festive personalities.', T('Fredoka-Medium', 46), 'white'), 545, 'line'),
         (sprite("Which one's you?", T('Fredoka-Medium', 46), 'white'), 607, 'line')],
        card('The Grinch Before Coffee', 'OG COLD COFFEE', 'Cold heart, colder brew. Talk to him after the first sip.'),
        card('The Big Warm Hug', 'HOT CHOCOLATE', "Everyone's favourite. Fixes any bad day in one sip."),
        card('The Cheeky Elf', 'ORANGE ZEST LATTE', 'Zesty, spontaneous, a little bit naughty. Mostly nice.'),
        [(sprite('MISTLEBREW', T('TitanOne-Regular', 130), 'white'), 330, 'name'), (sprite("Which one's you?", T('Fredoka-SemiBold', 64), 'white'), 450, 'line')]]
def ease(x): x = min(max(x, 0), 1); return 1 - (1 - x) ** 3
def smooth(x): x = min(max(x, 0), 1); return x * x * (3 - 2 * x)
def back(x):   # overshoot pop
    x = min(max(x, 0), 1); c = 1.9; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
def draw_text(fr, k, u):
    delay0 = 0.55 if k == 4 else 0.12
    for n, (sp, cy, role) in enumerate(TEXT[k]):
        d = delay0 + {'who': 0.0, 'name': 0.10, 'line': 0.28 + 0.06 * n}[role]; p = (u - d) / 0.42
        if p <= 0: continue
        a = smooth(p * 1.6)
        if role == 'name':
            s = 0.55 + 0.45 * back(p); im = sp.resize((max(1, int(sp.width * s)), max(1, int(sp.height * s))), Image.BICUBIC); dx, dy = 0, 0
        elif role == 'who': im = sp; dx, dy = int(-60 * (1 - ease(p))), 0
        else: im = sp; dx, dy = 0, int(34 * (1 - ease(p)))
        if a < 1: im = im.copy(); im.putalpha(im.getchannel('A').point(lambda v: int(v * a)))
        fr.alpha_composite(im, (W // 2 - im.width // 2 + dx, cy - im.height // 2 + dy))

# ---------- camera ----------
# per shot, following the zoom measured in the reference ad (optical flow, 9.2-22.3 s):
#   hero push-in ~+6.5 %/s, macro creep ~+1.4 %/s, crash zoom on the splash (+12 % in 0.5 s, easing to ~1.42x), locked-off packshot
# (profile, scale start, scale end, zoom centre x, y as fraction of the frame, roll start, roll end)
CAM = [('push', 1.00, 1.14, 0.50, 0.62, -0.5, 0.4),     # intro: steady hero push-in toward the elf and gifts
       ('push', 1.00, 1.16, 0.50, 0.20, 0.5, -0.4),     # cold coffee: steady push-in, centred high so the foam stays clear of the text
       ('creep', 1.22, 1.30, 0.50, 0.55, -0.3, 0.3),    # hot chocolate: tight on the mug and steam, slow macro creep
       ('crash', 1.00, 1.42, 0.50, 0.45, 0.0, 0.0),     # latte: crash zoom into the foam with the burst (the reference splash)
       ('lock', 1.00, 1.00, 0.50, 0.50, 0.0, 0.0)]      # finale: locked off, the light does the work (reference packshot)
def camera(img, k, u, D, t):
    prof, s0, s1, ax, ay, r0, r1 = CAM[k]; x = min(max(u / D, 0), 1)
    if prof == 'crash': x = 1 - (1 - x) ** 2.6                  # fast first half-second, then easing
    elif prof == 'push': x = x * (1.12 - 0.12 * x)              # constant speed, easing only at the very end
    s = s0 * (s1 / s0) ** x
    roll = r0 + (r1 - r0) * smooth(u / D)
    hand = 0.0 if prof == 'lock' else 1.0
    hx = hand * (4 * np.sin(t * 1.13) + 2 * np.sin(t * 2.71 + 1)); hy = hand * (3 * np.sin(t * 0.91 + 2) + 1.5 * np.sin(t * 2.3))   # light handheld float
    return affine(img, *cover(s, roll, ax * W + hx, ay * H + hy), roll_given=True)
def cover(s, deg, cx, cy):
    """grow the zoom just enough and keep the centre inside, so a rolled / moved frame never shows an edge"""
    a = np.deg2rad(abs(deg)); c, sn = np.cos(a), np.sin(a)
    s = max(s, 1.01 * max((W * c + H * sn) / W, (W * sn + H * c) / H))
    hw, hh = W / (2 * s), H / (2 * s); fw, fh = hw * c + hh * sn, hw * sn + hh * c
    return s, deg, min(max(cx, fw + 1), W - fw - 1), min(max(cy, fh + 1), H - fh - 1)
def affine(img, s, deg, cx, cy, tx=0, ty=0, roll_given=False):
    """zoom s and roll deg about (cx, cy) (source coords), then shift by (tx, ty) on screen; fills the frame (s >= ~1.04 covers a 2 deg roll)"""
    a = np.deg2rad(deg); ca, sa = np.cos(a) / s, np.sin(a) / s
    # output (x, y) -> source: centre on screen maps to (cx, cy)
    ox, oy = W / 2 + tx, H / 2 + ty
    A = (ca, sa, cx - ca * ox - sa * oy, -sa, ca, cy + sa * ox - ca * oy)
    return img.transform((W, H), Image.AFFINE, A, resample=Image.BICUBIC, fillcolor=(120, 10, 20))

# ---------- effects ----------
X, Y = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
DIAG = X * 0.94 + Y * 0.34
SWEEP = {0: (0.9, 1.7), 1: (0.9, 1.8), 2: (1.2, 2.1), 3: (1.0, 1.9), 4: (0.9, 1.8)}
def sweep(arr, p):
    c = -500 + p * (W * 0.94 + H * 0.34 + 1000)
    band = np.exp(-((DIAG - c) / 120) ** 2)[..., None]; lum = arr.mean(2, keepdims=True) / 255
    return 255 - (255 - arr) * (1 - band * (0.20 + 0.32 * lum))
def leak(arr, t, amt):
    """warm light leak drifting in from a corner (screen blend)"""
    cx = W * (0.85 + 0.25 * np.sin(t * 0.6)); cy = H * (0.10 + 0.08 * np.cos(t * 0.45))
    g = np.exp(-(((X - cx) / 520) ** 2 + ((Y - cy) / 700) ** 2))[..., None] * amt
    col = np.array([255, 150, 60], np.float32)
    return 255 - (255 - arr) * (1 - g * col / 255)
rng = np.random.default_rng(3)
NS = 190; sx, sy = rng.uniform(0, W, NS), rng.uniform(0, H, NS); sz = rng.uniform(2, 8, NS); sv = sz * 30; sph = rng.uniform(0, 6.3, NS)
def burst(n, cx, cy, sp, seed):
    r = np.random.default_rng(seed); ang = r.uniform(-np.pi * 0.95, -np.pi * 0.05, n); v = r.uniform(*sp, n)
    return dict(x=cx, y=cy, vx=np.cos(ang) * v, vy=np.sin(ang) * v, sz=r.uniform(5, 15, n), gold=r.random(n) < 0.45)
BURSTS = {1: (burst(110, 540, 700, (500, 1500), 4), 0.05), 2: (burst(150, 540, 820, (600, 1600), 1), 0.05),
          3: (burst(380, 540, 760, (900, 2800), 2), 0.0), 4: (burst(160, 540, 1050, (600, 1700), 3), 0.45)}
def star(d, x, y, r, c, a):
    d.polygon([(x, y - r * 2.2), (x + r * 0.45, y - r * 0.45), (x + r * 2.2, y), (x + r * 0.45, y + r * 0.45), (x, y + r * 2.2),
               (x - r * 0.45, y + r * 0.45), (x - r * 2.2, y), (x - r * 0.45, y - r * 0.45)], fill=c + (int(a),))
def particles(t, k, u):
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    y = (sy + sv * t) % (H + 40) - 20; x = sx + 20 * np.sin(t * 1.3 + sph)
    for i in range(NS): d.ellipse((x[i] - sz[i] / 2, y[i] - sz[i] / 2, x[i] + sz[i] / 2, y[i] + sz[i] / 2), fill=(255, 255, 255, int(100 + 18 * sz[i])))
    if k in BURSTS:
        b, t0 = BURSTS[k]; uu = u - t0
        if 0 <= uu < 2.2:
            drag = np.exp(-1.6 * uu); px = b['x'] + b['vx'] * (1 - drag) / 1.6; py = b['y'] + b['vy'] * (1 - drag) / 1.6 + 0.5 * 900 * uu ** 2
            fade = max(0, 1 - uu / 2.2) * 255
            for i in range(len(px)):
                if b['gold'][i]: star(d, px[i], py[i], b['sz'][i] * 0.6, (255, 214, 120), fade)
                else: d.ellipse((px[i] - b['sz'][i] / 2, py[i] - b['sz'][i] / 2, px[i] + b['sz'][i] / 2, py[i] + b['sz'][i] / 2), fill=(255, 255, 255, int(fade)))
    if k == 4:
        for i, (tx, ty) in enumerate(((210, 760), (880, 700), (330, 1180), (760, 1080), (560, 640), (950, 1300))):
            a = max(0, np.sin(t * 4 + i * 1.7)) ** 3 * 255 * smooth((u - 0.5) / 0.4)
            if a > 5: star(d, tx, ty, 8, (255, 236, 180), a)
    return lay.filter(ImageFilter.GaussianBlur(1.1))
g = np.zeros((H, W, 4), np.uint8); g[..., 0] = 70; g[..., 3] = (np.clip(1 - np.arange(H) / 760, 0, 1) ** 1.6 * 120)[:, None]
SHADE = Image.fromarray(g, 'RGBA')

# ---------- one finished shot frame (camera + grade + particles + text), before transitions ----------
print('decoding'); raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', SRC, '-vf', f'scale={W}:{H}:flags=lanczos', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
SRCF = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3); NF = len(SRCF); print('frames', NF)
_cache = {}
def shot_frame(k, f):
    """shot k at source frame f (f may run past the shot: the shot's own frames are clamped, its motion keeps going)"""
    key = (k, f)
    if key in _cache: return _cache[key]
    t = f / FPS; u = t - CUTS[k]; D = CUTS[k + 1] - CUTS[k]
    src = Image.fromarray(SRCF[min(max(f, CF[k]), CF[k + 1] - 1)])
    fr = camera(src, k, u, D, t); arr = np.asarray(fr, np.float32)
    a0, a1 = SWEEP[k]
    if a0 <= u <= a1: arr = sweep(arr, (u - a0) / (a1 - a0))
    arr = leak(arr, t, 0.22 + 0.10 * np.sin(t * 0.8))
    if k == 4: arr = arr * (0.5 + 0.5 * smooth(u / 0.7))
    if k == 0 and u < 0.4: arr = arr * max(0, u / 0.4)
    fr = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).convert('RGBA')
    fr.alpha_composite(particles(t, k, u)); fr.alpha_composite(SHADE); draw_text(fr, k, u)
    out = np.asarray(fr.convert('RGB'), np.float32)
    if len(_cache) > 24: _cache.clear()
    _cache[key] = out; return out

# ---------- transitions ----------
def radial_blur(arr, amt, n=14):
    im = Image.fromarray(arr.astype(np.uint8)); acc = np.zeros_like(arr)
    for i in range(n): acc += np.asarray(affine(im, 1 + amt * i / (n - 1), 0, W / 2, H / 2), np.float32)
    return acc / n
def spin_blur(arr, deg, n=14):
    im = Image.fromarray(arr.astype(np.uint8)); acc = np.zeros_like(arr)
    for i in range(n): acc += np.asarray(affine(im, 1.0 + abs(deg) / 120, deg * (i / (n - 1) - 0.5), W / 2, H / 2), np.float32)
    return acc / n
def dir_blur(arr, dx, dy):
    for L, ax in ((int(abs(dx)), 1), (int(abs(dy)), 0)):
        if L < 2: continue
        pad = [(0, 0)] * 3; pad[ax] = (L // 2 + 1, L - L // 2); p = np.pad(arr, pad, mode='edge'); c = np.cumsum(p, axis=ax, dtype=np.float64)
        n = arr.shape[ax]; arr = ((np.take(c, np.arange(L, L + n), axis=ax) - np.take(c, np.arange(0, n), axis=ax)) / L).astype(np.float32)
    return arr
def shift(arr, dx, dy):
    return np.asarray(affine(Image.fromarray(arr.astype(np.uint8)), 1.0, 0, W / 2, H / 2, dx, dy), np.float32)
def flash(arr, a, col=(255, 255, 255)):
    return arr + (np.array(col, np.float32) - arr) * a

def frame(f):
    k = max(i for i in range(5) if CF[i] <= f)
    # inside a transition window around the cut at CF[c]?
    for c in (1, 2, 3, 4):
        if CF[c] - TR <= f < CF[c] + TR:
            p = (f - (CF[c] - TR) + 0.5) / (2 * TR)          # 0..1 across the transition, cut at 0.5
            out_ = shot_frame(c - 1, f) if f < CF[c] else shot_frame(c - 1, CF[c] - 1)
            in_ = shot_frame(c, f) if f >= CF[c] else shot_frame(c, CF[c])
            kind = KIND[c]
            if kind == 'zoom':
                if p < 0.5: q = p / 0.5; a = radial_blur(np.asarray(affine(Image.fromarray(out_.astype(np.uint8)), 1 + 1.2 * q ** 2, 0, W / 2, H * 0.45), np.float32), 0.35 * q)
                else: q = (1 - p) / 0.5; a = radial_blur(np.asarray(affine(Image.fromarray(in_.astype(np.uint8)), 1 + 0.6 * q ** 2, 0, W / 2, H / 2), np.float32), 0.30 * q)
                return flash(a, 0.55 * np.exp(-((p - 0.5) / 0.16) ** 2), (255, 220, 170))
            if kind == 'whip_x':
                e = smooth(p); off = -e * W
                A = shift(out_, off, 0); B = shift(in_, off + W, 0)
                m = (X < (W + off)).astype(np.float32)[..., None]   # out_ occupies x < W + off
                comp = A * m + B * (1 - m)
                return dir_blur(comp, 260 * np.sin(np.pi * p), 0)
            if kind == 'spin':
                if p < 0.5: q = p / 0.5; a = spin_blur(np.asarray(affine(Image.fromarray(out_.astype(np.uint8)), 1 + 0.25 * q, 28 * q ** 2, W / 2, H / 2), np.float32), 18 * q)
                else: q = (1 - p) / 0.5; a = spin_blur(np.asarray(affine(Image.fromarray(in_.astype(np.uint8)), 1 + 0.25 * q, -28 * q ** 2, W / 2, H / 2), np.float32), 18 * q)
                return flash(a, 0.78 * np.exp(-((p - 0.5) / 0.11) ** 2))
            if kind == 'whip_y':
                e = smooth(p); off = -e * H
                A = shift(out_, 0, off); B = shift(in_, 0, off + H)
                m = (Y < (H + off)).astype(np.float32)[..., None]
                comp = A * m + B * (1 - m)
                return flash(dir_blur(comp, 0, 420 * np.sin(np.pi * p)), 0.30 * np.exp(-((p - 0.5) / 0.18) ** 2), (255, 210, 150))
    return shot_frame(k, f)

enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                        '-c:v', 'libx264', '-crf', '16', '-preset', 'slow', '-pix_fmt', 'yuv420p', 'audio/ad_video_noaudio.mp4'], stdin=subprocess.PIPE)
for f in range(NF):
    enc.stdin.write(np.clip(frame(f), 0, 255).astype(np.uint8).tobytes())
    if f % 48 == 0: print('frame', f, flush=True)
enc.stdin.close(); enc.wait(); print('video done')

# ---------- audio: music + a whoosh designed for each transition + bells ----------
sr = 48000; N = int(sr * 13.0)
mus = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', 'audio/music_el.mp3', '-ac', '2', '-ar', str(sr), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32).reshape(-1, 2)[:N]
out = np.zeros((N, 2), np.float32); out[:len(mus)] = mus * 0.9
rs = np.random.default_rng(7)
def whoosh(tc, ln, g, f0, f1, pan0, pan1):
    """band-passed noise whose centre glides f0 -> f1, swelling into the cut at tc"""
    m = int(ln * sr); x = rs.standard_normal(m); y = np.zeros(m); seg = 2048
    for s in range(0, m, seg // 2):
        e = min(m, s + seg); c = f0 + (f1 - f0) * (s / m); X_ = np.fft.rfft(x[s:e] * np.hanning(e - s)); fr = np.fft.rfftfreq(e - s, 1 / sr)
        X_ *= np.exp(-((fr - c) / (0.8 * c)) ** 2); y[s:e] += np.fft.irfft(X_, e - s)
    env = np.clip(np.linspace(0, 1, m) / 0.7, 0, 1) ** 2 * np.clip((1 - np.linspace(0, 1, m)) / 0.3, 0, 1)
    y = y / np.abs(y).max() * env * g; s0 = int((tc - ln * 0.7) * sr); pan = np.linspace(pan0, pan1, m)
    out[s0:s0 + m, 0] += y * (1 - pan); out[s0:s0 + m, 1] += y * pan
def bell(tc, f0, g=0.05):
    m = int(1.4 * sr); tt = np.arange(m) / sr; x = sum(np.sin(2 * np.pi * f0 * h * tt) * np.exp(-tt * (3 + 2 * h)) / h for h in (1, 2.76, 5.4))
    s = int(tc * sr); out[s:s + m] += (x * g)[:, None][:N - s]
whoosh(CUTS[1], 0.60, 0.12, 500, 2600, 0.5, 0.5)     # zoom-through: rising
whoosh(CUTS[2], 0.45, 0.12, 1800, 900, 0.85, 0.15)   # whip pan: right to left
whoosh(CUTS[3], 0.55, 0.12, 900, 3000, 0.3, 0.7)     # spin
for i, f0 in enumerate((2349, 2794, 3136, 3520)): bell(CUTS[3] + i * 0.06, f0, 0.035)   # sparkle on the flash burst
whoosh(CUTS[4], 0.50, 0.11, 700, 1900, 0.5, 0.5)     # whip up
for i, f0 in enumerate((1568, 2093, 2637)): bell(11.05 + 0.25 + i * 0.09, f0)        # logo chime as the light comes up
pk = np.abs(out).max(); out /= max(pk / 0.89, 1)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(sr), '-ac', '2', '-i', '-', '-af', 'loudnorm=I=-15:TP=-1.5', '-ar', '48000', 'audio/ad_audio_13s.wav'], input=out.astype(np.float32).tobytes(), check=True)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', 'audio/ad_video_noaudio.mp4', '-i', 'audio/ad_audio_13s.wav', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', 'ad_final.mp4'], check=True)
print('ok')
