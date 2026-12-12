"""Intro: the reference intro picture without its text (plate_intro.png) + our headline (card_intro.png), 1080x1920."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
src = Image.open('ref/0_intro.png').convert('RGB'); a = np.asarray(src, float).copy(); H0, W0, _ = a.shape
lum = a.mean(2); m = (lum > 150) & (np.arange(H0)[:, None] < 215) & (a[..., 1] > 120)      # white headline text on the red backdrop
m = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5))) > 0
for y in range(H0):
    xs = np.where(m[y])[0]
    if len(xs):
        g = np.where(~m[y])[0]
        for c in range(3): a[y, xs, c] = np.interp(xs, g, a[y, g, c])
im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
band = im.crop((0, 0, W0, 240)).filter(ImageFilter.GaussianBlur(7))
fade = Image.linear_gradient('L').resize((W0, 240)).point(lambda v: 255 if v < 215 else int(255 * (255 - v) / 40))
im.paste(band, (0, 0), fade)
def patch(im, box, dx, dy):
    """hide the screenshot's carousel dots: soft-edged copy of nearby texture over the box"""
    from PIL import ImageFilter
    x0, y0, x1, y1 = box; src = im.crop((x0 + dx, y0 + dy, x1 + dx, y1 + dy))
    m = Image.new('L', (x1 - x0, y1 - y0), 0); ImageDraw.Draw(m).rectangle((8, 8, x1 - x0 - 8, y1 - y0 - 8), fill=255)
    im.paste(src, (x0, y0), m.filter(ImageFilter.GaussianBlur(5)))
W, H = 1080, 1920; s = H / im.height; im = im.resize((int(im.width * s), H), Image.LANCZOS); im = im.crop(((im.width - W) // 2, 0, (im.width - W) // 2 + W, H))
patch(im, (430, 1855, 660, 1912), 0, -70)
im.save('plate_intro.png')
d = ImageDraw.Draw(im)
T = lambda n, z: ImageFont.truetype(f'fonts/{n}.ttf', z)
d.text((W // 2, 300), 'Meet the Drinks of', font=T('Fredoka-SemiBold', 74), fill='white', anchor='mm')
f = 150
while d.textlength('Christmas Present', font=T('TitanOne-Regular', f)) > W - 70: f -= 4
d.text((W // 2, 420), 'Christmas Present', font=T('TitanOne-Regular', f), fill='white', anchor='mm')
for k, ln in enumerate(('Three drinks. Three festive personalities.', "Which one's you?")):
    d.text((W // 2, 545 + k * 62), ln, font=T('Fredoka-Medium', 46), fill='white', anchor='mm')
im.save('card_intro.png'); print('ok', im.size)
