"""Ad shot 4 overlay: EMBER & PINE wordmark above the cup, 'Velvet Hot Chocolate' + 'New this Christmas' below (crisp, editable).
LOGO_DX shifts the wordmark in pixels (the '3 pixels left' joke)."""
import sys
from PIL import Image, ImageDraw, ImageFont
src, out = sys.argv[1], sys.argv[2]; dx = int(sys.argv[3]) if len(sys.argv) > 3 else 0
im = Image.open(src).convert('RGB').resize((1080, 1930)).crop((0, 5, 1080, 1925)); d = ImageDraw.Draw(im)
gold = (226, 190, 120); cream = (245, 236, 220)
serif = '/usr/share/fonts/truetype/freefont/FreeSerif.ttf'; serifi = '/usr/share/fonts/truetype/freefont/FreeSerifItalic.ttf'
sans = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
def spaced(y, text, font, fill, track):
    w = sum(d.textlength(c, font=font) for c in text) + track * (len(text) - 1); x = 540 - w / 2 + dx
    for c in text:
        d.text((x, y), c, font=font, fill=fill); x += d.textlength(c, font=font) + track
spaced(250, 'EMBER & PINE', ImageFont.truetype(serif, 96), gold, 14)
d.line([(540 - 70 + dx, 380), (540 + 70 + dx, 380)], fill=gold, width=2)
spaced(400, 'CHOCOLATIERS', ImageFont.truetype(sans, 26), cream, 9)
f = ImageFont.truetype(serifi, 80); d.text((540, 1505), 'Velvet Hot Chocolate', font=f, fill=cream, anchor='mm')
spaced(1580, 'NEW THIS CHRISTMAS', ImageFont.truetype(sans, 30), gold, 10)
im.save(out)
