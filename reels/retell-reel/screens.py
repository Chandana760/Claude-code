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


def monitor_draft():
    im = Image.new("RGB", (MW, MH), BG); d = ImageDraw.Draw(im)
    _chrome(d, "Agents / Dental receptionist"); _sidebar(d, "Agents")
    x = 350
    d.text((x, 92), "Dental receptionist", font=F("Bold", 50), fill=INK)
    d.rounded_rectangle((x, 168, x + 250, 214), 23, fill=(254, 243, 199))
    d.text((x + 22, 176), "Draft  ·  v100", font=F("SemiBold", 25), fill=AMBER)
    d.rounded_rectangle((1110, 100, 1360, 160), 12, fill=INK)
    d.text((1150, 113), "Test call", font=F("SemiBold", 28), fill="white")
    d.text((x, 250), "Prompt", font=F("SemiBold", 28), fill=INK)
    d.rounded_rectangle((x, 296, 1360, 760), 14, outline=LINE, width=3, fill=(252, 252, 253))
    lines = ["You are a friendly receptionist for a dental clinic.", "Greet the caller and ask how you can help.",
             "If they ask about opening hours, say we are open...", "Offer to book an appointment. Ask for the",
             "day and time. Confirm the booking. Keep it short.", "Do NOT read the whole price list. Do NOT",
             "say 'as an AI'. Be warm but not too chatty..."]
    for k, t in enumerate(lines):
        d.text((x + 30, 326 + k * 58), t, font=F("Regular", 30), fill=(55, 60, 70))
    d.line((x + 30, 712, x + 600, 712), fill=RED, width=3)
    d.rounded_rectangle((x, 800, 1360, 930), 14, fill=(254, 242, 242))
    d.text((x + 30, 822), "Last test call:  failed", font=F("SemiBold", 30), fill=RED)
    d.text((x + 30, 872), "Agent talked over the caller. Booking not saved.", font=F("Regular", 26), fill=(150, 60, 60))
    return im


def monitor_live():
    im = Image.new("RGB", (MW, MH), BG); d = ImageDraw.Draw(im)
    _chrome(d, "Agents / Bright Smile Dental"); _sidebar(d, "Agents")
    x = 350
    d.text((x, 92), "Bright Smile Dental", font=F("Bold", 56), fill=INK)
    d.text((x, 172), "Voice agent built from the clinic's website", font=F("Regular", 28), fill=MUTED)
    rows = [("Business", "Dental clinic"), ("Website", "brightsmiledental.com"),
            ("Knowledge", "services · hours · booking"), ("Voice", "Friendly receptionist")]
    y = 250
    for k, v in rows:
        d.rounded_rectangle((x, y, 1360, y + 104), 14, outline=LINE, width=3)
        d.text((x + 30, y + 34), k, font=F("Medium", 28), fill=MUTED)
        d.text((x + 270, y + 32), v, font=F("SemiBold", 32), fill=INK)
        _check(d, 1310, y + 52, 20)
        y += 124
    d.rounded_rectangle((x, 770, 1360, 880), 16, fill=GREEN)
    d.ellipse((x + 400, 813, x + 424, 837), fill="white")
    d.text((x + 440, 800), "Live", font=F("Bold", 44), fill="white")
    d.text((x, 905), "Ready for calls", font=F("Medium", 26), fill=MUTED)
    return im


def monitor_calendar():
    im = Image.new("RGB", (MW, MH), BG); d = ImageDraw.Draw(im)
    _chrome(d, "Calendar / Bright Smile Dental"); _sidebar(d, "Call History")
    x = 350
    d.text((x, 92), "Calendar  ·  Bright Smile Dental", font=F("Bold", 44), fill=INK)
    cols = ["Thu", "Fri", "Sat"]; cx0, cw = x + 120, 290
    for k, c in enumerate(cols):
        d.text((cx0 + k * cw + 20, 180), c, font=F("SemiBold", 30), fill=INK)
    times = ["9:00", "10:00", "11:00", "12:00", "1:00"]
    for k, t in enumerate(times):
        yy = 240 + k * 130
        d.line((x, yy, 1360, yy), fill=LINE, width=2)
        d.text((x, yy + 12), t, font=F("Medium", 26), fill=MUTED)
    def ev(col, row, label, fill, ink, h=1):
        x0 = cx0 + col * cw + 6; y0 = 240 + row * 130 + 8
        d.rounded_rectangle((x0, y0, x0 + cw - 16, y0 + 130 * h - 16), 12, fill=fill)
        d.text((x0 + 18, y0 + 16), label, font=F("SemiBold", 27), fill=ink)
    ev(0, 0, "Cleaning", (219, 234, 254), (30, 64, 175))
    ev(1, 1, "Check-up", (219, 234, 254), (30, 64, 175))
    ev(0, 2, "Whitening", (219, 234, 254), (30, 64, 175))
    ev(1, 3, "Filling", (219, 234, 254), (30, 64, 175))
    x0 = cx0 + 2 * cw + 6; y0 = 240 + 130 + 8
    d.rounded_rectangle((x0, y0, x0 + cw - 16, y0 + 114), 12, fill=GREEN)
    d.text((x0 + 18, y0 + 14), "New booking", font=F("Bold", 28), fill="white")
    d.text((x0 + 18, y0 + 56), "Sat 10:00  ✓", font=F("SemiBold", 26), fill="white")
    d.rounded_rectangle((x, 905, 1000, 960), 12, fill=GREEN_BG)
    d.text((x + 22, 914), "Booked by your voice agent  ·  3 min", font=F("SemiBold", 26), fill=GREEN)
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
    im = Image.new("RGB", (PW, PH), (28, 30, 36)); d = ImageDraw.Draw(im)
    for k in range(PH):                                   # soft dark gradient
        c = int(28 + 14 * k / PH)
        d.line((0, k, PW, k), fill=(c, c + 2, c + 8))
    d.ellipse((PW // 2 - 85, 200, PW // 2 + 85, 370), fill=(120, 124, 136))
    d.text((PW // 2, 285), "B", font=F("SemiBold", 86), fill="white", anchor="mm")
    d.text((PW // 2, 450), "Bright Smile", font=F("Bold", 52), fill="white", anchor="mm")
    d.text((PW // 2, 515), "Dental", font=F("Bold", 52), fill="white", anchor="mm")
    d.text((PW // 2, 585), timer or "calling…", font=F("Medium", 32), fill=(190, 194, 204), anchor="mm")
    for k, c in enumerate(((70, 74, 84), (70, 74, 84), (70, 74, 84))):
        cx = 130 + k * 170
        d.ellipse((cx - 55, 760, cx + 55, 870), fill=c)
    d.ellipse((PW // 2 - 60, 920, PW // 2 + 60, 1040), fill=(235, 64, 52))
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
    scr.data.materials.clear(); scr.data.materials.append(_image_material("M_RetellMonitor", seq, last_frame, 1.15, False))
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
