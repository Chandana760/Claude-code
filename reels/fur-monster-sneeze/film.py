"""Fur monster sneezes an avalanche: a 10 s film drawn in numpy + Pillow.

World units: 16 x 9, origin top-left, y down. Everything is a function of t (seconds).
"""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

FPS = 24
DUR = 10.0

# ---------------------------------------------------------------- timeline
T_FLAKE_LAND = 2.05
T_EYES_OPEN = 2.45
T_SIT0, T_SIT1 = 2.65, 3.15
T_CHOO = 5.6
T_IMPACT = 6.02
T_CRACK0, T_CRACK1 = 6.12, 6.45
T_RELEASE = 6.6
T_END_BLINK = 9.45

IMPACT = (11.45, 4.25)


# ---------------------------------------------------------------- helpers
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def smooth(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)


def ramp(t, t0, t1):
    return smooth((t - t0) / (t1 - t0)) if t1 > t0 else float(t >= t0)


def keys(t, ks, ease=smooth):
    if t <= ks[0][0]:
        return ks[0][1]
    for (t0, v0), (t1, v1) in zip(ks, ks[1:]):
        if t <= t1:
            return v0 + (v1 - v0) * ease((t - t0) / (t1 - t0))
    return ks[-1][1]


def lerp(a, b, k):
    return a + (b - a) * k


def mix3(c0, c1, k):
    return tuple(lerp(a, b, k) for a, b in zip(c0, c1))


def hash2(ix, iy, seed=0):
    n = (ix * 374761393 + iy * 668265263 + seed * 2147483647) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFFFF) / float(0xFFFFFF)


def vnoise(x, y, seed=0):
    xi = np.floor(x).astype(np.int64)
    yi = np.floor(y).astype(np.int64)
    fx = x - xi
    fy = y - yi
    fx = fx * fx * (3 - 2 * fx)
    fy = fy * fy * (3 - 2 * fy)
    a = hash2(xi, yi, seed)
    b = hash2(xi + 1, yi, seed)
    c = hash2(xi, yi + 1, seed)
    d = hash2(xi + 1, yi + 1, seed)
    return (a + (b - a) * fx) * (1 - fy) + (c + (d - c) * fx) * fy


def fbm(x, y, oct=4, seed=0):
    s, amp, tot = 0.0, 0.5, 0.0
    for o in range(oct):
        s = s + amp * vnoise(x, y, seed + o * 17)
        tot += amp
        x = x * 2.03 + 1.7
        y = y * 2.03 + 3.1
        amp *= 0.5
    return s / tot


def n1(x, seed=0, oct=3):
    return fbm(np.asarray(x, dtype=np.float64), np.full_like(np.asarray(x, dtype=np.float64), 0.37), oct, seed)


# ---------------------------------------------------------------- camera
CAM_KEYS = [  # t, cx, cy, zoom
    (0.0, 8.0, 4.6, 1.0),
    (1.1, 7.7, 4.75, 1.07),
    (2.15, 5.75, 5.35, 2.45),
    (3.3, 5.25, 5.3, 2.0),
    (5.45, 5.3, 5.2, 2.25),
    (5.72, 8.25, 4.75, 1.0),
    (8.3, 8.35, 4.8, 1.03),
    (9.3, 6.6, 5.1, 1.45),
    (10.0, 6.4, 5.15, 1.5),
]


def camera(t):
    ks = CAM_KEYS
    for a, b in zip(ks, ks[1:]):
        if t <= b[0]:
            k = smooth((t - a[0]) / (b[0] - a[0]))
            cx, cy, z = (lerp(a[i], b[i], k) for i in (1, 2, 3))
            break
    else:
        _, cx, cy, z = ks[-1]
    # shake after the sneeze and during the avalanche
    sh = 0.09 * math.exp(-max(0, t - T_CHOO) * 5) * (t >= T_CHOO)
    sh += 0.035 * ramp(t, 6.6, 6.9) * (1 - ramp(t, 7.8, 8.8))
    if sh > 0:
        cx += sh * math.sin(t * 71.0) * 0.9
        cy += sh * math.sin(t * 53.0 + 1.3)
    return cx, cy, z


# ---------------------------------------------------------------- terrain
def face_ridge(X):
    """Top edge of the big mountain face on the right."""
    r = np.where(X < 13.2, 8.7 - (X - 8.2) * (7.7 / 5.0), 1.0 + (X - 13.2) * 0.43)
    return r + 0.25 * (n1(X * 2.5, 5) - 0.5)


def crack_y(X):
    return IMPACT[1] + 0.15 * (X - IMPACT[0]) + 0.18 * (n1(X * 4.0, 9) - 0.5)


SLAB_BOTTOM = 7.4


def slab_bottom(X):
    return SLAB_BOTTOM + 0.35 * np.sin(np.asarray(X) * 1.7 + 0.5) + 0.3 * (n1(np.asarray(X) * 2.2, 13) - 0.5)
FLOOR_Y = 8.3


def valley_floor(X):
    return FLOOR_Y + 0.08 * np.sin(X * 1.3) + 0.06 * (n1(X * 2, 3) - 0.5)


def ledge_top(X):
    X = np.asarray(X, dtype=np.float64)
    return 6.55 + 0.05 * (n1(X * 1.5, 21) - 0.5) + np.maximum(0, X - 7.35) ** 2 * 4.2


SKY_TOP = np.array([0.50, 0.64, 0.84])
SKY_HOR = np.array([0.86, 0.89, 0.95])
SNOW = np.array([0.94, 0.96, 1.0])
SNOW_SH = np.array([0.60, 0.69, 0.86])
ROCK = np.array([0.27, 0.28, 0.35])


def world_grid(cam, W, H):
    cx, cy, z = cam
    ppu = W / 16.0 * z
    x0, y0 = cx - 8.0 / z, cy - 4.5 / z
    xs = x0 + (np.arange(W) + 0.5) / ppu
    ys = y0 + (np.arange(H) + 0.5) / ppu
    X, Y = np.meshgrid(xs, ys)
    return X, Y, ppu, x0, y0


def cover(d, pw):
    return np.clip(d / pw + 0.5, 0, 1)[..., None]


def render_far(t, X, Y, pw):
    """Sky, distant ranges, the main face, the valley floor. Returns HxWx3."""
    yy = np.clip(Y / 8.0, 0, 1)[..., None]
    img = SKY_TOP * (1 - yy) + SKY_HOR * yy
    # sun haze upper left
    g = np.exp(-((X - 2.5) ** 2 + (Y - 0.8) ** 2) / 10.0)[..., None]
    img = img + g * np.array([0.10, 0.08, 0.03])

    xs = X[0]
    # far range
    rf = 4.3 + 0.7 * np.sin(xs * 0.6 + 1.0) + 0.9 * (n1(xs * 0.8, 1) - 0.5)
    m = cover(Y - rf[None, :], pw)
    sh = fbm(X * 1.2, Y * 1.2, 3, 2)[..., None]
    far = np.array([0.74, 0.79, 0.9]) * (0.95 + 0.1 * sh)
    img = img * (1 - m) + far * m
    # mid range
    rm = 5.6 + 0.5 * np.sin(xs * 0.9 + 2.0) + 1.0 * (n1(xs * 1.1, 4) - 0.5)
    m = cover(Y - rm[None, :], pw)
    snowline = np.clip((Y - rm[None, :]) / 0.9, 0, 1)[..., None]
    mid = np.array([0.86, 0.89, 0.97]) * (1 - snowline) + np.array([0.6, 0.66, 0.8]) * snowline
    mid = mid * (0.92 + 0.16 * sh)
    img = img * (1 - m) + mid * m

    # main face
    ridge = face_ridge(xs)[None, :]
    mface = cover(Y - ridge, pw)
    f1 = fbm(X * 1.4, Y * 1.4, 4, 7)[..., None]
    f2 = fbm(X * 2.3 + 3.0, Y * 0.8, 4, 11)
    light = np.clip(0.35 + 1.1 * (f1 - 0.5) + 0.06 * (X[..., None] - 11.0) - 0.04 * (Y[..., None] - 4), 0, 1)
    face = SNOW_SH * (1 - light) + SNOW * light
    ribs = np.clip((f2 - 0.6) / 0.05, 0, 1)[..., None]
    face = face * (1 - ribs) + ROCK * (0.9 + 0.3 * f1) * ribs

    # slab: below the crack, above SLAB_BOTTOM
    cy_ = crack_y(xs)[None, :]
    inslab = np.clip((Y - cy_) / pw + 0.5, 0, 1) * np.clip((slab_bottom(xs)[None, :] - Y) / 0.35, 0, 1)
    if t >= T_RELEASE:
        k = ramp(t, T_RELEASE, T_RELEASE + 0.5)
        bare = np.clip((fbm(X * 3.0, Y * 3.0, 3, 31) - 0.42) / 0.08, 0, 1)[..., None]
        scoured = ROCK * (0.85 + 0.4 * f1) * (1 - bare * 0.35) + SNOW_SH * bare * 0.35
        face = face * (1 - inslab[..., None] * k) + scoured * inslab[..., None] * k
    # crack line, propagating out from the impact point
    if t >= T_CRACK0:
        k = ramp(t, T_CRACK0, T_CRACK1)
        xl = IMPACT[0] - k * (IMPACT[0] - 10.6)
        xr = IMPACT[0] + k * (17.0 - IMPACT[0])
        span = ((X >= xl) & (X <= xr)).astype(np.float64)
        w = 0.035 + 0.03 * k
        d = np.abs(Y - cy_) - w
        line = np.clip(-d / pw + 0.5, 0, 1) * span
        if t >= T_RELEASE:
            line *= 1 - ramp(t, T_RELEASE, T_RELEASE + 0.4) * 0.6
        face = face * (1 - line[..., None]) + np.array([0.12, 0.13, 0.2]) * line[..., None]
    img = img * (1 - mface) + face * mface

    # valley floor
    vf = valley_floor(xs)[None, :]
    m = cover(Y - vf, pw)
    dl = np.clip((Y - vf) / 1.0, 0, 1)[..., None]
    valley = SNOW * (1 - dl * 0.3) + SNOW_SH * dl * 0.3
    img = img * (1 - m) + valley * m
    return img


def render_ledge(img, t, X, Y, pw):
    xs = X[0]
    top = ledge_top(xs)[None, :]
    m = cover(Y - top, pw)
    depth = np.clip((Y - top) / 1.4, 0, 1)
    f = fbm(X * 2.0, Y * 2.0, 3, 41)
    col = SNOW[None, None, :] * (1 - depth[..., None] * 0.45) + SNOW_SH * depth[..., None] * 0.45
    col = col * (0.96 + 0.06 * f[..., None])
    # rock on the cliff below the lip
    rk = np.clip((Y - top - 0.22) / 0.1, 0, 1) * np.clip((X - 7.3) / 0.3, 0, 1)
    rk *= np.clip((f - 0.38) / 0.06, 0, 1)
    col = col * (1 - rk[..., None]) + ROCK * (0.9 + 0.3 * f[..., None]) * rk[..., None]
    # a soft blue lip shadow on the surface
    lip = np.exp(-((Y - top) / 0.05) ** 2) * 0.0
    return img * (1 - m) + col * m


# ---------------------------------------------------------------- monster
rng = np.random.default_rng(7)


def make_strands():
    n_in, n_edge = 3200, 1900
    r = np.concatenate([np.sqrt(rng.random(n_in)) * 0.97, 0.9 + 0.1 * rng.random(n_edge)])
    a = rng.random(n_in + n_edge) * 2 * np.pi
    u, v = r * np.cos(a), r * np.sin(a)
    a = a + (rng.random(a.size) - 0.5) * 0.5
    L = (0.16 + 0.12 * rng.random(r.size)) * (0.8 + 0.6 * r ** 3)
    curl = (rng.random(r.size) - 0.5) * 0.9
    ph = rng.random(r.size) * 6.28
    var = 0.85 + 0.3 * rng.random(r.size)
    dust = rng.random(r.size)
    order = np.argsort(-r)  # edge first, front-centre last
    return dict(a=a[order], u=u[order], v=v[order], r=r[order], L=L[order], curl=curl[order],
                ph=ph[order], var=var[order], dust=dust[order])


STR = make_strands()


def make_clumps():
    pts = []
    while len(pts) < 85:
        u, v = rng.random() * 2.4 - 1.2, rng.random() * 2.4 - 1.2
        rr = u * u + v * v
        cap = v < -0.55 and rr < 1.35 and u < 0.85
        drift = v > 0.45 and rr < 1.5 and u < 0.7
        back = u < -0.6 and rr < 1.4
        if cap or drift or back:
            pts.append((u, v, 0.15 + 0.13 * rng.random(), rng.random(), rng.random(), rng.random()))
    return pts


CLUMPS = make_clumps()


def pose(t):
    sl = 1 - ramp(t, T_SIT0, T_SIT1)
    p = {}
    bounce = 0.0
    if t > T_SIT1:
        bounce = 0.07 * math.sin((t - T_SIT1) * 16) * math.exp(-(t - T_SIT1) * 5)
    breath = 0.025 * math.sin(2 * math.pi * t / 1.5) * (0.4 + 0.6 * sl)
    p['cx'] = lerp(4.5, 4.45, sl)
    p['ry'] = lerp(1.0, 0.8, sl) + breath + bounce
    p['rx'] = lerp(1.05, 1.15, sl) - bounce * 0.5
    p['ground'] = 6.58
    p['tilt'] = keys(t, [(3.4, 0), (3.75, -0.10), (3.95, -0.06), (4.45, -0.16), (4.65, -0.12),
                         (5.05, -0.25), (5.52, -0.28), (5.64, 0.24), (5.95, 0.12), (6.6, 0.0)])
    p['s'] = keys(t, [(3.4, 1), (3.75, 1.04), (4.45, 1.08), (5.05, 1.13), (5.52, 1.15),
                      (5.64, 0.92), (5.95, 1.0)])
    p['fur'] = 1 + 2.2 * (p['s'] - 1) + 0.35 * keys(t, [(5.6, 0), (5.66, 1), (6.4, 0)])
    p['bend'] = keys(t, [(5.6, 0), (5.66, 1.0), (6.1, 0.35), (7.0, 0)])
    p['shake'] = 0.05 * ramp(t, T_SIT0, T_SIT0 + 0.1) * (1 - ramp(t, T_SIT1, T_SIT1 + 0.6))
    # eyes
    if t < T_EYES_OPEN:
        op = 0.0
    else:
        op = keys(t, [(T_EYES_OPEN, 0), (T_EYES_OPEN + 0.12, 0.55), (2.75, 0.5), (3.0, 1.0),
                      (3.7, 1.0), (3.8, 0.35), (4.45, 0.2), (4.95, 0.12)])
        # blink when it first looks at its nose
        if 3.25 < t < 3.38:
            op = 0.08
    squeeze = 5.0 <= t < 5.92
    if 5.92 <= t:
        op = keys(t, [(5.92, 0.6), (6.05, 1.2), (6.6, 1.15), (8.0, 1.05), (9.0, 1.0)])
    if T_END_BLINK < t < T_END_BLINK + 0.14:
        op = 0.08
    p['eye'] = op
    p['squeeze'] = squeeze
    # pupils: up/left groggy, then down at the nose, then out at the avalanche
    p['look'] = (
        keys(t, [(2.5, -0.2), (3.0, 0.1), (3.3, 0.5), (3.7, 0.5), (5.9, 0.6), (6.3, 0.85), (8.2, 0.7), (9.0, 0.2)]),
        keys(t, [(2.5, -0.4), (3.0, -0.1), (3.3, 0.55), (3.7, 0.5), (5.9, 0.0), (6.3, 0.15), (8.2, 0.3), (9.0, 0.1)]),
    )
    p['mouth'] = keys(t, [(3.65, 0), (3.78, 0.35), (4.1, 0.12), (4.45, 0.5), (4.75, 0.25),
                          (5.05, 0.75), (5.52, 0.85), (5.62, 1.15), (5.85, 0.7), (6.2, 0.3),
                          (7.0, 0.25), (8.5, 0.12)])
    tw = 0.0
    if T_FLAKE_LAND < t < 2.6:
        tw = 0.18 * math.sin((t - T_FLAKE_LAND) * 45) * (1 - (t - T_FLAKE_LAND) / 0.55)
    if 3.4 < t < 5.6:
        tw += 0.1 * math.sin(t * 38) * ramp(t, 3.4, 3.6)
    p['nose'] = 1 + tw + 0.35 * keys(t, [(5.0, 0), (5.5, 0.4), (5.6, 1.0), (5.8, 0)])
    p['dust'] = ramp(t, 8.35, 9.25)
    p['t'] = t
    return p


def body_xf(p):
    cx, ry, rx, s, a = p['cx'], p['ry'], p['rx'], p['s'], p['tilt']
    px, py = cx, p['ground']
    ca, sa = math.cos(a), math.sin(a)

    def f(u, v):
        lx = u * rx * s
        ly = (v * ry - ry) * s
        return px + lx * ca - ly * sa, py + lx * sa + ly * ca
    return f


def nose_pos(t):
    return body_xf(pose(t))(0.98, -0.12)


FUR_ROOT = np.array([0.58, 0.24, 0.12])
FUR_MID = np.array([0.93, 0.48, 0.22])
FUR_TIP = np.array([1.0, 0.74, 0.46])


def rgb(c, a=None):
    c = tuple(int(clamp(x) * 255 + 0.5) for x in c)
    return c if a is None else c + (int(clamp(a) * 255),)


def draw_monster(dr, p, W2S, ppu, front=False):
    t = p['t']
    f = body_xf(p)
    ca, sa = math.cos(p['tilt']), math.sin(p['tilt'])
    # contact shadow
    gx, gy = W2S(p['cx'] + 0.1, p['ground'] + 0.02)
    rw, rh = 1.25 * p['rx'] * ppu, 0.13 * ppu
    dr.ellipse([gx - rw, gy - rh, gx + rw, gy + rh], fill=rgb((0.66, 0.73, 0.88)))

    # under-body
    poly = [W2S(*f(math.cos(a) * 0.98, math.sin(a) * 0.98)) for a in np.linspace(0, 2 * np.pi, 72)]
    dr.polygon(poly, fill=rgb(FUR_ROOT * 0.4 + FUR_MID * 0.6))

    S = STR
    lw = max(1, int(round(0.032 * ppu)))
    L = S['L'] * p['fur']
    out_u, out_v = np.cos(S['a']) * p['rx'], np.sin(S['a']) * p['ry']
    nrm = np.sqrt(out_u ** 2 + out_v ** 2) + 1e-6
    ox, oy = out_u / nrm, out_v / nrm
    # rotate outward direction by tilt, add droop
    wout = 0.25 + 0.75 * S['r'] ** 2
    dx = (ox * ca - oy * sa) * wout + 0.08
    dy = (ox * sa + oy * ca) * wout + 0.55
    dn = np.sqrt(dx ** 2 + dy ** 2)
    dx, dy = dx / dn, dy / dn
    proj = 0.35 + 0.65 * S['r']
    sway = 0.04 * np.sin(t * 2.3 + S['ph']) + p['shake'] * np.sin(t * 60 + S['ph'])
    bx = -p['bend'] * 0.3 * (0.5 + 0.5 * S['var'])
    by = -p['bend'] * 0.08
    lightdot = np.clip((S['u'] * -0.6 + S['v'] * -0.8) * 1.1, -1, 1)
    shade = 0.62 + 0.38 * lightdot
    for i in range(S['u'].size):
        rx_, ry_ = f(S['u'][i], S['v'][i])
        l = L[i] * proj[i]
        c = S['curl'][i]
        px, py = -dy[i], dx[i]
        mx = rx_ + dx[i] * l * 0.5 + px * c * l * 0.18 + bx[i] * 0.4 * l + sway[i] * 0.4
        my = ry_ + dy[i] * l * 0.5 + py * c * l * 0.18 + by * 0.4 * l
        tx = rx_ + (dx[i] + px * c * 0.45) * l + bx[i] * l + sway[i]
        ty = ry_ + (dy[i] + py * c * 0.45) * l + by * l
        sh = shade[i] * S['var'][i]
        c1 = FUR_ROOT * 0.3 + FUR_MID * 0.7
        c1 = c1 * (0.3 + 0.7 * sh)
        c2 = FUR_MID * 0.4 + FUR_TIP * 0.6
        c2 = c2 * (0.55 + 0.5 * sh)
        if p['dust'] > 0 and S['dust'][i] < p['dust'] * (0.55 + 0.45 * (S['v'][i] < 0.2)):
            c2 = c2 * 0.25 + np.array([0.95, 0.97, 1.0]) * 0.75
        A, B, C = W2S(rx_, ry_), W2S(mx, my), W2S(tx, ty)
        dr.line([A, B], fill=rgb(c1), width=lw + 1)
        dr.line([B, C], fill=rgb(c2), width=lw)

    # horns
    for (hu, hv, sz) in ((-0.32, -0.93, 1.0), (0.22, -0.97, 0.85)):
        base = f(hu, hv)
        pts = []
        for k in np.linspace(0, 1, 9):
            w = (1 - k) * 0.09 * sz
            hx = -0.18 * k * k * sz
            hy = -0.32 * k * sz
            pts.append((hx - w, hy))
        for k in np.linspace(1, 0, 9):
            w = (1 - k) * 0.09 * sz
            hx = -0.18 * k * k * sz
            hy = -0.32 * k * sz
            pts.append((hx + w, hy))
        poly = [W2S(base[0] + x * ca - y * sa, base[1] + x * sa + y * ca) for x, y in pts]
        dr.polygon(poly, fill=rgb((0.95, 0.9, 0.78)))
        dr.line(poly[:9], fill=rgb((0.75, 0.68, 0.55)), width=max(1, lw // 2))


def draw_face(dr, p, W2S, ppu):
    f = body_xf(p)
    s = p['s']
    ca, sa = math.cos(p['tilt']), math.sin(p['tilt'])
    lw = max(2, int(0.035 * ppu))
    for (eu, ev, er) in ((0.36, -0.5, 0.15), (0.74, -0.44, 0.12)):
        ex, ey = W2S(*f(eu, ev))
        r = er * ppu * s
        op = p['eye']
        if p['squeeze']:
            # tight squeezed chevrons
            d = 1 if eu < 0.5 else -1
            pts = [(ex - r * 0.8, ey - r * 0.6 * d), (ex + r * 0.5 * d * 0 + r * 0.3 * d, ey),
                   (ex - r * 0.8, ey + r * 0.6 * d)]
            pts = [(ex - r * 0.7 * d, ey - r * 0.55), (ex + r * 0.5 * d, ey), (ex - r * 0.7 * d, ey + r * 0.55)]
            dr.line(pts, fill=rgb((0.18, 0.07, 0.05)), width=lw, joint='curve')
        elif op < 0.12:
            dr.arc([ex - r, ey - r * 0.7, ex + r, ey + r * 0.7], 20, 160, fill=rgb((0.18, 0.07, 0.05)), width=lw)
        else:
            h = r * min(op, 1.2)
            dr.ellipse([ex - r * 1.1, ey - h * 1.05, ex + r * 1.1, ey + r * 1.05], fill=rgb((0.35, 0.14, 0.07)))
            dr.ellipse([ex - r, ey - h, ex + r, ey + r * 0.95], fill=rgb((0.98, 0.98, 0.96)))
            lx, ly = p['look']
            pr = r * 0.55
            pcx = ex + lx * r * 0.42
            pcy = ey + ly * r * 0.42 - (r - h) * 0.0
            pcy = max(pcy, ey - h + pr * 0.9)
            dr.ellipse([pcx - pr, pcy - pr, pcx + pr, pcy + pr], fill=rgb((0.08, 0.05, 0.08)))
            hr = pr * 0.33
            dr.ellipse([pcx - pr * 0.45 - hr, pcy - pr * 0.45 - hr, pcx - pr * 0.45 + hr, pcy - pr * 0.45 + hr],
                       fill=(255, 255, 255))
            # upper lid: fur-coloured cap when half-open
            if op < 0.95:
                lid = [(ex - r * 1.15, ey - r * 1.15), (ex + r * 1.15, ey - r * 1.15),
                       (ex + r * 1.15, ey - h), (ex - r * 1.15, ey - h)]
                dr.rectangle([ex - r * 1.15, ey - r * 1.2, ex + r * 1.15, ey - h], fill=rgb(FUR_MID * 0.9))
                dr.line([(ex - r * 1.05, ey - h), (ex + r * 1.05, ey - h)], fill=rgb((0.3, 0.12, 0.06)), width=lw)
    # mouth
    m = p['mouth']
    if m > 0.03:
        mx, my = W2S(*f(0.78, 0.22))
        w = 0.16 * ppu * s * (0.8 + 0.4 * m)
        h = 0.2 * ppu * s * m
        dr.ellipse([mx - w, my - h * 0.6, mx + w, my + h], fill=rgb((0.32, 0.07, 0.1)))
        if m > 0.3:
            dr.ellipse([mx - w * 0.5, my + h * 0.25, mx + w * 0.5, my + h * 0.9], fill=rgb((0.85, 0.35, 0.4)))
    # nose
    nx, ny = W2S(*f(0.98, -0.12))
    nr = 0.12 * ppu * s * p['nose']
    dr.ellipse([nx - nr * 1.15, ny - nr * 0.85, nx + nr * 1.15, ny + nr * 0.85], fill=rgb((0.3, 0.1, 0.14)))
    dr.ellipse([nx - nr * 0.55, ny - nr * 0.6, nx - nr * 0.05, ny - nr * 0.25], fill=rgb((0.75, 0.5, 0.55)))


def clump_state(t, p_at):
    """Snow blanket clumps: (x, y, r, alpha) list in world units."""
    out = []
    for (u, v, r, a, b, c) in CLUMPS:
        tw = T_SIT0 + 0.05 + 0.25 * a
        if t < tw:
            x, y = body_xf(p_at(t))(u, v)
            out.append((x, y, r, 1.0, c))
        else:
            x0, y0 = body_xf(p_at(tw))(u, v)
            vx = (u * 1.6 + (b - 0.5)) * 1.2
            vy = -1.4 - 1.0 * b if v < 0.4 else -0.4
            dt = t - tw
            x = x0 + vx * dt
            y = y0 + vy * dt + 0.5 * 16 * dt * dt
            gy = 6.62
            alpha = 1.0
            if y > gy:
                # landed: time since landing
                a_ = 5.5
                disc = vy * vy + 2 * a_ * 2 * (gy - y0)
                tl = (-vy + math.sqrt(max(0, vy * vy + 32 * (gy - y0)))) / 16
                x = x0 + vx * tl
                y = gy + 0.05
                alpha = clamp(1 - (dt - tl) / 0.35)
                r = r * (1 - 0.5 * clamp((dt - tl) / 0.35))
            out.append((x, y, r, alpha, c))
    return out


# ---------------------------------------------------------------- particles
def sim_avalanche():
    N = 2600
    pts = []
    while len(pts) < N:
        x = 9.0 + rng.random() * 8.0
        y = 3.6 + rng.random() * 4.0
        if y > float(face_ridge(np.array([x]))[0]) + 0.05 and y > float(crack_y(np.array([x]))[0]) + 0.04 and y < slab_bottom(x):
            pts.append((x, y))
    P = np.array(pts)
    x, y = P[:, 0].copy(), P[:, 1].copy()
    tr = T_RELEASE + 0.1 * rng.random(N) + 0.1 * (SLAB_BOTTOM - y) / 3.0
    acc = 7.0 + 8.0 * rng.random(N) ** 2
    lat = (rng.random(N) - 0.5)
    h = 0.05 + 0.55 * rng.random(N) ** 1.5
    vx = np.zeros(N)
    vy = np.zeros(N)
    landed = np.zeros(N, bool)
    dt = 1 / 240
    ts = np.arange(T_RELEASE - 0.01, DUR + 0.05, dt)
    hist = np.zeros((ts.size, N, 2), np.float32)
    for k, t in enumerate(ts):
        moving = (t >= tr) & ~landed
        vy[moving] = np.minimum(vy[moving] + acc[moving] * dt, 10.0)
        vx[moving] = -0.3 * vy[moving] + lat[moving] * 0.5 * vy[moving]
        x[moving] += vx[moving] * dt
        y[moving] += vy[moving] * dt
        floor = valley_floor(x) - h
        hit = moving & (y >= floor)
        if hit.any():
            landed[hit] = True
            vx[hit] = -np.abs(vy[hit]) * (0.35 + 0.4 * rng.random(hit.sum()))
        sl = landed
        vx[sl] = np.minimum(vx[sl] + 2.2 * dt, 0)
        x[sl] += vx[sl] * dt
        y[sl] = valley_floor(x[sl]) - h[sl]
        hist[k, :, 0] = x
        hist[k, :, 1] = y
    shade = rng.random(N)
    size = 0.09 + 0.07 * rng.random(N)
    return dict(ts=ts, hist=hist, tr=tr, shade=shade, size=size, x0=P[:, 0], y0=P[:, 1])


AV = sim_avalanche()


def aval_at(t):
    k = int(round((t - AV['ts'][0]) * 240))
    k = max(0, min(AV['ts'].size - 1, k))
    return AV['hist'][k]


def make_puffs():
    M = 340
    tb = 6.68 + 1.9 * rng.random(M) ** 1.3
    idx = rng.integers(0, AV['tr'].size, M)
    vx = -0.35 - 0.6 * rng.random(M)
    vy = -0.3 - 0.7 * rng.random(M)
    r0 = 0.25 + 0.3 * rng.random(M)
    return dict(tb=tb, idx=idx, vx=vx, vy=vy, r0=r0)


PUFF = make_puffs()


def make_front_puffs():
    M = 70
    tb = 7.9 + 0.7 * rng.random(M)
    x = 8.4 + 1.4 * rng.random(M)
    y = 5.0 + 2.4 * rng.random(M)
    return dict(tb=tb, x=x, y=y, vx=-(1.6 + 1.2 * rng.random(M)), vy=-0.1 * rng.random(M),
                r0=0.5 + 0.5 * rng.random(M))


FPUFF = make_front_puffs()


def make_blast():
    N = 1100
    te = T_CHOO + 0.02 + 0.3 * rng.random(N)
    ang = math.atan2(IMPACT[1] - 5.0, IMPACT[0] - 5.6) + (rng.random(N) - 0.5) * 0.6 * rng.random(N)
    sp = 11 + 6 * rng.random(N)
    return dict(te=te, ang=ang, sp=sp, sz=0.03 + 0.06 * rng.random(N), j=rng.random(N))


BLAST = make_blast()


def make_kick():
    N = 300
    x = 5.9 + 2.0 * rng.random(N)
    te = T_CHOO + 0.06 + (x - 5.9) / 14.0
    return dict(x=x, te=te, vx=3 + 4 * rng.random(N), vy=-(2 + 3 * rng.random(N)),
                sz=0.03 + 0.05 * rng.random(N))


KICK = make_kick()


def make_flakes():
    N = 260
    return dict(x=rng.random(N) * 19 - 1.5, y=rng.random(N) * 11, vy=0.35 + 0.5 * rng.random(N),
                ph=rng.random(N) * 6.28, sz=0.012 + 0.03 * rng.random(N) ** 2)


FLAKES = make_flakes()

TREES = [(8.8 + 7.2 * k / 21 + 0.25 * rng.random(), 0.32 + 0.22 * rng.random()) for k in range(22)]


# ---------------------------------------------------------------- frame
def hero_flake(t):
    if t < 0.6 or t > T_FLAKE_LAND + 0.4:
        return None
    nx, ny = nose_pos(min(t, T_FLAKE_LAND))
    if t <= T_FLAKE_LAND:
        k = (t - 0.6) / (T_FLAKE_LAND - 0.6)
        ke = 1 - (1 - k) ** 1.6
        x = lerp(6.9, nx + 0.02, ke) + 0.25 * math.sin(k * 7.0) * (1 - k)
        y = lerp(3.0, ny - 0.1, k)
        return x, y, 0.075, 1.0
    k = (t - T_FLAKE_LAND) / 0.4
    return nx + 0.02, ny - 0.1, 0.075 * (1 - k), 1 - k


def render(t, W, H, ss=2):
    cam = camera(t)
    Ws, Hs = W * ss, H * ss
    X, Y, ppu, x0, y0 = world_grid(cam, Ws, Hs)
    pw = 1.0 / ppu

    def W2S(x, y):
        return (float((x - x0) * ppu), float((y - y0) * ppu))

    img = render_far(t, X, Y, pw)

    # trees + avalanche (between the far terrain and the ledge)
    lay = Image.new('RGBA', (Ws, Hs), (230, 236, 250, 0))
    d = ImageDraw.Draw(lay)
    for tx, th in TREES:
        by = float(valley_floor(np.array([tx]))[0]) + 0.05
        for k in range(3):
            w = th * (0.42 - 0.1 * k)
            yb = by - th * 0.33 * k
            d.polygon([W2S(tx - w, yb), W2S(tx + w, yb), W2S(tx, yb - th * 0.55)], fill=rgb((0.12, 0.25, 0.24)))
            d.polygon([W2S(tx - w * 0.5, yb - th * 0.32), W2S(tx + w * 0.2, yb - th * 0.36),
                       W2S(tx, yb - th * 0.55)], fill=rgb((0.85, 0.9, 0.97)))
    if t >= T_RELEASE - 0.01:
        P = aval_at(t)
        moving = t >= AV['tr']
        r_all = AV['size'] * (1 + 0.8 * np.clip((t - AV['tr']) / 1.0, 0, 1))
        for i in range(P.shape[0]):
            x, y = float(P[i, 0]), float(P[i, 1])
            r = float(r_all[i])
            sx, sy = W2S(x, y)
            rp = r * ppu
            if sx < -rp or sx > Ws + rp or sy < -rp or sy > Hs + rp:
                continue
            sh = AV['shade'][i]
            mv = clamp((t - AV['tr'][i]) / 0.5)
            lo = mix3((0.66, 0.74, 0.89), (0.74, 0.8, 0.93), mv)
            hi = mix3((0.80, 0.85, 0.95), (0.95, 0.97, 1.0), mv)
            d.ellipse([sx - rp, sy - rp * 0.7, sx + rp, sy + rp * 1.1], fill=rgb(mix3(lo, (0.84, 0.88, 0.97), sh * 0.5)))
            d.ellipse([sx - rp * 0.85, sy - rp * 0.9, sx + rp * 0.75, sy + rp * 0.6], fill=rgb(mix3(hi, (0.98, 0.99, 1.0), sh * 0.5)))
    if t >= T_RELEASE:
        lay = lay.filter(ImageFilter.GaussianBlur(0.02 * ppu))
    a = np.asarray(lay, dtype=np.float32) / 255.0
    img = img * (1 - a[..., 3:4]) + a[..., :3] * a[..., 3:4]

    # powder cloud (back)
    if t >= 6.68:
        pl = Image.new('RGBA', (Ws, Hs), (237, 242, 255, 0))
        pd = ImageDraw.Draw(pl)
        P = aval_at(t)
        for i in range(PUFF['tb'].size):
            age = t - PUFF['tb'][i]
            if age < 0:
                continue
            j = PUFF['idx'][i]
            bx, by_ = aval_at(PUFF['tb'][i])[j]
            x = bx + PUFF['vx'][i] * age - 0.15 * age * age
            y = by_ + PUFF['vy'][i] * age
            r = PUFF['r0'][i] * 1.4 + 0.8 * age
            al = 0.85 * clamp(age / 0.2) * math.exp(-age / 3.0)
            sx, sy = W2S(x, y)
            rp = r * ppu
            pd.ellipse([sx - rp, sy - rp, sx + rp, sy + rp], fill=rgb((0.93, 0.95, 1.0), al))
        pl = pl.filter(ImageFilter.GaussianBlur(0.14 * ppu))
        a = np.asarray(pl, dtype=np.float32) / 255.0
        img = img * (1 - a[..., 3:4]) + a[..., :3] * a[..., 3:4]

    img = render_ledge(img, t, X, Y, pw)

    im = Image.fromarray((np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8))
    dr = ImageDraw.Draw(im)
    p = pose(t)
    draw_monster(dr, p, W2S, ppu)

    # snow blanket on the sleeping monster
    cl = Image.new('RGBA', (Ws, Hs), (240, 244, 255, 0))
    cd = ImageDraw.Draw(cl)
    cs = clump_state(t, pose)
    for (x, y, r, al, c) in cs:
        if al > 0:
            sx, sy = W2S(x, y)
            rp = r * ppu * 1.15
            cd.ellipse([sx - rp, sy - rp * 0.8, sx + rp, sy + rp * 0.85], fill=rgb((0.72, 0.79, 0.93), al))
    for (x, y, r, al, c) in cs:
        if al > 0:
            sx, sy = W2S(x, y)
            rp = r * ppu * 1.15
            cd.ellipse([sx - rp * 0.92, sy - rp * 0.92, sx + rp * 0.8, sy + rp * 0.5],
                       fill=rgb(mix3((0.92, 0.94, 1.0), (1.0, 1.0, 1.0), c), al))
    im = Image.alpha_composite(im.convert('RGBA'), cl).convert('RGB')
    dr = ImageDraw.Draw(im)

    draw_face(dr, p, W2S, ppu)

    # front effects
    fl = Image.new('RGBA', (Ws, Hs), (250, 252, 255, 0))
    fd = ImageDraw.Draw(fl)
    # sleepy breath puffs
    if t < T_SIT0:
        for k in range(3):
            tb = 0.2 + k * 1.5
            age = t - tb
            if 0 <= age < 1.2:
                nx, ny = nose_pos(tb)
                x, y = nx + 0.15 + 0.35 * age, ny - 0.05 - 0.2 * age
                r = (0.05 + 0.12 * age) * ppu
                sx, sy = W2S(x, y)
                fd.ellipse([sx - r, sy - r, sx + r, sy + r], fill=rgb((1, 1, 1), 0.45 * (1 - age / 1.2)))
    # sneeze blast
    if t >= T_CHOO:
        nx, ny = nose_pos(T_CHOO + 0.04)
        for i in range(BLAST['te'].size):
            age = t - BLAST['te'][i]
            if age < 0 or age > 0.9:
                continue
            sp = BLAST['sp'][i]
            dist = sp * (1 - math.exp(-age * 2.2)) / 2.2
            ang = BLAST['ang'][i]
            x = nx + math.cos(ang) * dist
            y = ny + math.sin(ang) * dist + 0.3 * age * age
            if x > IMPACT[0] + 0.4:
                continue
            al = clamp(1 - age / 0.9) * 0.85 * clamp((IMPACT[0] + 0.4 - x) / 0.6)
            r = (BLAST['sz'][i] * 1.6 + 0.6 * age * BLAST['j'][i] + 0.05 * dist) * ppu
            sx, sy = W2S(x, y)
            # streak
            vx_, vy_ = math.cos(ang), math.sin(ang)
            ln = sp * math.exp(-age * 2.2) * 0.02 * ppu
            fd.line([(sx - vx_ * ln, sy - vy_ * ln), (sx, sy)], fill=rgb((1, 1, 1), al * 0.6), width=max(1, int(r * 0.8)))
            fd.ellipse([sx - r, sy - r, sx + r, sy + r], fill=rgb((0.97, 0.98, 1.0), al))
        # ground snow kicked up
        for i in range(KICK['x'].size):
            age = t - KICK['te'][i]
            if age < 0 or age > 1.4:
                continue
            x = KICK['x'][i] + KICK['vx'][i] * age
            y = 6.6 + KICK['vy'][i] * age + 4.0 * age * age
            if y > 6.65:
                continue
            r = (KICK['sz'][i] + 0.15 * age) * ppu
            sx, sy = W2S(x, y)
            fd.ellipse([sx - r, sy - r, sx + r, sy + r], fill=rgb((0.96, 0.97, 1.0), 0.8 * clamp(1 - age / 1.4)))
        # impact burst on the face
        if t >= T_IMPACT:
            age = t - T_IMPACT
            for k in range(14):
                ang = k / 14 * 6.283 + 0.4
                rr = (0.1 + 1.2 * (1 - math.exp(-age * 4))) * (0.6 + 0.4 * math.sin(k * 3.7))
                x = IMPACT[0] + math.cos(ang) * rr * 0.8
                y = IMPACT[1] + math.sin(ang) * rr * 0.5
                r = (0.3 + 0.6 * age) * ppu
                al = 0.95 * math.exp(-age * 1.4)
                sx, sy = W2S(x, y)
                fd.ellipse([sx - r, sy - r, sx + r, sy + r], fill=rgb((0.97, 0.98, 1.0), al))
    # hero flake
    hf = hero_flake(t)
    if hf:
        x, y, r, al = hf
        sx, sy = W2S(x, y)
        rp = r * ppu
        for k in range(3):
            ang = k * math.pi / 3 + t * 1.5
            fd.line([(sx - math.cos(ang) * rp, sy - math.sin(ang) * rp), (sx + math.cos(ang) * rp, sy + math.sin(ang) * rp)],
                    fill=rgb((1, 1, 1), al), width=max(1, int(rp * 0.28)))
        fd.ellipse([sx - rp * 0.3, sy - rp * 0.3, sx + rp * 0.3, sy + rp * 0.3], fill=rgb((1, 1, 1), al))
        fd.ellipse([sx - rp * 1.4, sy - rp * 1.4, sx + rp * 1.4, sy + rp * 1.4], fill=rgb((1, 1, 1), al * 0.18))
    # falling snow
    F = FLAKES
    ys = (F['y'] + F['vy'] * t) % 11.0 - 1.0
    xs = F['x'] + 0.25 * np.sin(t * 0.9 + F['ph']) - 0.15 * t
    for i in range(xs.size):
        sx, sy = W2S(xs[i], ys[i])
        r = F['sz'][i] * ppu * (0.6 + 0.4 * cam[2])
        if -r < sx < Ws + r and -r < sy < Hs + r:
            fd.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(255, 255, 255, 210))
    im = Image.alpha_composite(im.convert('RGBA'), fl)

    # front powder rolling over the ledge
    if t >= 7.9:
        pl = Image.new('RGBA', (Ws, Hs), (242, 245, 255, 0))
        pd = ImageDraw.Draw(pl)
        for i in range(FPUFF['tb'].size):
            age = t - FPUFF['tb'][i]
            if age < 0:
                continue
            x = FPUFF['x'][i] + FPUFF['vx'][i] * age
            y = FPUFF['y'][i] + FPUFF['vy'][i] * age
            r = (FPUFF['r0'][i] + 0.3 * age) * ppu
            al = 0.6 * clamp(age / 0.35) * clamp(1 - (t - 8.95) / 0.6)
            sx, sy = W2S(x, y)
            pd.ellipse([sx - r, sy - r, sx + r, sy + r], fill=rgb((0.95, 0.96, 1.0), al))
        pl = pl.filter(ImageFilter.GaussianBlur(0.18 * ppu))
        im = Image.alpha_composite(im, pl)

    im = im.convert('RGB')
    if ss > 1:
        im = im.reduce(ss)
    return im


if __name__ == '__main__':
    import sys, time
    W, H = int(sys.argv[1]), int(sys.argv[2])
    for ts in sys.argv[3:]:
        t0 = time.time()
        render(float(ts), W, H).save(f'probe_{float(ts):05.2f}.png')
        print(ts, round(time.time() - t0, 2), 's')
