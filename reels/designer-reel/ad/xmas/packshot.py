"""Ad shot 4: bold white headline + Ember & Pine logo printed on the mug (our own brand, crisp and editable).
python3 packshot.py key1.png out.png [logo_dx]   (logo_dx shifts the logo in pixels: the '3 pixels left' joke)"""
import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
src, out = sys.argv[1], sys.argv[2]; dx = int(sys.argv[3]) if len(sys.argv) > 3 else 0
W, H = 1080, 1920
im = Image.open(src).convert('RGB').resize((W, int(1344 * W / 752))).crop((0, 0, W, H)); d = ImageDraw.Draw(im)
k = W / 752.0
# headline (our own line)
f = ImageFont.truetype('/usr/share/fonts/opentype/inter/InterDisplay-Black.otf', 118)
for n, t in enumerate(["SANTA'S", "FIRST STOP"]):
    y = 330 + n * 136
    sh = Image.new('L', (W, H), 0); ImageDraw.Draw(sh).text((W / 2 + 4, y + 6), t, font=f, fill=110, anchor='mm')
    im.paste((90, 0, 0), (0, 0), sh.filter(ImageFilter.GaussianBlur(8)))
    d.text((W / 2, y), t, font=f, fill=(255, 255, 255), anchor='mm')
fs = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf', 34)
d.text((W / 2, 560), "NEW  ·  WINTER  SPICE  LATTE", font=fs, fill=(255, 228, 170), anchor='mm')
# logo on the mug face (mug body ~ x 246-547, y 794-1159 in the 752-wide key)
cx, cy = int(397 * k) + dx, int(1010 * k)
navy = (24, 52, 98)
logo = Image.new('RGBA', (W, H), (0, 0, 0, 0)); g = ImageDraw.Draw(logo)
# pine-tree mark
for i, (w2, y0) in enumerate(((34, -92), (50, -70), (66, -46))):
    g.polygon([(cx, cy + y0 - 22), (cx - w2, cy + y0 + 22), (cx + w2, cy + y0 + 22)], fill=navy)
g.rectangle([cx - 7, cy - 24, cx + 7, cy - 10], fill=navy)
fl = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf', 40)
g.text((cx, cy + 22), "EMBER & PINE", font=fl, fill=navy, anchor='mm')
g.text((cx, cy + 62), "COFFEE", font=ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf', 30), fill=navy, anchor='mm')
im = Image.alpha_composite(im.convert('RGBA'), logo).convert('RGB')
im.save(out)
