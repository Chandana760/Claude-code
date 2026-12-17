"""Screen images for the Retell AI reel (monitor + phone), and the Blender hook that puts them on the screens.

Monitor (1400x1000, the screen's 0.609 x 0.436 m face):
  draft    her voice agent stuck on prompt v100 (lines 0-6)
  live     the agent Claude built from the dentist's website, Live (lines 7-13)
  calendar the booking lands in the dentist's calendar (line 14 on)
Phone (600x1046, the screen of PHONE_SIZE 0.135 x 0.235 m):
  recents  "Agent test" called a hundred times (lines 0-7)
  calling  outgoing call to Bright Smile Dental (the ring before line 8)
  call     call in progress, timer counting (line 8 on)
Look: clean light dashboard with a plain "Retell AI" wordmark (text only, no logo), Inter type like the reference UI.
"""
import os
from PIL import Image, ImageDraw, ImageFont

FD = "/usr/share/fonts/opentype/inter/"
_fc = {}


def F(w, s):
    k = (w, s)
    if k not in _fc:
        _fc[k] = ImageFont.truetype(FD + f"Inter-{w}.otf", s)
    return _fc[k]


INK, MUTED, LINE, BG, SIDE = (17, 19, 24), (110, 114, 124), (228, 230, 235), (255, 255, 255), (246, 247, 249)
GREEN, GREEN_BG, RED, AMBER = (22, 163, 74), (220, 252, 231), (220, 38, 38), (217, 119, 6)
MW, MH = 1770, 1000      # drawn at the monitor face's true 1.77:1 shape...
TEX_W = 1400             # ...then squeezed onto the 1400x1000 texture, so type is not stretched on screen


def _fit(im):
    return im.resize((TEX_W, MH), Image.LANCZOS)


def _check(d, x, y, r=16):
    d.ellipse((x - r, y - r, x + r, y + r), fill=GREEN)
    d.line((x - 7, y + 1, x - 2, y + 6, x + 8, y - 6), fill="white", width=4)


def _chrome(d, title):
    d.rectangle((0, 0, MW, 54), fill=(236, 237, 240))
    for k, c in enumerate(((255, 95, 87), (254, 188, 46), (40, 200, 64))):
        d.ellipse((22 + k * 30, 19, 38 + k * 30, 35), fill=c)
    d.rounded_rectangle((150, 12, 760, 42), 14, fill=(255, 255, 255))
    d.text((172, 16), title, font=F("Medium", 19), fill=MUTED)


def _sidebar(d, sel):
    d.rectangle((0, 54, 300, MH), fill=SIDE)
    d.line((300, 54, 300, MH), fill=LINE, width=2)
    d.text((34, 84), "Retell AI", font=F("Bold", 36), fill=INK)
    y = 170
    for name in ("Agents", "Knowledge Base", "Phone Numbers", "Call History", "Analytics"):
        if name == sel:
            d.rounded_rectangle((20, y - 10, 280, y + 40), 10, fill=(232, 234, 239))
        d.text((40, y), name, font=F("SemiBold" if name == sel else "Medium", 25), fill=INK if name == sel else MUTED)
        y += 66


BLUE = (37, 99, 235)


def _bar(d, url):
    """browser bar + app header, as on the reference screens"""
    d.rectangle((0, 0, MW, 58), fill=(232, 233, 236))
    d.ellipse((70, 21, 86, 37), fill=(40, 200, 64))
    d.rounded_rectangle((110, 10, 810, 48), 12, fill=(255, 255, 255))
    d.text((134, 16), url, font=F("Medium", 24), fill=(80, 84, 94))
    cx, cy = 86, 120                                          # plain spark glyph (no brand logo)
    for k in range(8):
        import math
        a = k * math.pi / 4
        d.line((cx + 7 * math.cos(a), cy + 7 * math.sin(a), cx + 16 * math.cos(a), cy + 16 * math.sin(a)), fill=INK, width=4)
    d.text((114, 100), "Retell AI", font=F("Bold", 38), fill=INK)


def monitor_draft():
    """shot 3 (behind her phone): big-headline page, like the reference's landing page"""
    im = Image.new("RGB", (MW, MH), BG); d = ImageDraw.Draw(im)
    _bar(d, "https://retellai.com")
    for k, t in enumerate(("Agents", "Pricing", "Docs")):
        d.text((1250 + k * 150, 106), t, font=F("Medium", 28), fill=MUTED)
    d.text((100, 180), "Voice agents", font=F("Black", 136), fill=INK)
    d.text((100, 335), "that answer", font=F("Black", 136), fill=INK)
    d.text((100, 490), "every call.", font=F("Black", 136), fill=INK)
    d.line((104, 650, 780, 650), fill=BLUE, width=9)
    for k, t in enumerate(("Build, test and deploy AI phone agents for", "your business. Book appointments, answer",
                           "questions and never miss a call again.")):
        d.text((102, 690 + k * 46), t, font=F("Regular", 33), fill=(70, 74, 84))
    d.rounded_rectangle((102, 856, 432, 930), 12, fill=BLUE)
    d.text((267, 893), "Create agent", font=F("SemiBold", 32), fill="white", anchor="mm")
    d.text((480, 875), "Test call  →", font=F("SemiBold", 32), fill=INK)
    x = 1150                                                  # right column: her agent's test history
    d.rounded_rectangle((x, 200, 1690, 600), 16, outline=LINE, width=3)
    d.text((x + 30, 226), "Dental receptionist", font=F("Bold", 38), fill=INK)
    d.text((x + 30, 280), "Draft  ·  v100", font=F("SemiBold", 30), fill=AMBER)
    for k, t in enumerate(("Test call #100", "Test call #99", "Test call #98", "Test call #97")):
        y = 340 + k * 60
        d.text((x + 30, y), t, font=F("Medium", 30), fill=INK)
        d.text((x + 400, y), "failed", font=F("SemiBold", 30), fill=RED)
    return _fit(im)


def monitor_live():
    """shot 8: the agent Claude built (reference layout: grey row cards with checks, green Live bar, big type)"""
    im = Image.new("RGB", (MW, MH), BG); d = ImageDraw.Draw(im)
    _bar(d, "https://retellai.com")
    d.text((74, 180), "Bright Smile Dental", font=F("ExtraBold", 88), fill=INK)
    rows = [("Business", "Dental"), ("Website", "brightsmiledental.com"), ("Learned", "services \u00b7 hours \u00b7 booking")]
    for k, (lab, val) in enumerate(rows):
        yc = 368 + k * 137
        d.rounded_rectangle((64, yc - 56, MW - 64, yc + 56), 14, fill=(244, 244, 247), outline=(226, 226, 232), width=3)
        d.text((104, yc), lab, font=F("Medium", 36), fill=(92, 96, 106), anchor="lm")
        d.text((450, yc), val, font=F("Bold", 52), fill=INK, anchor="lm")
        _check(d, MW - 120, yc, 28)
    yc = 783
    d.rounded_rectangle((64, yc - 60, MW - 64, yc + 60), 16, fill=(18, 140, 70))
    d.ellipse((MW // 2 - 66, yc - 11, MW // 2 - 44, yc + 11), fill="white")
    d.text((MW // 2 - 30, yc), "Live", font=F("Bold", 58), fill="white", anchor="lm")
    return _fit(im)


def monitor_calendar(offer=False):
    """shots 13 + 15: Saturday 10:00 offered (open slot), then the booking lands in the calendar (reference layout, big type)"""
    im = Image.new("RGB", (MW, MH), BG); d = ImageDraw.Draw(im)
    _bar(d, "https://retellai.com")
    d.text((272, 222), "Calendar \u00b7 Bright Smile Dental", font=F("ExtraBold", 62), fill=INK, anchor="lm")
    gx, gy, tw, cw, rh = 270, 290, 150, 360, 118
    gw = tw + 3 * cw
    d.rounded_rectangle((gx, gy, gx + gw, gy + 62 + 4 * rh + 10), 12, outline=(226, 228, 232), width=3)
    d.rectangle((gx + 3, gy + 3, gx + gw - 3, gy + 62), fill=(247, 247, 249))
    for k, c in enumerate(("Thu", "Fri", "Sat")):
        d.text((gx + tw + k * cw + 18, gy + 32), c, font=F("Bold", 36), fill=INK, anchor="lm")
    for k, t in enumerate(("9:00", "10:00", "11:00", "12:00")):
        d.text((gx + 20, gy + 100 + k * rh), t, font=F("SemiBold", 36), fill=(40, 44, 54), anchor="lm")
    def ev(col, row, label, fill, ink, bold=False):
        ex = gx + tw + col * cw + 6; ey = gy + 70 + row * rh
        d.rounded_rectangle((ex, ey, ex + cw - 14, ey + rh - 12), 8, fill=fill)
        d.text((ex + 18, ey + (rh - 12) // 2), label, font=F("ExtraBold", 44), fill=ink, anchor="lm")
    blue, bink = (198, 216, 250), (6, 14, 40)
    busy = {0: ["Cleaning", "Filling", "Whitening", "Check-up"],      # a full week: every slot booked
            1: ["Cleaning", "Check-up", "Crown", "Cleaning"],          # except Saturday 10:00 (user: "a few booked,
            2: ["Check-up", None, "Cleaning", "Filling"]}              #  10 showing open")
    for col, labs in busy.items():
        for row, lab in enumerate(labs):
            if lab: ev(col, row, lab, blue, bink)
    if offer:                                   # the slot the agent is offering: open, outlined green
        ex = gx + tw + 2 * cw + 6; ey = gy + 70 + rh
        x1, y1 = ex + cw - 14, ey + rh - 12          # an EMPTY free slot (user): white cell, dashed outline, small "Open"
        d.rectangle((ex, ey, x1, y1), fill=(255, 255, 255))
        dash, gap, c, w = 22, 12, (120, 170, 135), 5
        for x in range(ex, x1, dash + gap):
            d.line((x, ey, min(x + dash, x1), ey), fill=c, width=w); d.line((x, y1, min(x + dash, x1), y1), fill=c, width=w)
        for y in range(ey, y1, dash + gap):
            d.line((ex, y, ex, min(y + dash, y1)), fill=c, width=w); d.line((x1, y, x1, min(y + dash, y1)), fill=c, width=w)
        d.text((ex + 18, ey + (rh - 12) // 2), "Open", font=F("SemiBold", 40), fill=(70, 140, 95), anchor="lm")
    else:
        ev(2, 1, "New booking \u2713", (34, 160, 90), "white", True)
    return _fit(im)


PW, PH = 600, 1046


def phone_recents():
    """reference Recents: white, big bold title, red 'Agent test (100)', rows with 'mobile' and times; big readable type"""
    im = Image.new("RGB", (PW, PH), (255, 255, 255)); d = ImageDraw.Draw(im)
    d.text((44, 74), "Recents", font=F("Bold", 78), fill=INK)
    times = ["9:02 pm", "8:57 pm", "8:51 pm", "8:44 pm", "8:38 pm", "8:31 pm", "8:25 pm", "8:19 pm", "8:12 pm"]
    y = 200
    for k, t in enumerate(times):
        name = "Agent test (100)" if k == 0 else "Agent test"
        d.text((44, y), name, font=F("SemiBold", 44), fill=(222, 40, 40) if k == 0 else INK)
        d.text((44, y + 52), "mobile", font=F("Regular", 26), fill=MUTED)
        d.text((PW - 40, y + 30), t, font=F("Regular", 28), fill=MUTED, anchor="rm")
        y += 94
    return im


def phone_call(timer=None):
    """reference call screen: bright white border round a dark navy screen, round initial, big name, timer"""
    im = Image.new("RGB", (PW, PH), (250, 250, 252)); d = ImageDraw.Draw(im)
    d.rectangle((22, 22, PW - 22, PH - 22), fill=(30, 34, 48))
    for k in range(22, PH - 22):                               # soft dark gradient
        c = int(30 + 14 * k / PH)
        d.line((22, k, PW - 22, k), fill=(c, c + 4, c + 18))
    d.ellipse((PW // 2 - 72, 300, PW // 2 + 72, 444), fill=(118, 126, 148))
    d.text((PW // 2, 372), "B", font=F("Bold", 84), fill="white", anchor="mm")
    d.text((PW // 2, 520), "Bright Smile", font=F("Bold", 66), fill="white", anchor="mm")
    d.text((PW // 2, 594), "Dental", font=F("Bold", 66), fill="white", anchor="mm")
    d.text((PW // 2, 664), timer or "calling\u2026", font=F("SemiBold", 38), fill=(210, 214, 224), anchor="mm")
    return im


# ---------------------------------------------------------------- Blender hook
MON_GAMMA = 1.35


def _image_material(name, seq_dir, last_frame, strength, flip_x):
    import bpy
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = strength
    tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); comb = nt.nodes.new("ShaderNodeCombineXYZ")
    tex = nt.nodes.new("ShaderNodeTexImage"); tex.extension = "CLIP"
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    if flip_x:                                            # screen seen from +Y: generated X runs right-to-left
        inv = nt.nodes.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1.0
        nt.links.new(sep.outputs["X"], inv.inputs[1]); nt.links.new(inv.outputs[0], comb.inputs["X"])
    else:
        nt.links.new(sep.outputs["X"], comb.inputs["X"])
    nt.links.new(sep.outputs["Z"], comb.inputs["Y"])
    nt.links.new(comb.outputs[0], tex.inputs["Vector"])
    if name == "M_RetellMonitor":                         # crisper page: dark text + full green, white stays white (reference)
        gm = nt.nodes.new("ShaderNodeGamma"); gm.inputs["Gamma"].default_value = MON_GAMMA
        nt.links.new(tex.outputs["Color"], gm.inputs["Color"]); nt.links.new(gm.outputs[0], em.inputs["Color"])
    else:
        nt.links.new(tex.outputs["Color"], em.inputs["Color"])
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    img = bpy.data.images.load(os.path.join(seq_dir, "0001.png"), check_existing=False)
    img.source = "SEQUENCE"; tex.image = img
    tex.image_user.frame_duration = last_frame; tex.image_user.frame_start = 1
    tex.image_user.frame_offset = 0; tex.image_user.use_auto_refresh = True
    return m


def _sequence(ep, sub, states, last_frame, fps):
    """states: list of (t_from, key, draw_fn). Writes one png per distinct key and a symlink per frame."""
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


def install(bpy, LINES, FPS, ep, last_frame, ring_lead=2.2):
    """Monitor and phone screens follow the script: draft -> live (line 7) -> calendar (line 14);
    recents -> calling (ring_lead s before line 8) -> call timer from line 8."""
    mon = [(0.0, "draft", monitor_draft), (LINES[7]["t"] - 0.3, "live", monitor_live),
           (LINES[12]["t"] - 0.3, "offer", lambda: monitor_calendar(True)),   # agent offers Sat 10:00 (open slot)
           (LINES[14]["t"] - 0.3, "calendar", monitor_calendar)]              # "You're booked": New booking under Sat 10:00
    seq = _sequence(ep, "monitor", mon, last_frame, FPS)
    scr = bpy.data.objects["Monitor_Screen"]
    scr.data.materials.clear(); scr.data.materials.append(_image_material("M_RetellMonitor", seq, last_frame, 2.4, False))
    t_ans = LINES[8]["t"] - 0.35
    ph = [(0.0, "recents", phone_recents), (t_ans - ring_lead, "calling", phone_call)]
    t = t_ans
    while t < last_frame / FPS:
        s = int(t - t_ans) + 1
        ph.append((t, f"call_{s:03d}", (lambda s=s: phone_call(f"{s // 60:02d}:{s % 60:02d}"))))
        t += 1.0
    seq = _sequence(ep, "phone", ph, last_frame, FPS)
    phone = bpy.data.objects["Phone"]
    m = _image_material("M_RetellPhone", seq, last_frame, 1.0, True)
    for k, slot in enumerate(phone.material_slots):
        if slot.material and slot.material.name.startswith("M_PhoneScreen"):
            phone.material_slots[k].material = m


if __name__ == "__main__":                       # preview the designs
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "screens", "preview"); os.makedirs(out, exist_ok=True)
    for n, fn in (("monitor_draft", monitor_draft), ("monitor_live", monitor_live), ("monitor_calendar", monitor_calendar),
                  ("phone_recents", phone_recents), ("phone_calling", phone_call), ("phone_call", lambda: phone_call("00:07"))):
        fn().save(os.path.join(out, n + ".png"))
    print("previews in", out)
