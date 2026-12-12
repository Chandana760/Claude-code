"""Shot board: reference shot (left) next to our shot (right), every shot in order, with camera, transition and line."""
import json, os, sys, glob
from PIL import Image, ImageDraw, ImageFont
S, ep, outp = sys.argv[1], sys.argv[2], sys.argv[3]
J = json.load(open(os.path.join(ep, 'lines.json'))); L = J['lines']; ad = J['ad']
st = sorted(glob.glob(S + '/st2/t*.jpg'))
F = lambda w, s: ImageFont.truetype(f'/usr/share/fonts/opentype/inter/Inter-{w}.otf', s)
PW, PH = 210, 373
REF = {0: 1.2, 1: 3.1, 2: 6.0, 3: 8.6, 4: 23.5, 5: 25.6, 6: 27.8, 7: 30.5, 9: 34.0, 10: 36.3, 11: 38.5}
CAM = {'wide': 'WIDE front: desk, monitor left, Claude right, she types', 'claude': 'CLAUDE close-up at desk level',
       'maya2': 'MAYA close-up (no phone)', 'maya': 'MAYA close-up holding the phone', 'wide2': 'END WIDE, slow pull-back'}
TR = {0: 'opens on wide', 1: 'hard cut', 2: 'hard cut', 3: 'hard cut, then wide flash into the ad', 4: 'hard cut out of the ad',
      5: 'hard cut', 6: 'hard cut, she picks up the phone', 7: 'hard cut', 8: 'hard cut (NEW shot, no reference)', 9: 'hard cut',
      10: 'hard cut', 11: 'hard cut, phone down, she types (NEW end)'}
cells = []
def ours(i): return Image.open(st[i]).convert('RGB')
for i, l in enumerate(L):
    if i == 4:
        A = os.path.join(ep, 'ad', 'xmas3')
        for k, (r, c, lab) in enumerate(((12, 'card_intro.png', 'AD 1 intro: Meet the Drinks of Christmas Present'), (16, 'card_orange_zest_latte.png', 'AD 2 ORANGE ZEST LATTE'),
                                         (20, 'card_hot_chocolate.png', 'AD 3 HOT CHOCOLATE'), (None, 'card_og_cold_coffee.png', 'AD 4 OG COLD COFFEE'),
                                         (None, 'card_finale_mock.png', 'AD 5 finale: MISTLEBREW + Which one\'s you?'))):
            t0 = ad[0] + (0, 3.0, 6.2, 9.4, 12.6)[k]
            cells.append((Image.open(f'{S}/refst/r{r}.jpg') if r else None, Image.open(os.path.join(A, c)).convert('RGB'), f'{t0:4.1f}s', lab,
                          'swipe left + whoosh' if k else 'cut into the ad', 'push-in, snow / steam / sparkle, text pops in'))
    who = 'HER' if l['who'] == 'M' else 'CLAUDE'
    r = REF.get(i)
    cells.append((Image.open(f'{S}/refst/r{r}.jpg') if r is not None else None, ours(i), f"{l['t'] - 0.2:4.1f}s", f'{who}: {l["text"]}', TR[i], CAM[l['shot']]))
cols = 4; CW = 2 * PW + 30; CH = PH + 150
rows = (len(cells) + 1 + cols - 1) // cols
W = cols * CW + (cols + 1) * 16; H = 130 + rows * (CH + 16)
B = Image.new('RGB', (W, H), (20, 16, 24)); d = ImageDraw.Draw(B)
d.text((16, 22), 'THE DESIGNER IS ON LEAVE: SHOT BOARD (reference left · ours right)', font=F('Black', 34), fill='white')
d.text((16, 72), f'{J["duration"]:.1f} s · 12 dialogue shots + 15 s ad · same desk, monitor, keyboard, mug, sticky notes and phone as the mom reel · your Maya, your Claude, purple night city',
       font=F('Medium', 19), fill=(215, 200, 225))
def wrap(t, f, w):
    out, cur = [], ''
    for x in t.split():
        if d.textlength(cur + ' ' + x, font=f) > w and cur: out.append(cur); cur = x
        else: cur = (cur + ' ' + x).strip()
    return out + [cur]
for n, (ri, oi, tm, line, tr, cam) in enumerate(cells):
    x = 16 + (n % cols) * (CW + 16); y = 130 + (n // cols) * (CH + 16)
    d.rounded_rectangle((x, y, x + CW, y + CH), 12, fill=(38, 30, 44))
    if ri: B.paste(ri.resize((PW, PH)), (x + 10, y + 10))
    else:
        d.rectangle((x + 10, y + 10, x + 10 + PW, y + 10 + PH), fill=(55, 45, 60)); d.text((x + 10 + PW // 2, y + 10 + PH // 2), 'no reference\n(new)', font=F('Bold', 18), fill=(200, 190, 210), anchor='mm', align='center')
    B.paste(oi.resize((PW, PH)), (x + 20 + PW, y + 10))
    d.rounded_rectangle((x + 16, y + 16, x + 62, y + 44), 8, fill=(200, 30, 60)); d.text((x + 39, y + 30), str(n + 1), font=F('Black', 18), fill='white', anchor='mm')
    ty = y + PH + 18
    d.text((x + 10, ty), f'{tm}  ·  {cam}', font=F('Bold', 14), fill=(255, 220, 120)); ty += 22
    d.text((x + 10, ty), f'TRANSITION: {tr}', font=F('Medium', 14), fill=(180, 215, 255)); ty += 22
    for ln in wrap(line, F('SemiBold', 15), CW - 20)[:4]: d.text((x + 10, ty), ln, font=F('SemiBold', 15), fill='white'); ty += 20
n = len(cells); x = 16 + (n % cols) * (CW + 16); y = 130 + (n // cols) * (CH + 16)
d.rounded_rectangle((x, y, x + CW, y + CH), 12, fill=(38, 30, 44)); ty = y + 16
for ln in ['PROPS & DESK (same as the mom reel)', '• desk height and depth as approved', '• monitor left with code lines', '• keyboard in front of her', '• white mug + saucer, yellow sticky note',
           '• Claude (orange, boxy) right side', '• same phone as the mom reel,', '  in hand on lines 7–10', '• window: purple night city lights', '• no rain', '',
           'Reference ad (teal can) is replaced', 'by the MistleBrew Christmas', 'drinks carousel (15 s)']:
    d.text((x + 14, ty), ln, font=F('Bold' if ty == y + 16 else 'Medium', 16), fill=(255, 220, 120) if ty == y + 16 else (230, 225, 235)); ty += 26
B.save(outp, quality=90); print(B.size, len(cells))
