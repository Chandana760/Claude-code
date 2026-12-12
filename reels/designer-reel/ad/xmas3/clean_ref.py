"""Clean product reference for the Orange Zest Latte: the reference glass exactly as is, without the third-party logo and copy text.
Each masked pixel is rebuilt along its own row from the clean pixels on either side (the drink layers and the backdrop run horizontally)."""
import numpy as np
from PIL import Image, ImageFilter
src = Image.open('ref/3_latte_glass.png').convert('RGB'); a = np.asarray(src, float).copy(); H, W, _ = a.shape
mask = np.zeros((H, W), bool)
mask[293:334, 154:224] = True                                    # logo on the espresso band
lum = a.mean(2); top = (lum > 175) & (np.arange(H)[:, None] < 175)  # white copy text on the red backdrop
top = np.asarray(Image.fromarray((top * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5))) > 0
mask |= top
rng = np.random.default_rng(3)
for y in range(H):
    xs = np.where(mask[y])[0]
    if not len(xs): continue
    good = np.where(~mask[y])[0]
    for c in range(3):
        a[y, xs, c] = np.interp(xs, good, a[y, good, c])
    a[y, xs] += rng.normal(0, 1.6, (len(xs), 1))                  # keep a little natural grain
out = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
soft = out.filter(ImageFilter.GaussianBlur(1.2)); m = Image.fromarray((mask * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.5))
out = Image.composite(soft, out, m)
band = out.crop((0, 0, W, 190)).filter(ImageFilter.GaussianBlur(7))            # the top is plain red backdrop: smooth out text traces
fade = Image.linear_gradient('L').resize((W, 190)).point(lambda v: 255 if v < 200 else int(255 * (255 - v) / 55))
out.paste(band, (0, 0), fade)
out.save('ref/3_orange_zest_latte_clean.png'); out.resize((W * 2, H * 2), Image.LANCZOS).save('ref/3_orange_zest_latte_clean_2x.png')
print('saved', out.size)
