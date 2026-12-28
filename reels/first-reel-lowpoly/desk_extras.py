"""Desk-set episode extras, driven by the episode's script.py:

  SCREEN = [(line, sec, state), ...]   what the monitor shows from that moment on
      state: "site"                      the client's website
             ("terminal", seconds)       the tool runs: command types in, checks tick off over `seconds`
             ("list", scroll, highlight) feedback list scrolled to item index `scroll`, one item highlighted
  FEEDBACK = [(id, title, time, quote, note), ...]   items for the "list" screen
  RAIN = True                          rain streaks running down the window
  EXTRA_CAMS = {name: (loc, target, lens, fstop, focus_dist)}   extra shot cameras (e.g. Cam_Screen)
"""
import math
import os
import random

import bpy
from mathutils import Vector

W, H = 1160, 660
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
MONO_B = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
SANS = "/usr/share/fonts/opentype/inter/Inter-Regular.otf"
SANS_B = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"



def all_fcurves(action):
    """F-curves of an action, for both legacy and layered (Blender 4.4+) actions."""
    if action is None:
        return []
    fcs = list(getattr(action, "fcurves", []) or [])
    for layer in getattr(action, "layers", []):
        for strip in layer.strips:
            for cb in getattr(strip, "channelbags", []):
                fcs += list(cb.fcurves)
    return fcs

def _font(path, size, cache={}):
    from PIL import ImageFont
    key = (path, size)
    if key not in cache:
        try:
            cache[key] = ImageFont.truetype(path, size)
        except OSError:
            cache[key] = ImageFont.truetype(MONO, size)
    return cache[key]


# ------------------------------------------------------------------ screen images
def draw_site():
    """The client's site (reference look): dark header bar, red tag, headline left, small orange
    button, grey chat bubble bottom right, lots of white space."""
    from PIL import Image, ImageDraw
    im = Image.new("RGB", (W, H), (250, 250, 247))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 64), fill=(28, 30, 34))
    d.rounded_rectangle((40, 22, 70, 42), 4, fill=(90, 200, 120))
    for k, t in enumerate(("Shop", "About", "Contact")):
        d.text((150 + k * 110, 22), t, font=_font(SANS, 22), fill=(200, 200, 205))
    d.rounded_rectangle((1040, 18, 1120, 46), 6, fill=(220, 50, 45))
    x0 = int(bpy.context.scene.get("site_x", 150)) if bpy.context.scene else 150
    d.text((x0, 150), "Fresh flowers,", font=_font(SANS_B, 66), fill=(26, 28, 30))
    d.text((x0, 228), "delivered today.", font=_font(SANS_B, 66), fill=(26, 28, 30))
    d.text((x0 + 2, 318), "Hand-tied bouquets from local growers.", font=_font(SANS, 26), fill=(120, 120, 120))
    d.rounded_rectangle((x0, 380, x0 + 170, 432), 8, fill=(236, 110, 40))
    d.text((x0 + 85, 406), "Order now", font=_font(SANS_B, 22), fill="white", anchor="mm")
    d.ellipse((1030, 470, 1120, 590), fill=(160, 165, 180))
    return im


def draw_code():
    """Code editor (reference look): navy page, rows of rounded token bars in pale blue and white,
    a gap between blocks, one row highlighted in yellow."""
    from PIL import Image, ImageDraw
    import random
    rnd = random.Random(7)
    im = Image.new("RGB", (W, H), (30, 40, 78))
    d = ImageDraw.Draw(im)
    blue, white, yellow = (110, 160, 230), (220, 228, 240), (214, 178, 72)
    y, row, hl = 60, 0, 9
    while y < H - 60:
        if row in (7, 15):
            y += 40; row += 1; continue
        if row == hl:
            d.rectangle((0, y - 10, W, y + 34), fill=(120, 104, 60))
        x = 70 + (rnd.choice((0, 0, 60, 120)) if row not in (0, 8, 16) else 0)
        for k in range(rnd.randint(1, 3)):
            w = rnd.randint(90, 330)
            if x + w > W - 80: break
            col = yellow if row == hl and k == 0 else (blue if k % 2 == 0 else white)
            d.rounded_rectangle((x, y, x + w, y + 24), 6, fill=col)
            x += w + 26
        y += 58; row += 1
    return im


def draw_dash():
    """Chat/dashboard page (reference wide): slate-blue page, a few thick bright-blue bars and white
    blocks, left-aligned, big enough to read from across the room."""
    from PIL import Image, ImageDraw
    im = Image.new("RGB", (W, H), (34, 48, 76))
    d = ImageDraw.Draw(im)
    blue, white = (78, 140, 232), (226, 232, 242)
    rows = [(blue, 0.70), (blue, 0.55), None, (white, 0.80), (white, 0.60), None, (blue, 0.75), (blue, 0.62), (white, 0.50)]
    y = int(H * 0.12)
    for r in rows:
        if r is None:
            y += int(H * 0.06); continue
        col, frac = r
        d.rectangle((int(W * 0.06), y, int(W * (0.06 + frac)), y + int(H * 0.055)), fill=col)
        y += int(H * 0.09)
    return im


def draw_dash_soft():
    """Soft UI page (reference wide): dark slate-blue #1E2634 with two calm horizontal code blocks,
    periwinkle #8FA2C4 and pale grey #DCE3F0 (low emission set by SCREEN_GLOW)."""
    from PIL import Image, ImageDraw
    im = Image.new("RGB", (W, H), (30, 38, 52))
    d = ImageDraw.Draw(im)
    peri, pale = (143, 162, 196), (220, 227, 240)
    x0 = int(W * 0.08)
    d.rounded_rectangle((x0, int(H * 0.16), int(W * 0.78), int(H * 0.40)), radius=int(H * 0.02), fill=peri)
    d.rounded_rectangle((x0, int(H * 0.50), int(W * 0.62), int(H * 0.74)), radius=int(H * 0.02), fill=pale)
    return im


def draw_dash_bars():
    """Reference wide (REF 4/6/8): bright glowing slate-blue #38558A screen (emission 3.0) with two crisp
    white #FFFFFF code bars (emission 4.0), a longer one on top and a shorter one below. The screen shader
    runs at SCREEN_GLOW = 4.0, so the background colour is pre-scaled by 3/4 in linear light."""
    from PIL import Image, ImageDraw
    def s2l(c): c /= 255; return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    def l2s(c): return round(255 * (12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055))
    bg = tuple(l2s(s2l(c) * 0.75) for c in (0x38, 0x55, 0x8A))
    im = Image.new("RGB", (W, H), bg)
    d = ImageDraw.Draw(im)
    x0 = int(W * 0.10)
    d.rectangle((x0, int(H * 0.24), int(W * 0.86), int(H * 0.40)), fill=(255, 255, 255))
    d.rectangle((x0, int(H * 0.52), int(W * 0.58), int(H * 0.66)), fill=(255, 255, 255))
    return im


def draw_dash_ref():
    """Reference wide (mom reel): dim slate page #3C4469 with a lighter header band, two soft blue bars at the
    top right and two pale bars at the lower left. Drawn for SCREEN_GLOW about 1.0, so it reads as a dim screen."""
    from PIL import Image, ImageDraw
    im = Image.new("RGB", (W, H), (60, 68, 105))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, int(H * 0.13)), fill=(75, 88, 141))
    d.rectangle((int(W * 0.42), int(H * 0.26), int(W * 0.92), int(H * 0.36)), fill=(116, 156, 226))
    d.rectangle((int(W * 0.55), int(H * 0.42), int(W * 0.92), int(H * 0.50)), fill=(116, 156, 226))
    d.rectangle((int(W * 0.06), int(H * 0.62), int(W * 0.50), int(H * 0.72)), fill=(215, 218, 228))
    d.rectangle((int(W * 0.06), int(H * 0.78), int(W * 0.30), int(H * 0.86)), fill=(215, 218, 228))
    return im


TERM_LINES = ["Transcript generated \u2014 162 segments, 12m 04s",
              "Feedback moments detected \u2014 14",
              "Screenshots extracted \u2014 14",
              "Visual analysis complete \u2014 14 items",
              "Synthesizing final feedback..."]


def draw_terminal(p):
    """p 0..1: command types in (first 30%), then the checks tick off one by one."""
    from PIL import Image, ImageDraw
    im = Image.new("RGB", (W, H), (14, 17, 26))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 34), fill=(30, 34, 46))
    for k, c in enumerate(((236, 95, 90), (240, 190, 70), (98, 200, 100))):
        d.ellipse((16 + k * 24, 11, 28 + k * 24, 23), fill=c)
    d.text((W / 2, 17), "terminal", font=_font(MONO, 16), fill=(150, 155, 170), anchor="mm")
    cmd_pre, cmd_arg = "video2prompt analyze ", "input/client-feedback.mp4"
    full = cmd_pre + cmd_arg
    n = int(len(full) * min(1.0, p / 0.3))
    typed = full[:n]
    f = _font(MONO, 36)
    d.text((40, 66), "$", font=f, fill=(120, 220, 140))
    d.text((80, 66), typed[:len(cmd_pre)], font=f, fill=(235, 235, 240))
    if n > len(cmd_pre):
        x = 70 + d.textlength(cmd_pre, font=f)
        d.text((x, 70), typed[len(cmd_pre):], font=f, fill=(110, 190, 255))
    if p < 0.3:
        x = 80 + d.textlength(typed, font=f)
        d.rectangle((x + 2, 70, x + 18, 104), fill=(235, 235, 240))
        return im
    q = (p - 0.3) / 0.7
    shown = min(len(TERM_LINES), int(q * len(TERM_LINES) * 1.05) + 1)
    for k in range(shown):
        y = 160 + k * 70
        last = k == len(TERM_LINES) - 1
        mark, col = ("~", (240, 200, 90)) if last else ("✓", (110, 220, 130))
        d.text((40, y), mark, font=_font(MONO_B, 36), fill=col)
        d.text((88, y), TERM_LINES[k], font=f, fill=(215, 218, 228))
    bar = min(1.0, q * 1.1)
    d.rounded_rectangle((40, 540, 40 + 700, 552), 6, fill=(40, 46, 62))
    d.rounded_rectangle((40, 540, 40 + int(700 * bar), 552), 6, fill=(110, 220, 130))
    return im


def draw_list(items, scroll, highlight):
    from PIL import Image, ImageDraw
    im = Image.new("RGB", (W, H), (250, 250, 252))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 34), fill=(232, 234, 240))
    d.text((W / 2, 17), "client-feedback.md", font=_font(MONO, 16), fill=(110, 115, 130), anchor="mm")
    y = 62
    if scroll == 0:
        d.text((36, y), "Client Feedback  ·  14 tasks", font=_font(SANS_B, 46), fill=(25, 28, 40))
        y += 86
    fT, fQ, fN, fS = _font(SANS_B, 36), _font(SANS, 30), _font(SANS_B, 28), _font(MONO_B, 24)
    for k, (iid, title, tm, quote, note) in enumerate(items[scroll:]):
        if y > H - 60:
            break
        if iid.startswith("UNCLEAR") and not any(x[0].startswith("UNCLEAR") for x in items[scroll:scroll + k]):
            d.text((36, y), "Needs clarification", font=_font(SANS_B, 40), fill=(25, 28, 40))
            y += 68
        h = 150 if note else 108
        if k + scroll == highlight:
            d.rounded_rectangle((18, y - 14, W - 18, y + h - 6), 14, fill=(255, 238, 150))
        d.rectangle((36, y, 44, y + h - 26), fill=(232, 96, 60) if not iid.startswith("UNCLEAR") else (230, 170, 40))
        head = f"{iid}  {title}"
        d.text((60, y - 4), head, font=fT, fill=(25, 28, 40))
        tw = d.textlength(head, font=fT)
        d.rounded_rectangle((60 + tw + 18, y, 60 + tw + 130, y + 38), 8, fill=(30, 34, 46))
        d.text((60 + tw + 74, y + 19), tm, font=fS, fill="white", anchor="mm")
        d.text((60, y + 48), f"\u201c{quote}\u201d", font=fQ, fill=(60, 64, 78))
        if note:
            d.text((60, y + 92), note, font=fN, fill=(30, 140, 85))
        y += h + 24
    return im


# ------------------------------------------------------------------ hooks
def screen_sequence(mod, ep_dir, lines, last_frame, fps):
    events = getattr(mod, "SCREEN", None)
    if not events:
        return
    items = getattr(mod, "FEEDBACK", [])
    out = os.path.join(ep_dir, "screen")
    seq = os.path.join(out, "seq")
    os.makedirs(seq, exist_ok=True)
    for f in os.listdir(seq):
        os.remove(os.path.join(seq, f))
    for f in os.listdir(out):
        if f.endswith(".png"):
            os.remove(os.path.join(out, f))
    timed = sorted((lines[li]["t"] + sec, st) for li, sec, st in events)
    cache = {}

    def image_for(t):
        cur, t0 = timed[0][1], timed[0][0]
        for tt, st in timed:
            if tt <= t:
                cur, t0 = st, tt
        if cur == "site":
            key = ("site",)
        elif cur in ("code", "dash", "dash_soft", "dash_bars", "dash_ref"):
            key = (cur,)
        elif cur[0] == "account":
            key = tuple(cur)
        elif cur[0] == "terminal":
            p = min(1.0, max(0.0, (t - t0) / cur[1]))
            key = ("terminal", round(p * 40) / 40)
        else:
            key = ("list", cur[1], cur[2])
        if key not in cache:
            if key[0] == "site":
                im = draw_site()
            elif key[0] == "code":
                im = draw_code()
            elif key[0] == "dash":
                im = draw_dash()
            elif key[0] == "dash_soft":
                im = draw_dash_soft()
            elif key[0] == "dash_bars":
                im = draw_dash_bars()
            elif key[0] == "dash_ref":
                im = draw_dash_ref()
            elif key[0] == "account":
                im = draw_account(*key[1:])
            elif key[0] == "terminal":
                im = draw_terminal(key[1])
            else:
                im = draw_list(items, key[1], key[2])
            path = os.path.join(out, f"state_{len(cache):03d}.png")
            im.save(path)
            cache[key] = path
        return cache[key]

    for f in range(1, last_frame + 1):
        os.symlink(os.path.abspath(image_for((f - 1) / fps)), os.path.join(seq, f"{f:04d}.png"))

    scr = bpy.data.objects["Monitor_Screen"]
    m = bpy.data.materials.new("M_ScreenImage")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    outn = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = float(bpy.context.scene.get("screen_glow", 1.6))
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.name = "ScreenImage"
    tex.extension = "CLIP"
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    nt.links.new(sep.outputs["X"], comb.inputs["X"])
    nt.links.new(sep.outputs["Z"], comb.inputs["Y"])
    nt.links.new(comb.outputs[0], tex.inputs["Vector"])
    nt.links.new(tex.outputs["Color"], em.inputs["Color"])
    nt.links.new(em.outputs[0], outn.inputs["Surface"])
    img = bpy.data.images.load(os.path.join(seq, "0001.png"), check_existing=False)
    img.source = "SEQUENCE"
    tex.image = img
    tex.image_user.frame_duration = last_frame
    tex.image_user.frame_start = 1
    tex.image_user.frame_offset = 0
    tex.image_user.use_auto_refresh = True
    scr.data.materials.clear()
    scr.data.materials.append(m)
    for ob in bpy.data.objects:                       # the fake code bars give way to the real screen
        if ob.name.startswith("Screen_Code_"):
            ob.hide_render = ob.hide_viewport = True


def rain(mod, ep_dir, last_frame):
    if not getattr(mod, "RAIN", False):
        return
    from PIL import Image, ImageDraw
    path = os.path.join(ep_dir, "screen", "rain.png")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    rnd = random.Random(5)
    S = 1024
    im = Image.new("L", (S, S), 0)
    d = ImageDraw.Draw(im)
    n, l0, l1, w = getattr(mod, "RAIN_STREAKS", (170, 40, 120, 2))   # count, length range (px), width
    for _ in range(n):                                # thin falling streaks (tileable vertically)
        x, y = rnd.uniform(0, S), rnd.uniform(0, S)
        ln = rnd.uniform(l0, l1)
        a = int(rnd.uniform(70, 190))
        for dy in (0, -S, S):
            d.line((x, y + dy, x + ln * 0.03, y + ln + dy), fill=a, width=w)
    im.save(path)
    WY = 1.35
    me = bpy.data.meshes.new("Rain")
    me.from_pydata([(-1.0, 0, 1.0), (1.0, 0, 1.0), (1.0, 0, 2.70), (-1.0, 0, 2.70)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new()
    for i, (u, v) in enumerate(((0, 0), (2, 0), (2, 1.7), (0, 1.7))):
        uv.data[i].uv = (u, v)
    ob = bpy.data.objects.new("Rain", me)
    ob.location = (0, WY - 0.12, 0)
    bpy.context.scene.collection.objects.link(ob)
    for attr in ("visible_diffuse", "visible_glossy", "visible_transmission", "visible_shadow"):
        if hasattr(ob, attr):
            setattr(ob, attr, False)
    m = bpy.data.materials.new("M_Rain")
    m.use_nodes = True
    m.blend_method = "BLEND" if hasattr(m, "blend_method") else None
    nt = m.node_tree
    nt.nodes.clear()
    outn = nt.nodes.new("ShaderNodeOutputMaterial")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(path, check_existing=False)
    tex.interpolation = "Linear"
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (0.75, 0.82, 1.0, 1)
    em.inputs["Strength"].default_value = float(getattr(mod, "RAIN_STRENGTH", 1.4))
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    nt.links.new(mp.outputs[0], tex.inputs["Vector"])
    op = float(getattr(mod, "RAIN_OPACITY", 1.0))                # fainter streaks
    if op != 1.0:
        mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"
        mul.inputs[1].default_value = op
        nt.links.new(tex.outputs["Color"], mul.inputs[0])
        nt.links.new(mul.outputs[0], mix.inputs["Fac"])
    else:
        nt.links.new(tex.outputs["Color"], mix.inputs["Fac"])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], outn.inputs["Surface"])
    ob.data.materials.append(m)
    # constant fall speed from the first frame to the last: a driver on the frame number
    # (keyframes eased in/out, so the rain started slow and sped up)
    fc = mp.inputs["Location"].driver_add("default_value", 1)
    fc.driver.type = "SCRIPTED"
    fc.driver.expression = "frame * %.6f" % (1.6 / 24.0)     # falls ~1.6 tiles a second


def _box(name, parent, loc, size, material, bevel=0.006):
    import bmesh
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * size[0] + loc[0], v.co.y * size[1] + loc[1], v.co.z * size[2] + loc[2]))
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.parent = parent
    me.materials.append(material)
    if bevel:
        md = ob.modifiers.new("Bevel", "BEVEL")
        md.width, md.segments, md.limit_method = bevel, 2, "ANGLE"
    return ob


def _flat_mat(name, col, rough=0.35, spec=0.5):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Roughness"].default_value = rough
    for key in ("Specular IOR Level", "Specular"):
        if key in b.inputs:
            b.inputs[key].default_value = spec
    return m


def reference_monitor():
    """Monitor modelled on the reference: slim black bezel, thicker chin with a grey strip,
    deep back housing, short wide neck, flat rectangular base, softened edges.
    Built in the Monitor empty's local space around the existing Monitor_Screen."""
    mon = bpy.data.objects["Monitor"]
    for n in ("Monitor_Bezel", "Monitor_Stand"):
        ob = bpy.data.objects.get(n)
        if ob:
            ob.hide_render = ob.hide_viewport = True
    body = _flat_mat("M_Mon_Body", (0.018, 0.019, 0.023), rough=0.32, spec=0.6)
    back = _flat_mat("M_Mon_Back", (0.03, 0.032, 0.038), rough=0.45, spec=0.4)
    strip = _flat_mat("M_Mon_Strip", (0.20, 0.21, 0.23), rough=0.3, spec=0.6)
    # screen: x -0.29..0.29, z 0.26..0.59, front face at y -0.0195
    _box("RefMon_Bezel", mon, (0, -0.004, 0.432), (0.608, 0.026, 0.348), body, 0.008)
    _box("RefMon_Chin", mon, (0, -0.005, 0.236), (0.608, 0.030, 0.052), body, 0.008)
    _box("RefMon_Strip", mon, (0, -0.0205, 0.232), (0.50, 0.002, 0.010), strip, 0)
    _box("RefMon_Back", mon, (0, 0.034, 0.415), (0.46, 0.050, 0.26), back, 0.02)
    _box("RefMon_Neck", mon, (0, 0.066, 0.17), (0.085, 0.030, 0.30), body, 0.01)
    _box("RefMon_Base", mon, (0, 0.03, 0.009), (0.30, 0.20, 0.018), body, 0.006)


# ------------------------------------------------------------------ account-settings screens
BLUE, RED, INK, GREY = (37, 99, 235), (214, 48, 49), (18, 20, 26), (84, 88, 98)
NAVI_ORANGE = (236, 120, 70)


def draw_account(page, highlight, modal, clock):
    """Light account-settings UI (reference): sidebar, header, red countdown pill + avatar top right,
    Navi's small orange dot bottom right; `highlight` gets Navi's orange outline + tip."""
    from PIL import Image, ImageDraw
    im = Image.new("RGB", (W, H), (250, 250, 252))
    d = ImageDraw.Draw(im)
    F = lambda sz, b=False: _font(SANS_B if b else SANS, round(sz * 1.2))   # bigger type: readable on camera
    boxes = {}
    # header
    d.rectangle((0, 0, W, 70), fill=(255, 255, 255))
    d.line((0, 70, W, 70), fill=(228, 230, 236), width=2)
    d.text((34, 22), "Account", font=F(26, True), fill=INK)
    d.text((34 + d.textlength("Account", font=F(26, True)) + 10, 24), "settings", font=F(24), fill=GREY)
    pill = (W - 470, 18, W - 82, 52)
    d.rounded_rectangle(pill, 17, fill=(253, 234, 234))
    d.ellipse((pill[0] + 14, 28, pill[0] + 28, 42), outline=RED, width=3)
    d.text((pill[0] + 38, 35), f"{clock}  ·  charges 12:00 AM", font=F(20, True), fill=RED, anchor="lm")
    av = (W - 66, 14, W - 24, 56)
    d.ellipse(av, fill=(124, 92, 220))
    d.text(((av[0] + av[2]) / 2, 35), "M", font=F(22, True), fill="white", anchor="mm")
    boxes["avatar"] = (av[0] - 6, av[1] - 6, av[2] + 6, av[3] + 6)
    # sidebar
    items = ["Home", "Personal info", "Security", "Payments", "Privacy", "Data"]   # no Subscriptions tab (script)
    cur = {"home": 0, "menu": 0, "plans": -1, "subscription": -1}[page]
    for k, it in enumerate(items):
        y = 100 + k * 50
        if k == cur:
            d.rounded_rectangle((16, y - 8, 230, y + 34), 10, fill=(232, 238, 252))
        d.text((34, y), it, font=F(22, k == cur), fill=BLUE if k == cur else (70, 74, 84))
    d.line((250, 70, 250, H), fill=(232, 234, 240), width=2)
    X = 290
    if page in ("home", "menu"):
        d.text((X, 104), "Welcome, Maya", font=F(44, True), fill=INK)
        d.text((X, 172), "Manage your info, plans and security.", font=F(22), fill=GREY)
        for k, (t1, t2) in enumerate((("Privacy check-up", "3 suggestions available"), ("Storage", "2.1 GB of 15 GB used"))):
            y = 222 + k * 150
            d.rounded_rectangle((X, y, X + 560, y + 124), 14, fill="white", outline=(226, 228, 236), width=2)
            d.text((X + 26, y + 26), t1, font=F(26, True), fill=INK)
            d.text((X + 26, y + 70), t2, font=F(20), fill=GREY)
    elif page == "plans":
        d.text((X, 104), "Plans", font=F(44, True), fill=INK)
        y = 186
        d.rounded_rectangle((X, y, X + 640, y + 250), 16, fill="white", outline=(226, 228, 236), width=2)
        d.text((X + 28, y + 26), "Pro — free trial", font=F(30, True), fill=INK)
        d.text((X + 28, y + 72), "Free until 12:00 AM tonight,", font=F(22), fill=GREY)
        d.text((X + 28, y + 108), "then $19.99 / month", font=F(22), fill=GREY)
        b = (X + 28, y + 160, X + 410, y + 216)
        d.rounded_rectangle(b, 12, fill=BLUE)
        d.text(((b[0] + b[2]) / 2, (b[1] + b[3]) / 2), "Manage my subscription", font=F(22, True), fill="white", anchor="mm")
        boxes["manage"] = (b[0] - 8, b[1] - 8, b[2] + 8, b[3] + 8)
    elif page == "subscription":
        d.text((X, 104), "Manage my subscription", font=F(40, True), fill=INK)
        y = 180
        d.rounded_rectangle((X, y, X + 700, y + 290), 16, fill="white", outline=(226, 228, 236), width=2)
        for k, (a, b2) in enumerate((("Plan", "Premium — free trial"), ("Next charge", "$19.99 at 12:00 AM"), ("Payment", "Visa •••• 4242"))):
            d.text((X + 28, y + 28 + k * 50), a, font=F(22), fill=GREY)
            d.text((X + 250, y + 28 + k * 50), b2, font=F(22, True), fill=INK)
        b = (X + 28, y + 196, X + 236, y + 252)
        d.rounded_rectangle(b, 12, outline=(200, 204, 214), width=2, fill="white")
        d.text(((b[0] + b[2]) / 2, (b[1] + b[3]) / 2), "Change plan", font=F(22, True), fill=INK, anchor="mm")
        c = (X + 260, y + 196, X + 610, y + 252)
        d.rounded_rectangle(c, 12, outline=RED, width=2, fill=(255, 245, 245))
        d.text(((c[0] + c[2]) / 2, (c[1] + c[3]) / 2), "Cancel subscription", font=F(22, True), fill=RED, anchor="mm")
        boxes["cancel"] = (c[0] - 8, c[1] - 8, c[2] + 8, c[3] + 8)
    if page == "menu":                                   # avatar dropdown
        m = (W - 400, 64, W - 20, 404)
        d.rounded_rectangle((m[0] + 4, m[1] + 6, m[2] + 4, m[3] + 6), 14, fill=(220, 222, 228))
        d.rounded_rectangle(m, 14, fill="white", outline=(222, 224, 232), width=2)
        d.text((m[0] + 24, m[1] + 22), "Maya", font=F(24, True), fill=INK)
        d.text((m[0] + 24, m[1] + 60), "maya@studio.mail", font=F(18), fill=GREY)
        for k, it in enumerate(("Your profile", "Plans", "Settings", "Sign out")):
            y = m[1] + 104 + k * 56
            d.text((m[0] + 24, y), it, font=F(24, it == "Plans"), fill=INK)
            if it == "Plans":
                boxes["plans"] = (m[0] + 10, y - 12, m[2] - 10, y + 40)
    if modal:                                           # lightly dimmed page + centred card (stays bright on camera)
        if modal == "offer":
            ov = Image.new("RGB", (W, H), (30, 32, 40))
            im = Image.blend(im, ov, 0.22)
            d = ImageDraw.Draw(im)
        mw, mh = (600, 300) if modal == "offer" else (680, 300)
        mx, my = (W - mw) // 2, (H - mh) // 2 + 20
        d.rounded_rectangle((mx, my, mx + mw, my + mh), 18, fill="white")
        cx = mx + mw // 2
        if modal == "offer":
            d.text((cx, my + 52), "Wait! Don't go", font=F(36, True), fill=INK, anchor="mm")
            d.text((cx, my + 104), "Get 50% off for the next 3 months.", font=F(22), fill=GREY, anchor="mm")
            b = (mx + 60, my + 148, mx + mw - 60, my + 206)
            d.rounded_rectangle(b, 12, fill=BLUE)
            d.text((cx, (b[1] + b[3]) / 2), "Keep my plan — 50% off", font=F(22, True), fill="white", anchor="mm")
            boxes["keep"] = (b[0] - 8, b[1] - 8, b[2] + 8, b[3] + 8)
            d.text((cx, my + 250), "Cancel anyway", font=F(22, True), fill=(120, 124, 134), anchor="mm")
            boxes["cancel_anyway"] = (cx - 110, my + 228, cx + 110, my + 272)
        else:
            d.rounded_rectangle((mx - 2, my - 2, mx + mw + 2, my + mh + 4), 20, outline=(214, 218, 228), width=3)
            d.ellipse((cx - 38, my + 34, cx + 38, my + 110), fill=(225, 246, 232))
            d.line((cx - 18, my + 72, cx - 4, my + 88, cx + 22, my + 56), fill=(34, 160, 84), width=8)
            d.text((cx, my + 162), "Your trial has been cancelled", font=F(30, True), fill=INK, anchor="mm")
            d.text((cx, my + 208), "You won't be charged.", font=F(22), fill=GREY, anchor="mm")
    if highlight in boxes:                              # Navi's guide outline + tip
        b = boxes[highlight]
        d.rounded_rectangle(b, 14, outline=NAVI_ORANGE, width=5)
        tip = {"avatar": "Click your profile picture", "plans": "Open Plans", "manage": "Manage my subscription",
               "cancel": "Cancel subscription", "cancel_anyway": "Cancel anyway", "keep": "An option — reconsider?"}[highlight]
        tw = d.textlength(tip, font=F(20, True)) + 36
        tx = min(max(b[0], 20), W - tw - 20)
        ty = b[3] + 12 if b[3] + 60 < H else b[1] - 58
        if highlight == "plans":                         # beside the dropdown, not over its items
            tx, ty = W - 400, 420                         # under the dropdown, clear of the page
        if highlight == "keep":                          # beside the offer card, not over "Cancel anyway"
            tx, ty = min(b[2] + 76, W - tw - 12), b[1] + 4
        d.rounded_rectangle((tx, ty, tx + tw, ty + 44), 10, fill=NAVI_ORANGE)
        d.text((tx + tw / 2, ty + 22), tip, font=F(20, True), fill="white", anchor="mm")
    d.ellipse((W - 70, H - 70, W - 26, H - 26), fill=NAVI_ORANGE)   # Navi's widget dot
    return im


# ------------------------------------------------------------------ Navi (guide character)
def _navi_mesh(mod=None):
    import bmesh
    mats = {"body": _flat_mat("M_Navi", (0.62, 0.13, 0.035), rough=0.5, spec=0.35),
            "eye": bpy.data.materials.new("M_NaviEye"), "arrow": _flat_mat("M_NaviArrow", (0.02, 0.02, 0.025), rough=0.5)}
    e = mats["eye"]; e.use_nodes = True
    nt = e.node_tree; nt.nodes.clear()
    o = nt.nodes.new("ShaderNodeOutputMaterial"); em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (1, 0.97, 0.92, 1); em.inputs["Strength"].default_value = float(getattr(mod, "NAVI_EYE_GLOW", 6.0))
    nt.links.new(em.outputs[0], o.inputs["Surface"])
    b = mats["body"]
    bs = next(n for n in b.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    for k in ("Emission Color", "Emission"):
        if k in bs.inputs:
            bs.inputs[k].default_value = (1.0, 0.42, 0.2, 1)
    if "Emission Strength" in bs.inputs:
        bs.inputs["Emission Strength"].default_value = 0.08
    root = bpy.data.objects.new("Navi_Root", None)
    bpy.context.scene.collection.objects.link(root)
    me = bpy.data.meshes.new("Navi_Body")
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=int(getattr(mod, "NAVI_SEGMENTS", 18)), radius1=0.062, radius2=0.062, depth=0.026)
    bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=__import__("mathutils").Matrix.Rotation(math.pi / 2, 3, "X"))
    bm.to_mesh(me); bm.free()
    body = bpy.data.objects.new("Navi_Body", me)
    bpy.context.scene.collection.objects.link(body)
    body.parent = root
    me.materials.append(b)
    md = body.modifiers.new("Bevel", "BEVEL"); md.width, md.segments = 0.008, 3
    body.data.polygons.foreach_set("use_smooth", [False] * len(body.data.polygons))
    if getattr(mod, "NAVI_RIM", False):                 # coin with a raised lip round a slightly sunken face (reference)
        prof = [(0.0, -0.0095), (0.045, -0.0095), (0.0475, -0.0150), (0.0545, -0.0175), (0.0605, -0.0140),
                (0.0635, -0.0060), (0.0640, 0.0070), (0.0600, 0.0125), (0.0, 0.0130)]
        bm = bmesh.new()
        vs = [bm.verts.new((r, y, 0)) for r, y in prof]
        es = [bm.edges.new((vs[i], vs[i + 1])) for i in range(len(vs) - 1)]
        bmesh.ops.spin(bm, geom=vs + es, axis=(0, 1, 0), cent=(0, 0, 0), steps=int(getattr(mod, "NAVI_SEGMENTS", 40)),
                       angle=2 * math.pi, use_duplicate=False)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
        for f in bm.faces:                               # lighter face inside the lip, so the ring reads (reference)
            if all((v.co.x ** 2 + v.co.z ** 2) ** 0.5 < 0.0452 and v.co.y < -0.009 for v in f.verts):
                f.material_index = 1
        bm.to_mesh(me); bm.free()
        me.materials.append(_flat_mat("M_NaviFace", (0.80, 0.24, 0.10), rough=0.55, spec=0.3))
        body.modifiers.remove(md)
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
        me.update()
    eyes = bpy.data.objects.new("Navi_Eyes", None)
    bpy.context.scene.collection.objects.link(eyes)
    eyes.parent = root
    eyes.location = (0, -0.0135, 0.014)
    for k, x in enumerate((-0.017, 0.017)):
        _box(f"Navi_Eye{k}", eyes, (x, 0, 0), (0.011, 0.003, 0.026), e, 0.002)
    am = bpy.data.meshes.new("Navi_Arrow")              # mouse-pointer arrow under the eyes
    pts = [(0.015, 0.015), (-0.019, 0.004), (-0.004, -0.004), (0.004, -0.019)]   # navigation arrow, pointing up-right (reference)
    bm = bmesh.new()
    vs = [bm.verts.new((x + 0.004, -0.0142, z - 0.020)) for x, z in pts]
    bm.faces.new(vs)
    bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=0.0015)
    bm.to_mesh(am); bm.free()
    arrow = bpy.data.objects.new("Navi_Arrow", am)
    bpy.context.scene.collection.objects.link(arrow)
    arrow.parent = root
    am.materials.append(mats["arrow"])
    lt = bpy.data.lights.new("Navi_Glow", "POINT")
    lt.energy, lt.color, lt.shadow_soft_size = 0.4, (1.0, 0.55, 0.3), 0.05
    lo = bpy.data.objects.new("Navi_Glow", lt)
    bpy.context.scene.collection.objects.link(lo)
    lo.parent = root
    lo.location = (0, 0.09, 0.02)               # behind: a warm halo on what is around it, not on its own face
    return root, eyes, lt


def navi(mod, lines, last_frame, fps, shot_at=None):
    """NAVI = True: the guide appears on her line-5 cue at the monitor's top-right corner (peeking in),
    bobs and glows while it talks, then floats out beside her face for the ending (NAVI_SPOTS)."""
    if not getattr(mod, "NAVI", False):
        return
    root, eyes, glow = _navi_mesh(mod)
    spots = getattr(mod, "NAVI_SPOTS", None)
    scr = bpy.data.objects["Monitor_Screen"]
    vs = [scr.matrix_world @ Vector(c) for c in scr.bound_box]
    c = sum(vs, Vector()) / 8
    ax = (scr.matrix_world.to_3x3() @ Vector((1, 0, 0))).normalized()
    n = (scr.matrix_world.to_3x3() @ Vector((0, -1, 0))).normalized()
    half = max((v - c).dot(ax) for v in vs)
    top = max(v.z for v in vs)
    A = c + ax * (half + float(getattr(mod, "NAVI_EDGE_OUT", 0.02))) + n * float(getattr(mod, "NAVI_EDGE_FRONT", 0.03))
    A.z = top - float(getattr(mod, "NAVI_EDGE_DROP", 0.01))
    B = Vector(spots["float"]) if spots else Vector((0.80, 0.05, 1.36))
    # the monitor can be cheated into another place for a shot (SHOT_XFORM): Navi's peek spot follows it
    mon = bpy.data.objects["Monitor"]
    from mathutils import Matrix
    mb = mon.matrix_world.copy()
    A_shot = {}
    for shot, d in getattr(mod, "SHOT_XFORM", {}).items():
        if "Monitor" in d:
            (x, y), rz, sc_ = d["Monitor"]
            rz = math.radians(rz) if rz is not None else mon.rotation_euler.z
            sc_ = sc_ or mon.scale.x
            m = Matrix.Translation((x, y, mon.location.z)) @ Matrix.Rotation(rz, 4, "Z") @ Matrix.Scale(sc_, 4)
            A_shot[shot] = (m @ mb.inverted()) @ A
    face_shot = getattr(mod, "NAVI_FACE_SHOT", {})
    face_a = getattr(mod, "NAVI_FACE_A", (0.30, -0.40, 1.05))
    face_b = getattr(mod, "NAVI_FACE_B", (0.45, 0.50, 1.36))
    face_c = getattr(mod, "NAVI_FACE_C", None)
    t_in = lines[getattr(mod, "NAVI_IN", 5)]["t"] - float(getattr(mod, "NAVI_IN_LEAD", 0.15))
    spot_shots = getattr(mod, "NAVI_SHOT_FLOAT", [])          # shots where Navi already floats beside her
    t_move = lines[getattr(mod, "NAVI_MOVE", 13)]["t"] - 0.6
    cam_line = getattr(mod, "NAVI_CAM_LINE", 14)
    t_cam = lines[cam_line]["t"] - 0.3 if cam_line is not None else 1e9

    def look(frm, to):
        d = Vector(to) - frm
        return d.to_track_quat("-Y", "Z").to_euler()

    def ease(x):
        x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)

    def env(t):
        for l in lines:
            if l["who"] == "N" and l["t"] <= t < l["t"] + l["d"]:
                i = int((t - l["t"]) * fps)
                return l["env"][i] if i < len(l["env"]) else 0.0
        return 0.0
    rnd = random.Random(11)
    blinks, tb = [], t_in + 1.2
    while tb < last_frame / fps:
        blinks.append(tb); tb += rnd.uniform(2.8, 5.0)
    for f in range(1, last_frame + 1):
        t = (f - 1) / fps
        w = ease((t - t_move) / 0.6)
        shot = shot_at.get(f) if shot_at else None
        p = B.copy() if shot in spot_shots else A_shot.get(shot, A).lerp(B, w)
        if shot in getattr(mod, "NAVI_SHOT_POS", {}):         # cheated spot for one shot (e.g. its close-up)
            p = Vector(mod.NAVI_SHOT_POS[shot])
        p = p + Vector((0, 0, 0.010 * math.sin(t * 2.4) + 0.025 * math.sin(math.pi * w)))
        root.location = p
        tgt = Vector(face_a).lerp(Vector(face_b), w)
        if face_c and t >= t_cam:
            tgt = Vector(face_c)
        if shot in face_shot and w < 0.5:
            tgt = Vector(face_shot[shot])
        if shot in getattr(mod, "NAVI_SHOT_TGT", {}):
            tgt = Vector(mod.NAVI_SHOT_TGT[shot])
        e = look(p, tgt)
        e.z += math.radians(6) * math.sin(t * 1.7)
        root.rotation_euler = e
        pop = ease((t - t_in) / 0.25) if t < t_in + 0.4 else 1.0
        e_ = env(t)
        s = pop * (1 + 0.06 * e_) * float(getattr(mod, "NAVI_SCALE", 1.0)) * getattr(mod, "NAVI_SHOT_SCALE", {}).get(shot, 1.0)
        root.scale = (s, s, s) if s > 0.001 else (0.001, 0.001, 0.001)
        root.keyframe_insert("location", frame=f)
        root.keyframe_insert("rotation_euler", frame=f)
        root.keyframe_insert("scale", frame=f)
        bl = 0.0
        for b0 in blinks:
            if b0 <= t < b0 + 0.16:
                bl = 1 - abs(2 * (t - b0) / 0.16 - 1)
        eyes.scale = (1, 1, 1 - 0.8 * bl)
        eyes.keyframe_insert("scale", frame=f)
        glow.energy = (0.4 + 0.8 * e_) * pop
        glow.keyframe_insert("energy", frame=f)
    for ob in (root, eyes):
        for fc in all_fcurves(ob.animation_data.action):
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"


def legs(mod):
    """MAYA_LEGS = True: low-poly trousers + shoes under the desk (the character is built as a half body),
    seated: hips on the chair, thighs forward under the desk, shins down, shoes on the floor."""
    if not getattr(mod, "MAYA_LEGS", False):
        return
    root = bpy.data.objects["Human_Root"]
    piv = Vector((root.location.x, root.location.y, 0))
    rz = root.rotation_euler.z
    pants = _flat_mat("M_Maya_Pants", (0.055, 0.06, 0.085), rough=0.7, spec=0.3)
    shoe = _flat_mat("M_Maya_Shoes", (0.80, 0.80, 0.78), rough=0.6, spec=0.3)
    sole = _flat_mat("M_Maya_Soles", (0.25, 0.25, 0.27), rough=0.8, spec=0.2)
    holder = bpy.data.objects.new("Maya_Legs", None)
    bpy.context.scene.collection.objects.link(holder)
    holder.location = piv
    holder.rotation_euler.z = rz
    # local space: she faces -y; offsets from her root
    _box("Maya_Hips", holder, (0, 0.0, 0.62), (0.44, 0.32, 0.20), pants, 0.03)
    for k, x in enumerate((-0.11, 0.11)):
        _box(f"Maya_Thigh{k}", holder, (x, -0.19, 0.545), (0.17, 0.42, 0.14), pants, 0.03)
        _box(f"Maya_Shin{k}", holder, (x, -0.36, 0.27), (0.14, 0.14, 0.50), pants, 0.03)
        _box(f"Maya_Shoe{k}", holder, (x, -0.42, 0.045), (0.15, 0.25, 0.08), shoe, 0.02)
        _box(f"Maya_Sole{k}", holder, (x, -0.42, 0.008), (0.155, 0.255, 0.016), sole, 0.005)


def desk_props(mod):
    """Extra desk dressing (reference): a stack of books, an orange sticky note, notepad + pen."""
    for name, (kind, loc, rz) in getattr(mod, "DESK_PROPS", {}).items():
        holder = bpy.data.objects.new(name, None)
        bpy.context.scene.collection.objects.link(holder)
        holder.location, holder.rotation_euler.z = tuple(loc[:3]), math.radians(rz)
        if kind == "books":
            cols = list(loc[3]) if len(loc) > 3 else [(0.85, 0.55, 0.12), (0.18, 0.32, 0.55), (0.80, 0.30, 0.18), (0.25, 0.45, 0.35)]
            z = 0
            for k, col in enumerate(cols):
                h = 0.028 + 0.006 * (k % 2)
                _box(f"{name}_{k}", holder, (0.004 * (k % 3), 0.003 * k, z + h / 2), (0.20 - 0.012 * k, 0.14, h),
                     _flat_mat(f"M_{name}_{k}", col, rough=0.6), 0.003)
                z += h
        elif kind == "bokeh":                              # glowing city windows past the glass -> soft discs
            n, (x0, x1), (z0, z1) = loc[3], loc[4], loc[5]
            rr = random.Random(3)
            mats = []
            bcols = list(loc[6]) if len(loc) > 6 else [(1.0, 0.72, 0.32), (0.40, 0.65, 1.0), (1.0, 0.85, 0.55)]
            bsz = loc[7] if len(loc) > 7 else 1.0                  # size multiplier for the glowing rectangles
            for k, col in enumerate(bcols):
                m = bpy.data.materials.new(f"M_Bokeh{k}"); m.use_nodes = True
                nt = m.node_tree; nt.nodes.clear()
                o = nt.nodes.new("ShaderNodeOutputMaterial"); em = nt.nodes.new("ShaderNodeEmission")
                em.inputs["Color"].default_value = (*col, 1); em.inputs["Strength"].default_value = 14.0
                nt.links.new(em.outputs[0], o.inputs["Surface"]); mats.append(m)
            holder.location = (0, loc[1], 0)
            for k in range(n):
                sz = rr.uniform(0.025, 0.05) * bsz
                _box(f"{name}_{k}", holder, (rr.uniform(x0, x1), rr.uniform(-0.1, 0.4), rr.uniform(z0, z1)), (sz, 0.01, sz * 1.3),
                     mats[k % len(mats)] if (len(loc) > 6 or rr.random() > 0.25) else mats[1], 0)
        elif kind == "panel":                              # dark modesty panel under the desk front (reference)
            w = loc[3] if len(loc) > 3 else 1.6
            ph = loc[4] if len(loc) > 4 else 0.64
            holder.location = loc[:3]
            _box(f"{name}_0", holder, (0, 0, 0), (w, 0.02, ph), _flat_mat(f"M_{name}", (0.035, 0.025, 0.022), rough=0.8, spec=0.2), 0.004)
        elif kind == "glasswall":                          # floor-to-ceiling window: thin black bars, dark sill (reference)
            xs, zs, (x0, x1), (z0, z1), sill = loc[3:]
            blk = _flat_mat(f"M_{name}", (0.008, 0.008, 0.010), rough=0.6, spec=0.2)
            for k, x in enumerate(xs):
                _box(f"{name}_v{k}", holder, (x, 0, (z0 + z1) / 2), (0.045, 0.08, z1 - z0), blk, 0.004)
            for k, z in enumerate(zs):
                _box(f"{name}_h{k}", holder, ((x0 + x1) / 2, 0, z), (x1 - x0, 0.08, 0.045), blk, 0.004)
            _box(f"{name}_sill", holder, ((x0 + x1) / 2, 0, sill / 2), (x1 - x0, 0.08, sill), blk, 0.004)
        elif kind == "archlamp":                           # desk lamp: pole, short arm, head tilted down, glowing bulb (reference)
            h, arm, tilt = loc[3], loc[4], loc[5]
            metal = _flat_mat(f"M_{name}", (0.07, 0.045, 0.03), rough=0.45, spec=0.4)
            _box(f"{name}_base", holder, (0, 0, 0.01), (0.14, 0.14, 0.02), metal, 0.01)
            _box(f"{name}_pole", holder, (0, 0, h / 2), (0.018, 0.018, h), metal, 0.004)
            a = _box(f"{name}_arm", holder, (-arm / 2, 0, h), (arm, 0.016, 0.016), metal, 0.004)
            import bmesh
            me = bpy.data.meshes.new(f"{name}_head"); bm = bmesh.new()
            bmesh.ops.create_cone(bm, cap_ends=False, segments=10, radius1=0.085, radius2=0.03, depth=0.13)
            bm.to_mesh(me); bm.free()
            head = bpy.data.objects.new(f"{name}_head", me); bpy.context.scene.collection.objects.link(head)
            head.parent = holder; head.data.materials.append(metal)
            head.location = (-arm, 0, h - 0.02)
            head.rotation_euler = (0, math.radians(tilt), 0)             # opening points down and toward -x
            for poly in me.polygons: poly.use_smooth = False
            bulbm = bpy.data.materials.new(f"M_{name}_bulb"); bulbm.use_nodes = True
            nt = bulbm.node_tree; nt.nodes.clear()
            o_ = nt.nodes.new("ShaderNodeOutputMaterial"); em = nt.nodes.new("ShaderNodeEmission")
            em.inputs["Color"].default_value = (1.0, 0.85, 0.6, 1); em.inputs["Strength"].default_value = 40.0
            nt.links.new(em.outputs[0], o_.inputs["Surface"])
            off = Vector((-math.sin(math.radians(tilt)), 0, -math.cos(math.radians(tilt)))) * 0.045
            bulb = _box(f"{name}_bulb", holder, tuple(Vector((-arm, 0, h - 0.02)) + off), (0.05, 0.05, 0.05), bulbm, 0.024)
            ld = bpy.data.lights.new(f"{name}_light", "POINT"); ld.energy = 25; ld.color = (1.0, 0.62, 0.3); ld.shadow_soft_size = 0.03
            lo = bpy.data.objects.new(f"{name}_light", ld); bpy.context.scene.collection.objects.link(lo)
            lo.parent = holder; lo.location = tuple(Vector((-arm, 0, h - 0.02)) + off * 2.2)
        elif kind == "lunch":                              # two-tier lunch box with a cloth knot on top (reference: lunch from mom)
            red = _flat_mat(f"M_{name}_box", (0.80, 0.22, 0.08), rough=0.45)
            lid = _flat_mat(f"M_{name}_lid", (0.95, 0.55, 0.12), rough=0.5)
            leaf = _flat_mat(f"M_{name}_leaf", (0.18, 0.50, 0.20), rough=0.6)
            _box(f"{name}_0", holder, (0, 0, 0.025), (0.18, 0.12, 0.05), red, 0.008)
            _box(f"{name}_1", holder, (0, 0, 0.055), (0.185, 0.125, 0.012), lid, 0.004)
            _box(f"{name}_2", holder, (0, 0, 0.085), (0.17, 0.11, 0.045), red, 0.008)
            _box(f"{name}_3", holder, (0, 0, 0.112), (0.175, 0.115, 0.012), lid, 0.004)
            _box(f"{name}_4", holder, (0.02, 0.0, 0.128), (0.05, 0.035, 0.02), leaf, 0.006)
            _box(f"{name}_5", holder, (-0.02, 0.01, 0.126), (0.035, 0.03, 0.016), leaf, 0.006)
        elif kind == "sticky":
            _box(f"{name}_0", holder, (0, 0, 0.002), (0.07, 0.07, 0.004), _flat_mat(f"M_{name}", getattr(mod, "STICKY_COLOR", (0.95, 0.42, 0.12)), rough=0.7), 0)
        elif kind == "notepad":
            _box(f"{name}_0", holder, (0, 0, 0.003), (0.16, 0.22, 0.006), _flat_mat(f"M_{name}", (0.93, 0.92, 0.88), rough=0.8), 0.001)
            pen = _box(f"{name}_pen", holder, (0.03, 0.0, 0.010), (0.010, 0.15, 0.010), _flat_mat(f"M_{name}_pen", (0.15, 0.45, 0.42), rough=0.4), 0.003)
            pen.rotation_euler.z = math.radians(25)


def desk_layout(mod):
    """DESK_LAYOUT = {object: ((x, y), rot_z_deg, scale)} re-dresses the desk for one episode;
    DESK_HIDE = [objects] clears props off it. Claude's focus target and rim light follow him.
    DESK_SHIFT = (dx, dy, dz) slides the whole desk (e.g. so she sits at its centre)."""
    ds = getattr(mod, "DESK_SHIFT", None)
    if ds:
        bpy.data.objects["Desk"].location += Vector(ds)
    for name, (xy, rz, scl) in getattr(mod, "DESK_LAYOUT", {}).items():
        ob = bpy.data.objects[name]
        d = Vector((xy[0], xy[1], ob.location.z)) - ob.location
        if name == "Mascot_Root":
            for extra in ("Mascot_FocusTarget", "Rim_MascotWarm"):
                e = bpy.data.objects.get(extra)
                if e and e.parent is None:
                    e.location += d
        ob.location += d
        if name == "DeskLamp" and bpy.data.objects.get("Practical_DeskLamp"):
            bpy.data.objects["Practical_DeskLamp"].location += d
        if rz is not None:
            ob.rotation_euler.z = math.radians(rz)
        if scl:
            ob.scale = tuple(scl) if isinstance(scl, (tuple, list)) else (scl, scl, scl)   # (sx, sy, sz) squashes
    dl = float(getattr(mod, "DESK_EXTEND_LEFT", 0.0))
    if dl:                                                           # longer desk toward -X; right end stays put
        desk = bpy.data.objects["Desk"]
        desk.scale.x *= (1.70 + dl) / 1.70
        desk.location.x -= dl / 2
    dr = float(getattr(mod, "DESK_EXTEND_RIGHT", 0.0))
    if dr:                                                           # longer desk toward +X; left end stays put
        desk = bpy.data.objects["Desk"]
        cur = 1.70 * desk.scale.x                                    # current width (after DESK_EXTEND_LEFT)
        desk.scale.x *= (cur + dr) / cur
        desk.location.x += dr / 2
    df = float(getattr(mod, "DESK_EXTEND_FRONT", 0.0))
    if df:                                                           # deeper desk toward the camera (-Y); back edge stays put
        desk = bpy.data.objects["Desk"]
        desk.scale.y *= (0.70 + df) / 0.70
        desk.location.y -= df / 2
    db = float(getattr(mod, "DESK_EXTEND_BACK", 0.0))
    if db:                                                           # deeper desk toward her (+Y); front edge stays put,
        desk = bpy.data.objects["Desk"]                              # so no gap between the desk and her body
        cur = 0.70 * desk.scale.y
        desk.scale.y *= (cur + db) / cur
        desk.location.y += db / 2
    dz = float(getattr(mod, "DESK_RAISE", 0.0))                     # taller table: desk scales up from the floor,
    if dz:                                                             # everything standing on it rises with it
        desk = bpy.data.objects["Desk"]
        top = 0.75                                                     # standard desk top height
        desk.scale.z *= (top + dz) / top
        for name in ("Monitor", "Keyboard", "Mug", "StickyNotes", "Mascot_Root", "Mascot_FocusTarget",
                     "Rim_MascotWarm", "Plant", "DeskLamp", "Practical_DeskLamp", "Fill_MonitorGlow"):
            ob = bpy.data.objects.get(name)
            if ob and ob.parent is None:
                ob.location.z += dz
    if getattr(mod, "MUG_HANDLE_FIX", False):                         # one clean C-shaped handle (no overlapping boxes)
        import bmesh
        mb = bpy.data.objects["Mug_Body"]
        bm = bmesh.new(); bm.from_mesh(mb.data); bm.verts.ensure_lookup_table()
        seen, islands = set(), []
        for v in bm.verts:
            if v in seen:
                continue
            isl, stack = [], [v]
            while stack:
                u = stack.pop()
                if u in seen:
                    continue
                seen.add(u); isl.append(u)
                stack.extend(e.other_vert(u) for e in u.link_edges)
            islands.append(isl)
        for isl in islands:
            if len(isl) <= 8:
                bmesh.ops.delete(bm, geom=isl, context="VERTS")
        outline = [(0.040, 0.083), (0.073, 0.083), (0.073, 0.022), (0.040, 0.022),
                   (0.040, 0.032), (0.063, 0.032), (0.063, 0.073), (0.040, 0.073)]
        front = [bm.verts.new((x, -0.006, z)) for x, z in outline]
        back = [bm.verts.new((x, 0.006, z)) for x, z in outline]
        n = len(outline)
        for q in ((0, 1, 6, 7), (1, 2, 5, 6), (2, 3, 4, 5)):        # C shape as three quads per side
            bm.faces.new([front[i] for i in q])
            bm.faces.new([back[i] for i in reversed(q)])
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((front[j], front[i], back[i], back[j]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(mb.data); bm.free(); mb.data.update()
    if getattr(mod, "MONITOR_MODEL", None) == "reference":
        reference_monitor()
    msd = getattr(mod, "MONITOR_SCREEN_DROP", 0.0)                    # lower the screen onto a shorter neck; base stays on the desk
    if msd:
        for name in ("Monitor_Screen", "Monitor_Bezel"):
            ob = bpy.data.objects.get(name)
            if ob:
                mw = ob.matrix_world.copy(); mw.translation.z -= msd; ob.matrix_world = mw
        bpy.context.view_layer.update()
    for name, dz in getattr(mod, "DESK_DROP", {}).items():           # sink a prop's stand into the desk
        bpy.data.objects[name].location.z -= dz
    bpy.context.view_layer.update()
    ml = getattr(mod, "MONITOR_LIGHT", None)                          # the screen lights her face (reference)
    if ml:
        energy, color, target = ml
        scr = bpy.data.objects["Monitor_Screen"]
        vs = [scr.matrix_world @ Vector(c) for c in scr.bound_box]
        c = sum(vs, Vector()) / 8
        n = (scr.matrix_world.to_3x3() @ Vector((0, -1, 0))).normalized()
        ld = bpy.data.lights.new("Screen_Glow", "AREA")
        ld.energy, ld.color, ld.shape = energy, color, "RECTANGLE"
        ld.size, ld.size_y = 0.55, 0.32
        lo = bpy.data.objects.new("Screen_Glow", ld)
        bpy.context.scene.collection.objects.link(lo)
        lo.location = c + n * 0.03
        lo.rotation_euler = (Vector(target) - lo.location).to_track_quat("-Z", "Y").to_euler()
    for name, (energy, loc, tgt) in getattr(mod, "LIGHT_SET", {}).items():   # re-aim a set light (e.g. warm key on her face)
        lo = bpy.data.objects.get(name)
        if lo:
            lo.data.energy = energy
            if loc:
                lo.location = loc
            if tgt:
                lo.rotation_euler = (Vector(tgt) - lo.location).to_track_quat("-Z", "Y").to_euler()
    for name, sz in getattr(mod, "LIGHT_SIZE", {}).items():          # bigger area light -> softer shadows
        lo = bpy.data.objects.get(name)
        if lo and lo.type == "LIGHT" and hasattr(lo.data, "size"):
            lo.data.size = sz
    for name, col in getattr(mod, "LIGHT_COLORS", {}).items():
        if bpy.data.objects.get(name):
            bpy.data.objects[name].data.color = col
    if getattr(mod, "MONITOR_BEZEL", None):                          # thick black bezel + chin (reference)
        sx, sz, chin = mod.MONITOR_BEZEL
        bz = bpy.data.objects["Monitor_Bezel"]
        cz = sum(v.co.z for v in bz.data.vertices) / len(bz.data.vertices)
        for v in bz.data.vertices:
            v.co.x *= sx
            v.co.z = cz + (v.co.z - cz) * sz - (chin if v.co.z < cz else 0.0)
    for oname, col in getattr(mod, "OBJ_COLORS", {}).items():       # own material for one object (e.g. her collar)
        ob = bpy.data.objects.get(oname)
        if ob and ob.data.materials:
            m = ob.data.materials[0].copy(); m.name = f"M_{oname}_own"
            for n in m.node_tree.nodes:
                if n.type == "BSDF_PRINCIPLED":
                    n.inputs["Base Color"].default_value = (*col, 1)
            for i in range(len(ob.data.materials)):
                ob.data.materials[i] = m
    for mname, col in getattr(mod, "PROP_COLORS", {}).items():      # e.g. dark keycaps (reference)
        m = bpy.data.materials.get(mname)
        if m and m.use_nodes:
            for n in m.node_tree.nodes:
                if n.type == "BSDF_PRINCIPLED":
                    n.inputs["Base Color"].default_value = (*col, 1)
    cg = getattr(mod, "CITY_GLOW", None)                             # brighter window lights -> big bokeh
    if cg:
        for m in bpy.data.materials:
            if m.name.startswith("M_CityLight") and m.use_nodes:
                b = m.node_tree.nodes.get("Principled BSDF")
                if b:
                    b.inputs["Emission Strength"].default_value *= cg
    for name in getattr(mod, "DESK_HIDE", []):
        root = bpy.data.objects.get(name)
        if not root:
            continue
        for ob in [root] + list(root.children_recursive):
            ob.hide_render = ob.hide_viewport = True
    bpy.context.view_layer.update()


def screen_cam(mod):
    """Cam_Screen = "auto": square on to the monitor, screen filling the frame, keyboard edge below."""
    spec = getattr(mod, "EXTRA_CAMS", {}).get("Cam_Screen")
    if spec != "auto":
        return
    scr = bpy.data.objects["Monitor_Screen"]
    vs = [scr.matrix_world @ Vector(c) for c in scr.bound_box]
    c = sum(vs, Vector()) / 8
    n = (scr.matrix_world.to_3x3() @ Vector((0, -1, 0))).normalized()
    width = max((a - b).length for a in vs for b in vs if abs(a.z - b.z) < 1e-4)
    dist = width * 2.0
    loc = c + n * dist + Vector((0, 0, 0.10))           # above the desk props, looking slightly down
    tgt = c + Vector((0, 0, 0.02))
    mod.EXTRA_CAMS["Cam_Screen"] = (tuple(loc), tuple(tgt), 41, 4.0, dist)


def extra_cams(mod):
    sc = bpy.context.scene
    desk_layout(mod)
    desk_props(mod)
    legs(mod)
    screen_cam(mod)
    if getattr(mod, "CHIN_STYLE", None):
        sc["chin_style"] = mod.CHIN_STYLE
    if getattr(mod, "SITE_X", None) is not None:
        sc["site_x"] = mod.SITE_X
    if getattr(mod, "SCREEN_GLOW", None):
        sc["screen_glow"] = mod.SCREEN_GLOW
    if getattr(mod, "ARM_DROP", None):
        sc["arm_drop"] = list(mod.ARM_DROP)
    if getattr(mod, "ARM_RAISE", None):                       # where her hand lifts to on a 'gesture' line
        sc["arm_raise"] = list(mod.ARM_RAISE)
    if getattr(mod, "TYPING", None):
        sc["typing"] = [list(p) for p in mod.TYPING]
    if getattr(mod, "TORSO_DOWN", None):                      # jacket + top reach down into the desk (no gap under her)
        sc["torso_down"] = float(mod.TORSO_DOWN)
    if getattr(mod, "CHIN_HOLD", False):
        sc["chin_hold"] = 1
    if getattr(mod, "PHONE_TARGET", None):                    # Maya holds a phone (reference)
        sc["phone_target"] = list(mod.PHONE_TARGET)
        sc["phone_until"] = int(getattr(mod, "PHONE_UNTIL", 0))
        sc["phone_from"] = int(getattr(mod, "PHONE_FROM", 0))
        sc["phone_from_early"] = float(getattr(mod, "CUT_EARLY", {}).get(int(getattr(mod, "PHONE_FROM", 0)), 0.0))   # phone is in hand from that line's (early) cut
        for k in ("BLINK_EVERY", "SQUINT_Z"):
            if getattr(mod, k, None) is not None:
                sc[k.lower()] = getattr(mod, k)
        if getattr(mod, "PHONE_HIDE_SHOTS", None):
            sc["phone_hide_shots"] = list(mod.PHONE_HIDE_SHOTS)
        if getattr(mod, "PHONE_PLAIN", False):
            sc["phone_plain"] = True
        for k in ("PHONE_POS", "PHONE_HAND_COLOR", "PHONE_MATERIAL"):
            if getattr(mod, k, None):
                sc[k.lower()] = list(getattr(mod, k))
        if getattr(mod, "STATIC_RIG", False):
            sc["static_rig"] = True
            sc["pupil_phone_dz"] = float(getattr(mod, "PUPIL_PHONE_DZ", 0.0))
            sc["pupil_phone_dx"] = float(getattr(mod, "PUPIL_PHONE_DX", 0.0))
            sc["brow_phone_dz"] = float(getattr(mod, "BROW_PHONE_DZ", 0.0))
            sc["head_phone_pitch"] = float(getattr(mod, "HEAD_PHONE_PITCH", 0.0))
            sc["head_yaw"] = float(getattr(mod, "HEAD_YAW", 0.0))
            sc["pupil_dx"] = float(getattr(mod, "PUPIL_DX", 0.0))
            if getattr(mod, "HEAD_YAW_PHONE", None) is not None:
                sc["head_yaw_phone"] = float(mod.HEAD_YAW_PHONE)
            sc["typing_reach"] = float(getattr(mod, "TYPING_REACH", 1.0))
            if getattr(mod, "TYPING_REACH_ARMS", None):                      # per-arm reach (right, left), e.g. both hands meet on a mug
                sc["typing_reach_arms"] = [float(x) for x in mod.TYPING_REACH_ARMS]
            sc["mitten_hands"] = bool(getattr(mod, "MITTEN_HANDS", False))
            sc["mitten_push"] = float(getattr(mod, "MITTEN_PUSH", 0.0))
            sc["static_shot_pos"] = bool(getattr(mod, "MASCOT_SHOT_POS", {}))
            sc["squint_x"] = float(getattr(mod, "SQUINT_X", 1.0))
        if getattr(mod, "PHONE_REACH", None):
            sc["phone_reach"] = float(mod.PHONE_REACH)
        if getattr(mod, "PHONE_HAND_SCALE", None):
            sc["phone_hand_scale"] = float(mod.PHONE_HAND_SCALE)
        for k in ("PHONE_OFFSET", "PHONE_ROT", "PHONE_COLOR", "PHONE_SIZE", "PHONE_GLOW", "PHONE_GLOW_LOC"):
            if getattr(mod, k, None):
                sc[k.lower()] = list(getattr(mod, k))
    if getattr(mod, "CHEEK_TARGET", None):
        sc["cheek_target"] = mod.CHEEK_TARGET
    if getattr(mod, "MASCOT_ROT_Z", None) is not None:          # episode turns Claude (pose only)
        bpy.data.objects["Mascot_Root"].rotation_euler.z = math.radians(mod.MASCOT_ROT_Z)
    for name, (loc, tgt, lens, fstop, fdist) in getattr(mod, "EXTRA_CAMS", {}).items():
        cam = bpy.data.objects.get(name)
        if not cam:
            cd = bpy.data.cameras.new(name)
            cam = bpy.data.objects.new(name, cd)
            bpy.context.scene.collection.objects.link(cam)
        cam.data.sensor_fit = "AUTO"
        cam.data.clip_start = 0.01
        cam.data.lens = lens
        cam.data.dof.use_dof = True
        cam.data.dof.aperture_fstop = fstop
        cam.data.dof.focus_distance = fdist
        cam.location = loc
        cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
