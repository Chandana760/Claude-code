"""Storyboard v2: the carousel ad built from the user's 4 cards (15 s, 5 beats), 9:16 frames on one sheet."""
from PIL import Image, ImageDraw, ImageFont
import math
F = lambda w, s: ImageFont.truetype(f'/usr/share/fonts/opentype/inter/Inter-{w}.otf', s)
T = lambda n, s: ImageFont.truetype(f'fonts/{n}.ttf', s)
FW, FH = 342, 608
Y = (255, 230, 120)
def frame(p): return Image.open(p).convert('RGB').resize((FW, FH), Image.LANCZOS)
def arrow(d, a, b, w=5):
    d.line([a, b], fill=Y, width=w); g = math.atan2(b[1] - a[1], b[0] - a[0])
    for s in (2.6, -2.6): d.line([b, (b[0] + 16 * math.cos(g + s), b[1] + 16 * math.sin(g + s))], fill=Y, width=w)
def push(d):
    m = 0.12; b = (FW * m, FH * m, FW * (1 - m), FH * (1 - m))
    for k in range(0, 4):
        x0, y0, x1, y1 = b; pts = [((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))][k]
        n = int(math.dist(*pts) // 14)
        for j in range(0, n, 2):
            a = (pts[0][0] + (pts[1][0] - pts[0][0]) * j / n, pts[0][1] + (pts[1][1] - pts[0][1]) * j / n)
            c = (pts[0][0] + (pts[1][0] - pts[0][0]) * (j + 1) / n, pts[0][1] + (pts[1][1] - pts[0][1]) * (j + 1) / n); d.line([a, c], fill=Y, width=3)
def swipe(d): arrow(d, (FW - 20, FH * 0.93), (30, FH * 0.93), 6)
# finale mock: the three drinks side by side + logo
fin = Image.new('RGB', (1080, 1920), (130, 4, 14))
for n, p in enumerate(('plate_og_cold_coffee.png', 'plate_hot_chocolate.png', 'plate_orange_zest_latte.png')):
    im = Image.open(p).convert('RGB').crop((150, 750, 930, 1920)).resize((360, 540)); fin.paste(im, (n * 360, 760))
fd = ImageDraw.Draw(fin)
fd.text((540, 420), 'MISTLEBREW', font=T('TitanOne-Regular', 130), fill='white', anchor='mm')
fd.text((540, 560), "Which one's you?", font=T('Fredoka-SemiBold', 70), fill='white', anchor='mm')
for n, name in enumerate(('OG COLD COFFEE', 'HOT CHOCOLATE', 'ORANGE ZEST LATTE')):
    fd.text((180 + n * 360, 1350), name, font=F('Black', 30), fill='white', anchor='mm')
fin.save('card_finale_mock.png')
BEATS = [
    ('INTRO: CHRISTMAS PRESENT', '0:00 – 0:03.0', 'card_intro.png', push, 'Slow push-in. Snow falls, candles flicker, elf and reindeer stay still.',
     'Pop-in: "Meet the Drinks of" then "Christmas Present" bounces in, then "Three drinks. Three festive personalities. Which one\'s you?"', 'Sleigh bells + jingle starts'),
    ('ORANGE ZEST LATTE', '0:03.0 – 0:06.2', 'card_orange_zest_latte.png', push, 'Swipe in from right. Slow push-in on the glass; tree lights twinkle, gold stars glint.',
     'Slide-up: The Cheeky Elf / ORANGE ZEST LATTE / Zesty, spontaneous, a little bit naughty. Mostly nice.', 'Whoosh + sparkle chime'),
    ('HOT CHOCOLATE', '0:06.2 – 0:09.4', 'card_hot_chocolate.png', push, 'Swipe in. Steam rises from the mug, snow sparkles on the velvet sack, slow push-in.',
     'Slide-up: The Big Warm Hug / HOT CHOCOLATE / Everyone\'s favourite. Fixes any bad day in one sip.', 'Whoosh + soft steam'),
    ('OG COLD COFFEE', '0:09.4 – 0:12.6', 'card_og_cold_coffee.png', push, 'Swipe in. Candle flickers, light glints down the cold glass, slow push-in.',
     'Slide-up: The Grinch Before Coffee / OG COLD COFFEE / Cold heart, colder brew. Talk to him after the first sip.', 'Whoosh + ice clink'),
    ('FINALE: WHICH ONE\'S YOU?', '0:12.6 – 0:15.0', 'card_finale_mock.png', None, 'The three drink clips slide in side by side (made in edit from clips 2–4), soft sparkle burst.',
     'MISTLEBREW logo + "Which one\'s you?" + the three names (the logo Alex later wants moved 3 px)', 'Bells swell + logo chime'),
]
CW, CH, PAD, TOP = 400, 900, 24, 150
W = 5 * CW + 6 * PAD; H = TOP + CH + 2 * PAD
sheet = Image.new('RGB', (W, H), (24, 18, 22)); d = ImageDraw.Draw(sheet)
d.text((PAD, 28), 'MISTLEBREW — MEET THE DRINKS OF CHRISTMAS PRESENT  ·  carousel ad', font=F('Black', 42), fill='white')
d.text((PAD, 88), '15 s · 4 OpenArt image-to-video clips (from the text-free plates) + type, swipes and sound added in edit · yellow = camera move / swipe',
       font=F('Medium', 22), fill=(220, 200, 200))
def wrap(t, f, w):
    out, cur = [], ''
    for x in t.split():
        if d.textlength(cur + ' ' + x, font=f) > w and cur: out.append(cur); cur = x
        else: cur = (cur + ' ' + x).strip()
    return out + [cur]
for n, (title, tm, p, move, cam, text, snd) in enumerate(BEATS):
    x = PAD + n * (CW + PAD); y = TOP
    d.rounded_rectangle((x, y, x + CW, y + CH), 14, fill=(40, 30, 36))
    fr = frame(p); dd = ImageDraw.Draw(fr)
    if move: move(dd)
    if 0 < n: swipe(dd)
    sheet.paste(fr, (x + (CW - FW) // 2, y + 14))
    d.ellipse((x + 14, y + 22, x + 62, y + 70), fill=(200, 20, 40)); d.text((x + 38, y + 46), str(n + 1), font=F('Black', 28), fill='white', anchor='mm')
    ty = y + FH + 26
    d.text((x + 16, ty), title, font=F('Black', 19), fill=Y); ty += 28
    d.text((x + 16, ty), tm, font=F('Bold', 18), fill='white'); ty += 30
    for lab, body, col in (('CAMERA', cam, (235, 235, 235)), ('TEXT', text, (255, 190, 190)), ('SOUND', snd, (190, 220, 255))):
        for ln in wrap(f'{lab}: {body}', F('Medium', 15), CW - 32): d.text((x + 16, ty), ln, font=F('Medium', 15), fill=col); ty += 20
        ty += 6
sheet.save('storyboard_v2.jpg', quality=92); print(sheet.size)
