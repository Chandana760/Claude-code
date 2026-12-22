"""Phone screens for the "I'll go where you look" reel, and the Blender hook that puts them on her phone.

Phone (600x1046, the screen of PHONE_SIZE):
  home     her Home Screen: pale teal wallpaper, a row of plain app icons (no real app logos)
  widget   Claude's new widget on top: leads yesterday 42, ad spend, converted, next call
  live     the same widget, now marked Live from her lead tracker
  chart    the widget turns into a chart: leads over the last 7 days
  share    the Glance widget page: preview, details, share link, Subscribe
The monitor keeps the set's own blue code screen (reference).
Look: clean iOS-like type (Inter), dark rounded widget card, green numbers like the reference widget.
"""
import math
import os
from PIL import Image, ImageDraw, ImageFont

FD = "/usr/share/fonts/opentype/inter/"
_fc = {}


def F(w, s):
    k = (w, s)
    if k not in _fc:
        _fc[k] = ImageFont.truetype(FD + f"Inter-{w}.otf", s)
    return _fc[k]


PW, PH = 600, 1046
INK, MUTED, LINE = (17, 19, 24), (120, 124, 134), (228, 230, 235)
GREEN, AMBER, CARD = (52, 211, 110), (250, 196, 60), (26, 28, 33)
RUPEE = "\u20b9"


def _wall():
    """pale teal wallpaper, a touch lighter at the top (reference)"""
    im = Image.new("RGB", (PW, PH)); d = ImageDraw.Draw(im)
    for y in range(PH):
        k = y / PH
        d.line((0, y, PW, y), fill=(int(190 - 22 * k), int(214 - 18 * k), int(210 - 16 * k)))
    return im, d


def _status(d, dark=True):
    c = INK if dark else (255, 255, 255)
    d.text((58, 46), "9:41", font=F("SemiBold", 28), fill=c, anchor="lm")
    d.rounded_rectangle((PW // 2 - 92, 26, PW // 2 + 92, 68), 21, fill=(8, 8, 10))     # island
    d.ellipse((PW // 2 - 76, 40, PW // 2 - 62, 54), fill=(255, 59, 48))                  # red dot: screen recording on (reference)
    x = PW - 150                                                                      # signal bars, wifi, battery
    for k in range(4):
        d.rectangle((x + k * 9, 54 - 6 - k * 4, x + k * 9 + 5, 54), fill=c)
    d.pieslice((x + 44, 34, x + 74, 64), 225, 315, fill=c)
    d.rounded_rectangle((x + 84, 38, x + 124, 56), 5, outline=c, width=2)
    d.rectangle((x + 87, 41, x + 115, 53), fill=c)


def _icon(im, d, x, y, kind, s=104):
    """plain generic app icons: mail, calendar, notes, camera (no brand marks)"""
    r = 24
    if kind == "mail":
        d.rounded_rectangle((x, y, x + s, y + s), r, fill=(52, 120, 246))
        d.rectangle((x + 22, y + 32, x + s - 22, y + s - 32), fill="white")
        d.line((x + 22, y + 32, x + s // 2, y + s // 2 + 4, x + s - 22, y + 32), fill=(52, 120, 246), width=5)
    elif kind == "cal":
        d.rounded_rectangle((x, y, x + s, y + s), r, fill="white")
        d.text((x + s // 2, y + 24), "TUE", font=F("SemiBold", 18), fill=(230, 60, 50), anchor="mm")
        d.text((x + s // 2, y + 64), "23", font=F("Regular", 48), fill=INK, anchor="mm")
    elif kind == "notes":
        d.rounded_rectangle((x, y, x + s, y + s), r, fill=(255, 255, 255))
        d.rounded_rectangle((x, y, x + s, y + 30), r, fill=(252, 204, 60)); d.rectangle((x, y + 18, x + s, y + 30), fill=(252, 204, 60))
        for k in range(3):
            d.line((x + 18, y + 50 + k * 16, x + s - 18, y + 50 + k * 16), fill=(205, 205, 210), width=3)
    elif kind == "eyes":
        d.rounded_rectangle((x, y, x + s, y + s), r, fill="white")
        for ex in (x + s // 2 - 20, x + s // 2 + 20):
            d.ellipse((ex - 17, y + 30, ex + 17, y + 74), fill="white", outline=INK, width=4)
            d.ellipse((ex - 9, y + 46, ex + 7, y + 66), fill=INK)
    elif kind == "camera":
        d.rounded_rectangle((x, y, x + s, y + s), r, fill=(60, 62, 68))
        d.rounded_rectangle((x + 18, y + 32, x + s - 18, y + s - 24), 10, fill=(200, 202, 208))
        d.ellipse((x + s // 2 - 17, y + 40, x + s // 2 + 17, y + 74), fill=(60, 62, 68))
        d.ellipse((x + s // 2 - 9, y + 48, x + s // 2 + 9, y + 66), fill=(120, 124, 134))


def _icons(im, d, y):
    s, gap = 104, 30
    x0 = (PW - 4 * s - 3 * gap) // 2
    for k, kind in enumerate(("mail", "cal", "eyes", "camera")):
        _icon(im, d, x0 + k * (s + gap), y, kind, s)
    for k in range(5):                                    # page dots
        d.ellipse((PW // 2 - 44 + k * 18, PH - 196, PW // 2 - 36 + k * 18, PH - 188),
                  fill=(255, 255, 255) if k == 0 else (225, 236, 234))
    d.rounded_rectangle((30, PH - 166, PW - 30, PH - 36), 40, fill=(214, 228, 226))     # dock
    for k, kind in enumerate(("camera", "mail", "notes", "cal")):
        _icon(im, d, x0 + k * (s + gap), PH - 153, kind, s)


def _card(d, box):
    d.rounded_rectangle(box, 44, fill=CARD)


def _widget_numbers(d, box, live, today=None):
    x0, y0, x1, y1 = box
    d.ellipse((x1 - 46, y0 + 26, x1 - 26, y0 + 46), fill=(90, 92, 100))          # small grey dot top-right (reference)
    d.text((x0 + 34, y0 + 34), "Yesterday", font=F("SemiBold", 22), fill=(170, 174, 184))
    d.text((x0 + 30, y0 + 66), "42", font=F("Bold", 112), fill="white")
    d.text((x0 + 36, y0 + 196), "leads", font=F("SemiBold", 30), fill=GREEN)
    xm = x0 + 238
    d.line((xm - 22, y0 + 40, xm - 22, y1 - 40), fill=(60, 62, 70), width=2)
    rows = (("Ad spend", f"{RUPEE}8,500", "white"), ("Converted", "7", GREEN), ("Next call", "11:30 am", AMBER))
    for k, (lab, val, col) in enumerate(rows):
        yy = y0 + 34 + k * 78
        d.text((xm, yy), lab, font=F("Medium", 22), fill=(150, 154, 164))
        d.text((xm, yy + 26), val, font=F("Bold", 36), fill=col)
    if live:
        d.ellipse((x1 - 140, y0 + 30, x1 - 126, y0 + 44), fill=GREEN)
        d.text((x1 - 118, y0 + 37), "Live", font=F("SemiBold", 22), fill=GREEN, anchor="lm")
    if today is not None:
        d.text((x0 + 36, y0 + 236), f"+{today} today", font=F("SemiBold", 24), fill=(170, 174, 184))


def _widget_chart(d, box):
    x0, y0, x1, y1 = box
    d.text((x0 + 34, y0 + 32), "42 leads yesterday", font=F("Bold", 32), fill="white")
    d.ellipse((x1 - 140, y0 + 40, x1 - 126, y0 + 54), fill=GREEN)
    d.text((x1 - 118, y0 + 47), "Live", font=F("SemiBold", 22), fill=GREEN, anchor="lm")
    d.ellipse((x1 - 46, y0 + 26, x1 - 26, y0 + 46), fill=(90, 92, 100))
    vals = [18, 22, 21, 27, 31, 36, 42]
    cx0, cx1, cy0, cy1 = x0 + 40, x1 - 40, y0 + 96, y1 - 66
    pts = [(cx0 + (cx1 - cx0) * k / 6, cy1 - (cy1 - cy0) * (v - 14) / 30) for k, v in enumerate(vals)]
    d.polygon(pts + [(cx1, cy1), (cx0, cy1)], fill=(30, 74, 48))
    d.line(pts, fill=GREEN, width=7, joint="curve")
    px, py = pts[-1]; d.ellipse((px - 10, py - 10, px + 10, py + 10), fill="white", outline=GREEN, width=4)
    for k, day in enumerate(("W", "T", "F", "S", "S", "M", "T")):
        d.text((cx0 + (cx1 - cx0) * k / 6, y1 - 34), day, font=F("Medium", 20), fill=(130, 134, 144), anchor="mm")


WBOX = (36, 132, PW - 36, 432)


def phone_home(widget=None, today=None):
    im, d = _wall(); _status(d)
    if widget:
        _card(d, WBOX)
        if widget == "chart":
            _widget_chart(d, WBOX)
        else:
            _widget_numbers(d, WBOX, widget == "live", today)
        _icons(im, d, 472)
    else:
        _icons(im, d, 472)
    return im


def phone_share():
    """the Glance widget page (reference: white page, the widget on top, its details below)"""
    im = Image.new("RGB", (PW, PH), (246, 246, 248)); d = ImageDraw.Draw(im)
    _status(d)
    d.text((40, 116), "\u2039", font=F("Regular", 60), fill=INK, anchor="lm")
    d.text((PW // 2, 116), "Lead tracker", font=F("SemiBold", 30), fill=INK, anchor="mm")
    sx, sy = PW - 58, 116                                   # share glyph: box + arrow
    d.line((sx - 14, sy - 2, sx - 14, sy + 18, sx + 14, sy + 18, sx + 14, sy - 2), fill=INK, width=3)
    d.line((sx, sy - 22, sx, sy + 6), fill=INK, width=3); d.line((sx - 9, sy - 13, sx, sy - 22, sx + 9, sy - 13), fill=INK, width=3)
    box = (36, 168, PW - 36, 448)
    _card(d, box); _widget_chart(d, box)
    rows = (("Made with", "Glance"), ("Category", "Marketing"), ("Size", "Medium"),
            ("Data", "Lead tracker \u00b7 Live"), ("Subscribers", "1"))
    y = 482
    d.rounded_rectangle((36, y, PW - 36, y + 5 * 64 + 8), 26, fill="white")
    for k, (a, b) in enumerate(rows):
        yy = y + 36 + k * 64
        d.text((64, yy), a, font=F("Medium", 26), fill=MUTED, anchor="lm")
        d.text((PW - 64, yy), b, font=F("SemiBold", 26), fill=INK, anchor="rm")
        if k < 4:
            d.line((64, yy + 32, PW - 64, yy + 32), fill=LINE, width=2)
    d.rounded_rectangle((36, 856, PW - 36, 918), 22, fill=(232, 247, 237))
    d.text((PW // 2, 887), "\u2713  Shared  \u00b7  glance.cool/lead-tracker", font=F("SemiBold", 22), fill=(22, 140, 70), anchor="mm")
    d.rounded_rectangle((36, 938, PW - 36, 1010), 36, fill=INK)
    d.text((PW // 2, 974), "Subscribe", font=F("Bold", 32), fill="white", anchor="mm")
    return im


# ---------------------------------------------------------------- Blender hook
def _image_material(name, seq_dir, last_frame, strength, flip_x):
    import bpy
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = strength
    tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); comb = nt.nodes.new("ShaderNodeCombineXYZ")
    tex = nt.nodes.new("ShaderNodeTexImage"); tex.extension = "CLIP"
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    if flip_x:
        inv = nt.nodes.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1.0
        nt.links.new(sep.outputs["X"], inv.inputs[1]); nt.links.new(inv.outputs[0], comb.inputs["X"])
    else:
        nt.links.new(sep.outputs["X"], comb.inputs["X"])
    nt.links.new(sep.outputs["Z"], comb.inputs["Y"])
    nt.links.new(comb.outputs[0], tex.inputs["Vector"])
    nt.links.new(tex.outputs["Color"], em.inputs["Color"])
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    img = bpy.data.images.load(os.path.join(seq_dir, "0001.png"), check_existing=False)
    img.source = "SEQUENCE"; tex.image = img
    tex.image_user.frame_duration = last_frame; tex.image_user.frame_start = 1
    tex.image_user.frame_offset = 0; tex.image_user.use_auto_refresh = True
    return m


def _sequence(ep, sub, states, last_frame, fps):
    root = os.path.join(ep, "screens", sub); seq = os.path.join(root, "seq")
    os.makedirs(seq, exist_ok=True)
    for f in os.listdir(seq):
        os.remove(os.path.join(seq, f))
    made = {}
    for f in range(1, last_frame + 1):
        t = (f - 1) / fps
        cur = [s for s in states if s[0] <= t][-1] if any(s[0] <= t for s in states) else states[0]
        key = cur[1]
        if key not in made:
            p = os.path.join(root, f"{key}.png"); cur[2]().save(p); made[key] = p
        os.symlink(os.path.abspath(made[key]), os.path.join(seq, f"{f:04d}.png"))
    return seq


STATES = None   # set by script.py: [(line_index, lead_s, key)]
DRAW = {"home": phone_home, "widget": lambda: phone_home("widget"), "live": lambda: phone_home("live", 3), "live4": lambda: phone_home("live", 4), "live5": lambda: phone_home("live", 5),
        "chart": lambda: phone_home("chart"), "share": phone_share}


def install(bpy, LINES, FPS, ep, last_frame, states):
    ph = [(0.0, "home", DRAW["home"])] + [(max(0.0, LINES[i]["t"] - lead), k, DRAW[k]) for i, lead, k in states]
    seq = _sequence(ep, "phone", ph, last_frame, FPS)
    phone = bpy.data.objects["Phone"]
    m = _image_material("M_LookPhone", seq, last_frame, 1.0, True)
    for k, slot in enumerate(phone.material_slots):
        if slot.material and slot.material.name.startswith("M_PhoneScreen"):
            phone.material_slots[k].material = m


if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "screens", "preview"); os.makedirs(out, exist_ok=True)
    ims = [DRAW[k]() for k in ("home", "widget", "live5", "chart", "share")]
    sheet = Image.new("RGB", (PW * 5 + 40, PH), (40, 40, 44))
    for k, im in enumerate(ims):
        sheet.paste(im, (k * (PW + 10), 0))
    sheet.save(os.path.join(out, "phone_screens.png"))
    print("previews in", out)
