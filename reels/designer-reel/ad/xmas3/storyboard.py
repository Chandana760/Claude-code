"""Storyboard sheet for the MistleBrew Christmas ad (15 s, 8 shots), framed 9:16 for the reel, from the user's reference images."""
from PIL import Image, ImageDraw, ImageFont
import math
F = lambda w, s: ImageFont.truetype(f'/usr/share/fonts/opentype/inter/Inter-{w}.otf', s)
from PIL import ImageFilter
R = {k: Image.open(f'ref/{k}.png').convert('RGB') for k in ('0_intro', '1_cold_coffee', '2_hot_chocolate', '3_latte_glass', '4_orange_latte_topping')}
_g = R['3_latte_glass']; _b = (120, 280, 250, 345); _g.paste(_g.crop(_b).filter(ImageFilter.GaussianBlur(9)), _b[:2])   # no third-party branding
FW, FH = 342, 608
def crop(img, cx, cy, w):
    h = w * 16 / 9; x0, y0 = cx - w / 2, cy - h / 2
    x0 = max(0, min(img.width - w, x0)); y0 = max(0, min(img.height - h, y0))
    return img.crop((int(x0), int(y0), int(x0 + w), int(y0 + h))).resize((FW, FH), Image.LANCZOS)
def dashed_rect(d, box, col, w=3, dash=14):
    x0, y0, x1, y1 = box
    for (a, b) in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
        L = math.dist(a, b); n = int(L // dash)
        for k in range(0, n, 2):
            p = (a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n); q = (a[0] + (b[0] - a[0]) * min(k + 1, n) / n, a[1] + (b[1] - a[1]) * min(k + 1, n) / n)
            d.line([p, q], fill=col, width=w)
def arrow(d, a, b, col, w=5):
    d.line([a, b], fill=col, width=w); ang = math.atan2(b[1] - a[1], b[0] - a[0])
    for s in (2.6, -2.6): d.line([b, (b[0] + 16 * math.cos(ang + s), b[1] + 16 * math.sin(ang + s))], fill=col, width=w)
def push_in(d, k=0.62):
    m = (1 - k) / 2; box = (FW * m, FH * m, FW * (1 - m), FH * (1 - m)); dashed_rect(d, box, (255, 230, 120))
    for (cx, cy), (ex, ey) in (((8, 8), (box[0], box[1])), ((FW - 8, 8), (box[2], box[1])), ((8, FH - 8), (box[0], box[3])), ((FW - 8, FH - 8), (box[2], box[3]))):
        arrow(d, (cx, cy), ((cx + ex) / 2, (cy + ey) / 2), (255, 230, 120), 4)
def pull_back(d):
    m = 0.2; box = (FW * m, FH * m, FW * (1 - m), FH * (1 - m)); dashed_rect(d, box, (255, 230, 120))
    for (cx, cy), (ex, ey) in (((box[0], box[1]), (10, 10)), ((box[2], box[1]), (FW - 10, 10)), ((box[0], box[3]), (10, FH - 10)), ((box[2], box[3]), (FW - 10, FH - 10))):
        arrow(d, (cx, cy), ((cx + ex) / 2, (cy + ey) / 2), (255, 230, 120), 4)
def orbit(d):
    c = (FW / 2, FH * 0.86); d.arc((c[0] - 130, c[1] - 40, c[0] + 130, c[1] + 40), 200, 340, fill=(255, 230, 120), width=5)
    e = (c[0] + 130 * math.cos(math.radians(340)), c[1] + 40 * math.sin(math.radians(340))); arrow(d, (e[0] - 14, e[1] - 10), e, (255, 230, 120), 5)
def track(d):
    arrow(d, (40, FH * 0.9), (FW - 40, FH * 0.9), (255, 230, 120), 6)
def tilt_up(d):
    arrow(d, (FW - 30, FH * 0.8), (FW - 30, FH * 0.25), (255, 230, 120), 6)
# shot 8: the three drinks together (mock-up from the three references)
s8 = Image.new('RGB', (FW, FH), (150, 10, 20))
for n, (k, cx, cy, w) in enumerate((('1_cold_coffee', 228, 430, 150), ('2_hot_chocolate', 230, 370, 180), ('3_latte_glass', 185, 330, 130))):
    t = crop(R[k], cx, cy, w).resize((FW // 3, FH // 3)); s8.paste(t, (n * FW // 3, FH // 2 - 40))
SHOTS = [
    ('CHRISTMAS PRESENT REVEAL', '0:00.0 – 0:01.8', crop(R['0_intro'], 235, 294, 330), push_in, 'Wide establishing: red backdrop, snow table, gifts, candles. Slow push-in.',
     'MEET THE DRINKS OF CHRISTMAS PRESENT / Three drinks. Three festive personalities. Which one\'s you?', 'Jingle bells in, soft snow sparkle'),
    ('THE CLASSIC ARRIVES', '0:01.8 – 0:03.4', crop(R['1_cold_coffee'], 230, 412, 210), push_in, 'Medium: tall glass centre among plaid gifts + candle. Push-in, warm glints on glass.',
     'The Grinch Before Coffee / OG CLASSIC COLD COFFEE / Cold heart, colder brew. Talk to him after the first sip.', 'Whoosh + ice clink'),
    ('COLD COFFEE DETAIL', '0:03.4 – 0:05.2', crop(R['1_cold_coffee'], 225, 380, 130), orbit, 'Extreme close-up: creamy foam, condensation beads. Gentle orbit around the glass.',
     '(no text, product moment)', 'Ice rattle, fizz of foam'),
    ('A LITTLE CHRISTMAS WARMTH', '0:05.2 – 0:07.0', crop(R['2_hot_chocolate'], 230, 396, 210), tilt_up, 'Wide: glass mug on red velvet sack, mini trees, candy cane. Slow tilt-up reveal.',
     'The Big Warm Hug / MARSHMALLOW HOT CHOCOLATE / Everyone\'s favourite. Fixes any bad day in one sip.', 'Whip-pan whoosh, soft pour'),
    ('THE CHOCOLATE HERO', '0:07.0 – 0:08.8', crop(R['2_hot_chocolate'], 215, 330, 120), push_in, 'Macro: marshmallows + cocoa dust, steam curling up. Slow creep closer.',
     '(no text, steam moment)', 'Gentle steam hiss, marshmallow squish'),
    ('THE MISCHIEVOUS ARRIVAL', '0:08.8 – 0:10.6', crop(R['3_latte_glass'], 180, 352, 178), track, 'Medium: SAME clear glass on white pedestal, orange slices, gold stars, mini tree. Side-track left to right.',
     'The Cheeky Elf / ORANGE ZEST LATTE / Zesty, spontaneous, a little bit naughty. Mostly nice.', 'Whoosh + sparkle chime'),
    ('ORANGE ZEST DETAIL', '0:10.6 – 0:12.8', crop(R['3_latte_glass'], 190, 340, 150), orbit, 'Close-up: coffee + orange-cream layers, latte-art top with dried orange wheel + zest. Slow orbit.',
     '(no text, layers moment)', 'Zest grate, twinkle'),
    ('THREE DRINKS, ONE CHRISTMAS', '0:12.8 – 0:15.0', s8, pull_back, 'Wide hero: all three on one red Christmas table, each in its own styling. Slow pull-back.',
     'MISTLEBREW logo / Which one\'s you?', 'Bells swell, logo chime'),
]
CW, CH, PAD, TOP = 400, 900, 24, 150
W = 4 * CW + 5 * PAD; H = TOP + 2 * CH + 3 * PAD
sheet = Image.new('RGB', (W, H), (24, 18, 22)); d = ImageDraw.Draw(sheet)
d.text((PAD, 30), 'MISTLEBREW — MEET THE DRINKS OF CHRISTMAS PRESENT', font=F('Black', 44), fill=(255, 255, 255))
d.text((PAD, 92), '15 s · 8 shots · shot 9:16 full-screen inside the reel · yellow = camera move (dashed box = end frame) · text overlays + sound added in edit',
       font=F('Medium', 22), fill=(220, 200, 200))
def wrap(t, font, w):
    out, cur = [], ''
    for word in t.split():
        if d.textlength(cur + ' ' + word, font=font) > w and cur: out.append(cur); cur = word
        else: cur = (cur + ' ' + word).strip()
    return out + [cur]
for n, (title, tm, img, move, action, text, sound) in enumerate(SHOTS):
    x = PAD + (n % 4) * (CW + PAD); y = TOP + (n // 4) * (CH + PAD)
    d.rounded_rectangle((x, y, x + CW, y + CH), 14, fill=(40, 30, 36))
    fr = img.copy(); move(ImageDraw.Draw(fr))
    if n == 6:   # topping reference for the Orange Zest Latte
        ins = R['4_orange_latte_topping'].resize((150, 100)); fr.paste(ins, (FW - 160, 10)); ImageDraw.Draw(fr).rectangle((FW - 160, 10, FW - 10, 110), outline=(255, 230, 120), width=3)
        ImageDraw.Draw(fr).text((FW - 85, 122), 'topping ref', font=F('Bold', 15), fill=(255, 230, 120), anchor='mm')
    sheet.paste(fr, (x + (CW - FW) // 2, y + 14))
    d.ellipse((x + 14, y + 22, x + 62, y + 70), fill=(200, 20, 40)); d.text((x + 38, y + 46), str(n + 1), font=F('Black', 28), fill='white', anchor='mm')
    ty = y + FH + 26
    d.text((x + 16, ty), title, font=F('Black', 20), fill=(255, 220, 120)); ty += 28
    d.text((x + 16, ty), tm, font=F('Bold', 18), fill=(255, 255, 255)); ty += 30
    for lab, body, col in (('CAMERA', action, (235, 235, 235)), ('TEXT', text, (255, 190, 190)), ('SOUND', sound, (190, 220, 255))):
        for k, ln in enumerate(wrap(f'{lab}: {body}', F('Medium', 15), CW - 32)):
            d.text((x + 16, ty), ln, font=F('Medium', 15), fill=col); ty += 20
        ty += 6
sheet.save('storyboard.jpg', quality=92); print(sheet.size)
