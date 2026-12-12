"""Preview of the drink name cards (type added in editing), on the reference images."""
from PIL import Image, ImageDraw, ImageFont
F = lambda w, s: ImageFont.truetype(f'/usr/share/fonts/opentype/inter/Inter-{w}.otf', s)
W, H = 540, 960
CARDS = [('ref/1_cold_coffee.png', 'The Grinch Before Coffee', 'OG COLD COFFEE', 'Cold heart, colder brew. Talk to him after the first sip.'),
         ('ref/2_hot_chocolate.png', 'The Big Warm Hug', 'HOT CHOCOLATE', "Everyone's favourite. Fixes any bad day in one sip."),
         ('ref/3_orange_zest_latte_clean.png', 'The Cheeky Elf', 'ORANGE ZEST LATTE', 'Zesty, spontaneous, a little bit naughty. Mostly nice.')]
out = Image.new('RGB', (3 * W + 4 * 20, H + 40), (24, 18, 22))
for n, (p, who, name, line) in enumerate(CARDS):
    im = Image.open(p).convert('RGB'); s = max(W / im.width, H / im.height); im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    im = im.crop(((im.width - W) // 2, im.height - H, (im.width - W) // 2 + W, im.height))
    top = Image.new('RGB', (W, 450), im.getpixel((W // 2, 40)))     # clean backdrop behind the type (reference copy hidden)
    mask = Image.linear_gradient('L').resize((W, 450)).point(lambda v: 255 if v < 215 else int(255 * (255 - v) / 40))
    im.paste(top, (0, 0), mask); d = ImageDraw.Draw(im)
    d.text((W // 2, 120), who, font=F('Light', 34), fill='white', anchor='mm')
    f = 62
    while d.textlength(name, font=F('Black', f)) > W - 50: f -= 2
    d.text((W // 2, 185), name, font=F('Black', f), fill='white', anchor='mm')
    words, cur, y = line.split(), '', 255
    for w in words + ['\0']:
        if w == '\0' or (d.textlength(cur + ' ' + w, font=F('SemiBold', 24)) > W - 90 and cur):
            d.text((W // 2, y), cur, font=F('SemiBold', 24), fill=(255, 240, 235), anchor='mm'); y += 32; cur = w if w != '\0' else ''
        else: cur = (cur + ' ' + w).strip()
    out.paste(im, (20 + n * (W + 20), 20))
out.save('name_cards_preview.jpg', quality=92); print(out.size)
