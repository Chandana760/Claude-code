"""The three drink cards as separate 1080x1920 images (same layout and fonts as name_cards_preview.jpg)."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont
F = lambda w, s: ImageFont.truetype(f'/usr/share/fonts/opentype/inter/Inter-{w}.otf', s)
def patch(im, box, dx, dy):
    """hide the screenshot's carousel dots: soft-edged copy of nearby texture over the box"""
    from PIL import ImageFilter
    x0, y0, x1, y1 = box; src = im.crop((x0 + dx, y0 + dy, x1 + dx, y1 + dy))
    m = Image.new('L', (x1 - x0, y1 - y0), 0); ImageDraw.Draw(m).rectangle((8, 8, x1 - x0 - 8, y1 - y0 - 8), fill=255)
    im.paste(src, (x0, y0), m.filter(ImageFilter.GaussianBlur(5)))
W, H, k = 1080, 1920, 2
CARDS = [('ref/1_cold_coffee.png', 'The Grinch Before Coffee', 'OG COLD COFFEE', 'Cold heart, colder brew. Talk to him after the first sip.', 'card_og_cold_coffee.png'),
         ('ref/2_hot_chocolate.png', 'The Big Warm Hug', 'HOT CHOCOLATE', "Everyone's favourite. Fixes any bad day in one sip.", 'card_hot_chocolate.png'),
         ('ref/3_orange_zest_latte_clean_2x.png', 'The Cheeky Elf', 'ORANGE ZEST LATTE', 'Zesty, spontaneous, a little bit naughty. Mostly nice.', 'card_orange_zest_latte.png')]
for p, who, name, line, out in CARDS:
    im = Image.open(p).convert('RGB'); s = max(W / im.width, H / im.height); im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    im = im.crop(((im.width - W) // 2, im.height - H, (im.width - W) // 2 + W, im.height))
    top = Image.new('RGB', (W, 450 * k), im.getpixel((W // 2, 80)))
    mask = Image.linear_gradient('L').resize((W, 450 * k)).point(lambda v: 255 if v < 215 else int(255 * (255 - v) / 40))
    im.paste(top, (0, 0), mask)
    if 'cold_coffee' in out:
        patch(im, (420, 1828, 660, 1878), 0, -48)
        im.paste(im.crop((0, 1868, W, 1896)), (0, 1892))   # dark screenshot edge at the bottom
    im.save(out.replace('card_', 'plate_')); d = ImageDraw.Draw(im)   # plate = same picture, no text (for OpenArt video)
    d.text((W // 2, 120 * k), who, font=F('Light', 34 * k), fill='white', anchor='mm')
    f = 62 * k
    while d.textlength(name, font=F('Black', f)) > W - 50 * k: f -= 2
    d.text((W // 2, 185 * k), name, font=F('Black', f), fill='white', anchor='mm')
    words, cur, y = line.split(), '', 255 * k
    for w in words + ['\0']:
        if w == '\0' or (d.textlength(cur + ' ' + w, font=F('SemiBold', 24 * k)) > W - 90 * k and cur):
            d.text((W // 2, y), cur, font=F('SemiBold', 24 * k), fill=(255, 240, 235), anchor='mm'); y += 32 * k; cur = w if w != '\0' else ''
        else: cur = (cur + ' ' + w).strip()
    im.save(out); print(out, im.size)
