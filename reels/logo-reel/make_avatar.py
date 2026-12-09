"""Cut the girl avatar out of its grey background and recolor the white tee, keeping its shading.
Usage: python3 make_avatar.py <src.png> <out_dir>"""
import sys, numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as ndi
src, out = sys.argv[1], sys.argv[2]
im = np.asarray(Image.open(src).convert('RGB')).astype(np.float32)
H, W, _ = im.shape
r, g, b = im[..., 0], im[..., 1], im[..., 2]
lum = (r + g + b) / 3
sm = ndi.gaussian_filter(im, (1.6, 1.6, 0))
sr, sg, sb = sm[..., 0], sm[..., 1], sm[..., 2]
slum = (sr + sg + sb) / 3
neutral = ((sr - sb) < 5.5) & (slum > 190) & (slum < 240)
lab, _ = ndi.label(neutral)
edge = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
bg = np.isin(lab, list(edge))
bg = ndi.binary_dilation(ndi.binary_opening(bg, iterations=2), iterations=1)
alpha = (~bg).astype(np.float32)
alpha = ndi.binary_opening(ndi.binary_closing(alpha > 0.5, iterations=3), structure=np.ones((5, 5))).astype(np.float32)
alpha = ndi.binary_fill_holes(alpha > 0.5).astype(np.float32)
alpha = ndi.gaussian_filter(alpha, 2.0)
alpha = np.clip((alpha - 0.5) * 2.2 + 0.5, 0, 1)
fig = alpha > 0.5
# smooth shoulder outline: rows below y0 are one solid shape -> rebuild from smoothed extents
y0 = int(H * 0.6)
Ls, Rs = [], []
for y in range(y0, H):
    xs = np.where(fig[y])[0]
    Ls.append(xs.min() if len(xs) else W // 2); Rs.append(xs.max() if len(xs) else W // 2)
Ls = ndi.gaussian_filter1d(ndi.median_filter(np.array(Ls, float), 15, mode='nearest'), 6, mode='nearest')
Rs = ndi.gaussian_filter1d(ndi.median_filter(np.array(Rs, float), 15, mode='nearest'), 6, mode='nearest')
xx = np.arange(W)
for i, y in enumerate(range(y0, H)):
    a = np.clip(np.minimum(xx - Ls[i] + 0.5, Rs[i] - xx + 0.5), 0, 1)
    alpha[y] = a
fig = alpha > 0.5
# shirt: light, low-warmth pixels in the lower part, inside the figure
yy = np.arange(H)[:, None].repeat(W, 1)
shirt = fig & ((sr - sb) >= 5) & (yy > H * 0.52) & (lum > 110) & ((r - b) < 24) & ((r - b) > -6)
lab2, n = ndi.label(shirt)
sizes = ndi.sum(shirt, lab2, range(1, n + 1))
shirt = np.isin(lab2, [i + 1 for i, s in enumerate(sizes) if s > 400])
shirt = ndi.binary_closing(shirt, iterations=3)
# grow into light fringe pixels (neckline / edges) that are not skin or hair
fringe = fig & (yy > H * 0.5) & (lum > 150) & ((r - b) < 34)
for _ in range(3):
    shirt = shirt | (ndi.binary_dilation(shirt) & fringe)
soft = ndi.gaussian_filter(shirt.astype(np.float32), 1.0)
shade = np.clip(lum / np.percentile(lum[shirt], 90), 0, 1.15)[..., None]
COLORS = {'coral': (226, 92, 70), 'sage': (138, 168, 140), 'navy': (44, 62, 104), 'black': (40, 40, 46), 'blush': (236, 168, 170)}
for name, c in COLORS.items():
    tint = np.array(c, np.float32)[None, None] * shade
    tint = tint + (shade - 0.85).clip(0) * 60  # keep a little highlight sheen
    o = im * (1 - soft[..., None]) + tint * soft[..., None]
    rgba = np.dstack([o.clip(0, 255), alpha * 255]).astype(np.uint8)
    Image.fromarray(rgba).save(f'{out}/girl_{name}.png')
rgba = np.dstack([im, alpha * 255]).astype(np.uint8)
Image.fromarray(rgba).save(f'{out}/girl_white.png')
print('shirt px', int(shirt.sum()), 'bg px', int(bg.sum()))
