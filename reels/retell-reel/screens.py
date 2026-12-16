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
MW, MH = 1400, 1000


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
    d.rectangle((0, 0, MW, 44), fill=(236, 237, 240))
    for k, c in enumerate(((255, 95, 87), (254, 188, 46), (40, 200, 64))):
        d.ellipse((18 + k * 26, 15, 32 + k * 26, 29), fill=c)
    d.rounded_rectangle((120, 9, 700, 35), 12, fill=(255, 255, 255))
    d.text((140, 12), url, font=F("Medium", 17), fill=MUTED)
    d.line((0, 44, MW, 44), fill=LINE, width=2)
    d.ellipse((34, 70, 60, 96), outline=INK, width=4)          # plain round glyph (no brand logo)
    d.ellipse((43, 79, 51, 87), fill=INK)
    d.text((74, 66), "Retell AI", font=F("Bold", 27), fill=INK)


def monitor_draft():
    """shot 3 (behind her phone): big-headline page, like the reference's landing page"""
    im = Image.new("RGB", (MW, MH), BG); d = ImageDraw.Draw(im)
    _bar(d, "retellai.com")
    for k, t in enumerate(("Agents", "Pricing", "Docs")):
        d.text((900 + k * 140, 70), t, font=F("Medium", 24), fill=MUTED)
    d.text((60, 190), "Voice agents", font=F("Black", 118), fill=INK)
    d.text((60, 330), "that answer", font=F("Black", 118), fill=INK)
    d.text((60, 470), "every call.", font=F("Black", 118), fill=INK)
    d.line((64, 612, 640, 612), fill=BLUE, width=8)
    for k, t in enumerate(("Build, test and deploy AI phone agents for", "your business. Book appointments, answer",
                           "questions and never miss a call again.")):
        d.text((62, 660 + k * 44), t, font=F("Regular", 30), fill=(70, 74, 84))
    d.rounded_rectangle((62, 820, 372, 892), 12, fill=BLUE)
    d.text((217, 856), "Create agent", font=F("SemiBold", 30), fill="white", anchor="mm")
    d.text((420, 842), "Test call  →", font=F("SemiBold", 30), fill=INK)
    x = 900                                                   # right column: her agent's test history
    d.rounded_rectangle((x, 200, 1350, 560), 16, outline=LINE, width=3)
    d.text((x + 28, 224), "Dental receptionist", font=F("Bold", 32), fill=INK)
    d.text((x + 28, 272), "Draft  ·  v100", font=F("SemiBold", 24), fill=AMBER)
    for k, t in enumerate(("Test call #100", "Test call #99", "Test call #98", "Test call #97")):
        y = 330 + k * 54
        d.text((x + 28, y), t, font=F("Medium", 24), fill=INK)
        d.text((x + 330, y), "failed", font=F("SemiBold", 24), fill=RED)
    return im


def monitor_live():
    """shot 8: the agent Claude built (reference layout: header, rows with checks, green Live bar)"""
    im = Image.new("RGB", (MW, MH), BG); d = ImageDraw.Draw(im)
    _bar(d, "retellai.com/agents/setup")
    d.text((50, 130), "Bright Smile Dental", font=F("Bold", 58), fill=INK)
    rows = [("Business", "Dental"), ("Website", "brightsmiledental.com"), ("Learned", "services · hours · booking")]
    y = 230
    for k, v in rows:
        d.line((50, y, MW - 40, y), fill=LINE, width=2)
        d.text((70, y + 34), k, font=F("Regular", 24), fill=MUTED)
        d.text((330, y + 28), v, font=F("SemiBold", 32), fill=INK)
        _check(d, MW - 90, y + 48, 20)
        y += 98
    d.line((50, y, MW - 40, y), fill=LINE, width=2)
    d.rounded_rectangle((50, y + 22, MW - 40, y + 112), 14, fill=GREEN)
    d.ellipse((MW // 2 - 62, y + 57, MW // 2 - 42, y + 77), fill="white")
    d.text((MW // 2 - 30, y + 67), "Live", font=F("Bold", 40), fill="white", anchor="lm")
    return im


def monitor_calendar():
    """shot 15: the booking lands in the calendar (reference layout)"""
    im = Image.new("RGB", (MW, MH), BG); d = ImageDraw.Draw(im)
    _bar(d, "retellai.com/calendar")
    x0 = 130
    d.text((x0, 130), "Calendar · Bright Smile Dental", font=F("Bold", 50), fill=INK)
    gx, gy, tw, cw, rh = x0, 215, 110, 250, 92
    gw = tw + 3 * cw
    d.rounded_rectangle((gx, gy, gx + gw, gy + 50 + 4 * rh + 10), 10, outline=LINE, width=3)
    d.rectangle((gx + 2, gy + 2, gx + gw - 2, gy + 50), fill=(246, 247, 249))
    for k, c in enumerate(("Thu", "Fri", "Sat")):
        d.text((gx + tw + k * cw + 14, gy + 13), c, font=F("SemiBold", 24), fill=INK)
    for k, t in enumerate(("9:00", "10:00", "11:00", "12:00")):
        d.text((gx + 16, gy + 64 + k * rh), t, font=F("Regular", 22), fill=MUTED)
    def ev(col, row, label, fill, ink, bold=False):
        ex = gx + tw + col * cw + 6; ey = gy + 56 + row * rh
        d.rectangle((ex, ey, ex + cw - 12, ey + rh - 10), fill=fill)
        d.text((ex + 12, ey + 12), label, font=F("Bold" if bold else "Medium", 24), fill=ink)
    blue, bink = (225, 236, 252), (45, 70, 120)
    ev(1, 0, "Cleaning", blue, bink); ev(0, 1, "Filling", blue, bink); ev(1, 1, "Check-up", blue, bink)
    ev(0, 2, "Whitening", blue, bink)
    ev(2, 1, "New booking ✓", GREEN, "white", True)
    return im


PW, PH = 600, 1046


def phone_recents():
    im = Image.new("RGB", (PW, PH), (255, 255, 255)); d = ImageDraw.Draw(im)
    d.text((40, 40), "9:41", font=F("SemiBold", 26), fill=INK)
    d.text((40, 110), "Recents", font=F("Bold", 58), fill=INK)
    times = ["9:02 pm", "8:57 pm", "8:51 pm", "8:44 pm", "8:38 pm", "8:31 pm", "8:25 pm", "8:19 pm", "8:12 pm", "8:06 pm", "7:59 pm"]
    y = 210
    for k, t in enumerate(times):
        name = "Agent test (100)" if k == 0 else "Agent test"
        d.text((40, y), name, font=F("SemiBold", 34), fill=RED if k == 0 else INK)
        d.text((40, y + 42), "mobile", font=F("Regular", 22), fill=MUTED)
        d.text((PW - 40 - d.textlength(t, font=F("Regular", 24)), y + 18), t, font=F("Regular", 24), fill=MUTED)
        d.line((40, y + 76, PW, y + 76), fill=LINE, width=2)
        y += 84
    return im


def phone_call(timer=None):
    """reference call screen: dark, white inner border, round initial, name on one line, timer"""
    im = Image.new("RGB", (PW, PH), (240, 241, 245)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((14, 14, PW - 14, PH - 14), 26, fill=(30, 33, 44))
    for k in range(20, PH - 20):                               # soft dark gradient
        c = int(30 + 12 * k / PH)
        d.line((22, k, PW - 22, k), fill=(c, c + 3, c + 14))
    d.ellipse((PW // 2 - 62, 250, PW // 2 + 62, 374), fill=(112, 118, 136))
    d.text((PW // 2, 312), "B", font=F("Bold", 70), fill="white", anchor="mm")
    d.text((PW // 2, 450), "Bright Smile Dental", font=F("Bold", 50), fill="white", anchor="mm")
    d.text((PW // 2, 510), timer or "calling…", font=F("Medium", 30), fill=(200, 204, 214), anchor="mm")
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
    if flip_x:                                            # screen seen from +Y: generated X runs right-to-left
        inv = nt.nodes.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1.0
        nt.links.new(sep.outputs["X"], inv.inputs[1]); nt.links.new(inv.outputs[0], comb.inputs["X"])
    else:
        nt.links.new(sep.outputs["X"], comb.inputs["X"])
    nt.links.new(sep.outputs["Z"], comb.inputs["Y"])
    nt.links.new(comb.outputs[0], tex.inputs["Vector"])
    nt.links.new(tex.outputs["Color"], em.inputs["Color"]); nt.links.new(em.outputs[0], out.inputs["Surface"])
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
    mon = [(0.0, "draft", monitor_draft), (LINES[7]["t"] - 0.3, "live", monitor_live), (LINES[14]["t"] - 0.3, "calendar", monitor_calendar)]
    seq = _sequence(ep, "monitor", mon, last_frame, FPS)
    scr = bpy.data.objects["Monitor_Screen"]
    scr.data.materials.clear(); scr.data.materials.append(_image_material("M_RetellMonitor", seq, last_frame, 2.0, False))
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
