"""
"My first reel" in the low-poly night desk studio.

Builds the set + characters from ../../blender/*.py, then keyframes the whole
episode from ../first-reel/lines.json (ElevenLabs voices: timings, shots,
acting tags and per-frame loudness envelopes):
  * camera cuts per line (maya -> Cam_Human, claude -> Cam_Mascot, wide -> Cam_Wide)
    with a slow push-in inside each shot
  * Maya: Talk_Open from her voice envelope, Smile / Blink / brows / head per acting tag,
    natural blinks, turns toward Claude while listening
  * Claude mascot: squash/stretch + wobble with its voice, hop / tilt / look-away /
    squint / excited per acting tag, idle breathing, eye blinks

Usage (bpy as a Python module, or Blender's own python); --ep picks the episode folder
(lines.json, dialogue.wav, mix.wav; default ../first-reel):
  python3 animate.py -- --ep ../idea-reel --blend episode.blend
  python3 animate.py -- --frames frames --step 2 [--start 1 --end 400] [--res 720x1280 --samples 16]
Rendering skips frames that already exist, so it can be resumed in chunks.
"""
import json
import math
import os
import random
import sys

import bpy
from mathutils import Euler, Matrix, Quaternion, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
BLENDER_DIR = os.path.normpath(os.path.join(HERE, "..", "..", "blender"))
_argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
EP_DIR = os.path.abspath(_argv[_argv.index("--ep") + 1]) if "--ep" in _argv else \
    os.path.normpath(os.path.join(HERE, "..", "first-reel"))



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

def arg(name, default=None):
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    return argv[argv.index(name) + 1] if name in argv and argv.index(name) + 1 < len(argv) else default


SET = arg("--set", "desk")                     # "desk" (standard) | "sofa" (living room)


# ---------------------------------------------------------------- build scene
def build():
    saved = sys.argv
    sys.argv = [saved[0]]                      # keep the build scripts' own CLI flags quiet
    if SET == "sofa":                         # night sofa set only; the morning set keeps her standard hair
        os.environ["HAIR_FALL"] = "0.12"       # lying down: back hair tucks behind the pillow
        os.environ["HAIR_FRAME"] = "1"         # middle part, face-framing strands curving in, back tucked
    elif SET == "sofa_morning":
        os.environ.pop("HAIR_FALL", None)      # her standard hair; the pillow-side locks are laid on the pillow
        os.environ.pop("HAIR_FRAME", None)
    _sp_ep = os.path.join(EP_DIR, "script.py")             # episode can tune the set (e.g. board size) via SET_ENV
    if os.path.exists(_sp_ep):
        import importlib.util as _ilu
        _spec = _ilu.spec_from_file_location("ep_setenv", _sp_ep); _m = _ilu.module_from_spec(_spec); _spec.loader.exec_module(_m)
        for _k, _v in getattr(_m, "SET_ENV", {}).items():
            os.environ[_k] = str(_v)
    try:
        for fn in ("cozy_desk_studio.py", "desk_characters.py"):
            src = open(os.path.join(BLENDER_DIR, fn)).read()
            src = src.replace("DEMO_ANIMATION = True", "DEMO_ANIMATION = False")
            exec(compile(src, fn, "exec"), {"__name__": "__main__", "__file__": os.path.join(BLENDER_DIR, fn)})
        if SET != "desk":                     # alternate standard set, e.g. --set sofa
            fn = os.path.join(BLENDER_DIR, f"{SET}_room.py")
            exec(compile(open(fn).read(), fn, "exec"), {"__name__": "__main__", "__file__": fn})
    finally:
        sys.argv = saved


# ------------------------------------------------------------------- helpers
EP = json.load(open(os.path.join(EP_DIR, "lines.json")))
FPS = EP["fps"]
LINES = EP["lines"]
import subprocess as _sp
AUDIO_LEN = float(_sp.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                           os.path.join(EP_DIR, "mix.wav")], capture_output=True, text=True).stdout.strip())
LAST_FRAME = int(math.ceil(AUDIO_LEN * FPS))
CUT_LEAD = 0.2                                 # cut to the speaker slightly before they talk


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)


def env_at(t, who):
    for l in LINES:
        if l["who"] == who and l["t"] <= t < l["t"] + l["d"]:
            e = l["env"]
            return e[min(len(e) - 1, int((t - l["t"]) * FPS))]
    return 0.0


def env_s(t, who):
    d = 1.0 / FPS
    return (env_at(t - d, who) + 2 * env_at(t, who) + env_at(t + d, who)) / 4


def line_at(t):
    """Line whose shot is on screen at time t (cuts happen CUT_LEAD early)."""
    cur = LINES[0]
    for l in LINES:
        if t >= l["t"] - CUT_LEAD:
            cur = l
    return cur


def speaking(t, who):
    for l in LINES:
        if l["who"] == who and l["t"] <= t < l["t"] + l["d"]:
            return l
    return None


def last_line_of(t, who):
    """Most recent line by `who` that started at or before t (for lingering acting)."""
    best = None
    for l in LINES:
        if l["who"] == who and l["t"] <= t:
            best = l
    return best


def k(obj, path, value, frame, index=-1):
    if index >= 0:
        getattr(obj, path)[index] = value
        obj.keyframe_insert(path, index=index, frame=frame)
    else:
        setattr(obj, path, value)
        obj.keyframe_insert(path, frame=frame)


# ------------------------------------------------------------ voice analysis
LEAD_FRAMES = 1        # mouth shapes land a frame before the sound (reads as in sync)


def analyze_voice():
    """Per-frame visemes from the voices-only track (dialogue.wav).

    Returns {who: {frame: (open, wide, round)}} where
      open  = loudness, normalised per line, gated so pauses close the mouth
      wide  = share of high-frequency energy (ee / s / t sounds -> wide, flat mouth)
      round = share of low-frequency energy (oo / oh -> small round mouth)
    """
    import subprocess
    import numpy as np
    sr = 16000
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(EP_DIR, "dialogue.wav"),
                          "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    audio = np.frombuffer(raw, dtype=np.float32)
    hop, win = sr // FPS, 1024
    window = np.hanning(win)
    freqs = np.fft.rfftfreq(win, 1.0 / sr)
    low = (freqs >= 150) & (freqs < 900)
    mid = (freqs >= 900) & (freqs < 2500)
    high = (freqs >= 2500) & (freqs < 7500)

    out = {w: {} for w in {"M", "C"} | {l["who"] for l in LINES}}
    for l in LINES:
        f0 = int(l["t"] * FPS)
        f1 = int((l["t"] + l["d"]) * FPS) + 2
        rows = []
        for f in range(f0, f1):
            c = int((f + 0.5) / FPS * sr)
            seg = audio[max(0, c - win // 2): c + win // 2]
            if len(seg) < win:
                seg = np.pad(seg, (0, win - len(seg)))
            spec = np.abs(np.fft.rfft(seg * window)) ** 2
            el, em, eh = spec[low].sum(), spec[mid].sum(), spec[high].sum()
            rms = float(np.sqrt(np.mean(seg ** 2)))
            tot = el + em + eh + 1e-12
            rows.append((f, rms, eh / tot, el / tot))
        peak = np.percentile([r[1] for r in rows], 92) + 1e-9
        prev = 0.0
        for f, rms, hi, lo in rows:
            o = max(0.0, min(1.0, rms / peak))
            o = 0.0 if o < 0.12 else (o - 0.12) / 0.88          # gate: pauses / m b p close fully
            o = o ** 0.8
            o = 0.6 * o + 0.4 * max(o, prev * 0.55)              # quick attack, soft release
            prev = o
            wide = max(0.0, min(1.0, (hi - 0.06) / 0.22))
            rnd = max(0.0, min(1.0, (lo - 0.86) / 0.1))
            out[l["who"]][f + 1 - LEAD_FRAMES] = (o, wide, rnd)   # frame numbers are 1-based
    return out


def add_mouth_visemes():
    """Extra mouth shape keys on the plane mouth: Talk_Wide (ee/s) and Talk_O (oo/oh)."""
    ob = bpy.data.objects["Human_Mouth"]
    kb = ob.data.shape_keys.key_blocks
    if "Talk_Wide" in kb and "Talk_O" in kb:
        return
    basis = [v.co.copy() for v in ob.data.vertices]
    mz = sum(c.z for c in basis) / len(basis)

    def make(name, fn):
        k = ob.shape_key_add(name=name, from_mix=False)
        for i, c in enumerate(basis):
            k.data[i].co = fn(c.copy())

    def wide(c):                      # stretched sideways, slightly parted
        inner = abs(c.x) < 0.015
        c.x *= 1.28
        if c.z < mz:
            c.z -= 0.009 if inner else 0.004
        elif inner:
            c.z += 0.002
        return c

    def round_o(c):                   # narrow and tall, rounded
        inner = abs(c.x) < 0.015
        c.x *= 0.5
        if c.z < mz:
            c.z -= 0.022 if inner else 0.015
        else:
            c.z += 0.006 if inner else 0.003
        return c
    make("Talk_Wide", wide)
    make("Talk_O", round_o)


def extend_torso(bottom, top=0.80):
    """Stretch the lower torso (top + jacket body, not the arms) down so its hem sits at world z=bottom,
    below the desk top: no gap under her jacket where the chair showed through. Shape keys move with it."""
    bpy.context.view_layer.update()
    for name in ("Human_Torso", "Human_Body"):
        ob = bpy.data.objects.get(name)
        if not ob:
            continue
        mw = ob.matrix_world; inv = mw.inverted().to_3x3()
        sel = [(v.index, mw @ v.co) for v in ob.data.vertices]
        sel = [(i, w) for i, w in sel if w.z < top and w.y > 0.30 and 0.22 < w.x < 0.68]
        if not sel:
            continue
        zmin = min(w.z for _, w in sel)
        k = (top - bottom) / max(1e-4, top - zmin)
        deltas = {i: inv @ Vector((0, 0, (top - (top - w.z) * k) - w.z)) for i, w in sel}
        blocks = ob.data.shape_keys.key_blocks if ob.data.shape_keys else []
        for i, d in deltas.items():
            ob.data.vertices[i].co += d
            for kb in blocks:
                kb.data[i].co += d
        ob.data.update()


def add_arm_poses():
    """Desk set: shape keys that lift her top forearm + hand off the desk.
    Arm_Chin  - hand up at her cheek/chin (thinking, listening)
    Arm_Raise - hand raised in front of her chest (gesturing while talking)
    Only the pose changes; the sleeve, hand and outfit stay exactly the same."""
    if bpy.context.scene.get("set", "desk") != "desk" and not bpy.context.scene.get("arm_poses"):
        return False
    body, hands = bpy.data.objects["Human_Body"], bpy.data.objects["Human_Hands"]
    if body.data.shape_keys and "Arm_Chin" in body.data.shape_keys.key_blocks:
        return True
    E = Vector((-0.27, -0.22, 0.87))          # elbow of the top forearm (root space)
    H = Vector((0.175, -0.345, 0.905))        # its hand
    L0, L1 = Vector((0.27, -0.21, 0.83)), Vector((-0.11, -0.30, 0.85))   # lower forearm (stays put)

    import bmesh as _bm

    def piece(ob, near, along=None):
        """Vertex indices of the loose mesh piece (one sleeve tube / one hand) at `near`."""
        bm = _bm.new(); bm.from_mesh(ob.data); bm.verts.ensure_lookup_table()
        seen, best = set(), None
        for v in bm.verts:
            if v.index in seen:
                continue
            comp, stack = [], [v]
            seen.add(v.index)
            while stack:
                x = stack.pop(); comp.append(x.index)
                for e in x.link_edges:
                    o = e.other_vert(x)
                    if o.index not in seen:
                        seen.add(o.index); stack.append(o)
            c = sum((bm.verts[i].co for i in comp), Vector()) / len(comp)
            score = (c - near).length
            if along is not None:      # the tube must run along the forearm direction
                ext = max((bm.verts[i].co - c).dot(along) for i in comp)
                score += 0.0 if ext > 0.15 * min(1.0, float(bpy.context.scene.get("typing_reach", 1.0))) else 1.0   # shorter when foreshortened
            if best is None or score < best[0]:
                best = (score, set(comp))
        bm.free()
        return best[1]

    typing = bpy.context.scene.get("typing")
    if typing:
        # Resting pose: both forearms swing forward about their elbows so the hands sit on the
        # keyboard (reference) instead of folded across the desk. Sleeves/hands keep their shape.
        trk = float(bpy.context.scene.get("typing_reach", 1.0))   # <1: forearm foreshortened, hands come back toward her
        rest = []
        _arms = list(bpy.context.scene.get("typing_reach_arms", [trk, trk]))
        for (e, h, t), trk in zip(((E, H, Vector(typing[0])), (L0, L1, Vector(typing[1]))), _arms):
            fv = piece(body, (e + h) / 2, (h - e).normalized())
            hv = piece(hands, h)
            q = (h - e).rotation_difference(t - e)
            ua_t = (t - e).normalized()
            for ob, sel in ((body, fv), (hands, hv)):
                for i in sel:
                    v = ob.data.vertices[i]
                    d = q @ (v.co - e)
                    v.co = e + ua_t * (d.dot(ua_t) * trk) + (d - ua_t * d.dot(ua_t))
            hc_ = sum((hands.data.vertices[i].co for i in hv), Vector()) / len(hv)
            rest.append((list(hc_), list(ua_t)))
        bpy.context.scene["hand_rest"] = [list(r[0]) + list(r[1]) for r in rest]   # [right, left]: centre + forearm dir (root space)
        H = E + (Vector(typing[0]) - E).normalized() * (H - E).length * _arms[0]
        L1 = L0 + (Vector(typing[1]) - L0).normalized() * (L1 - L0).length * _arms[1]

    phone_t = bpy.context.scene.get("phone_target")
    slate = None
    if bpy.context.scene.get("phone_pos"):
        # Phone placed in world space with its own small hand; the forearm reaches the wrist exactly
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        from phone_model import build_phone_slate
        sc_ = bpy.context.scene
        pm = tuple(sc_.get("phone_material", (0.4, 0.35)))       # (metallic, roughness)
        slate, wrist_local = build_phone_slate("Phone", tuple(sc_["phone_size"]), tuple(sc_["phone_color"]),
                                               tuple(sc_.get("phone_hand_color", (0.888, 0.479, 0.330))), pm[0], pm[1])
        slate.matrix_world = Matrix.LocRotScale(Vector(sc_["phone_pos"]),
                                                Euler([math.radians(a) for a in sc_.get("phone_rot", (0, 0, 0))]), None)
        bpy.context.view_layer.update()
        wrist_body = body.matrix_world.inverted() @ (slate.matrix_world @ Vector(wrist_local))
        phone_t = list(wrist_body)
        bpy.context.scene["phone_reach"] = (wrist_body - E).length / (H - E).length
        bpy.context.scene["phone_hand_scale"] = 0.0            # her own fist folds away inside the cuff
    if phone_t:
        # Arm_Phone: the top forearm swings up about its elbow so the hand holds a phone at her chest
        # (reference); the phone itself is a separate slab placed in that hand and shown with the pose
        pf = piece(body, (E + H) / 2, (H - E).normalized())
        ph = piece(hands, H)
        q = (H - E).rotation_difference(Vector(phone_t) - E)
        hs = float(bpy.context.scene.get("phone_hand_scale", 1.0))   # <1: smaller fist tucked behind the phone
        rk = float(bpy.context.scene.get("phone_reach", 1.0))        # <1: forearm foreshortened along its axis (phone close to her chest)
        ua = (Vector(phone_t) - E).normalized()
        def _reach(co):
            d = co - E
            return E + ua * (d.dot(ua) * rk) + (d - ua * d.dot(ua))
        hc = None
        if ph and hs != 1.0:
            hc = sum((_reach(E + q @ (hands.data.vertices[i].co - E)) for i in ph), Vector()) / len(ph)
        for ob, sel in ((body, pf), (hands, ph)):
            if not ob.data.shape_keys:
                ob.shape_key_add(name="Basis", from_mix=False)
            kb = ob.shape_key_add(name="Arm_Phone", from_mix=False)
            for i, v in enumerate(ob.data.vertices):
                co = _reach(E + q @ (v.co - E)) if i in sel else v.co
                if hc is not None and ob is hands and i in sel:
                    co = hc + (co - hc) * hs
                kb.data[i].co = co
        hand = E + (Vector(phone_t) - E).normalized() * (H - E).length * rk
        if slate is not None:
            ph_ob = slate
            # close the sleeve: a lavender cap over the cuff opening and a short wrist from the cuff to the palm
            sk = body.data.shape_keys.key_blocks["Arm_Phone"]
            cos = [sk.data[i].co for i in pf]
            proj = [(c - E).dot(ua) for c in cos]
            pmax = max(proj)
            ring = [c for c, pr in zip(cos, proj) if pr > pmax - 0.03]
            cuff = sum(ring, Vector()) / len(ring)
            rad = max((c - cuff - ua * (c - cuff).dot(ua)).length for c in ring)
            import bmesh as _bm2
            hm = bpy.data.objects["PhoneHand"].data
            hb = _bm2.new(); hb.from_mesh(hm)
            to_ph = ph_ob.matrix_world.inverted() @ body.matrix_world
            rot = ua.to_track_quat("Z", "Y").to_matrix().to_4x4()
            capm = Matrix.Translation(cuff + ua * 0.002) @ rot
            # taper the cuff snugly round the wrist (end ring drawn in toward the arm axis)
            tap = 0.62
            for i in pf:
                c = sk.data[i].co
                pr = (c - E).dot(ua)
                w = max(0.0, min(1.0, (pr - (pmax - 0.07)) / 0.07))
                if w > 0:
                    ax = E + ua * pr + (cuff - E - ua * (cuff - E).dot(ua))
                    sk.data[i].co = ax + (c - ax) * (1 - (1 - tap) * w * w)
            rad *= tap
            # rounded lavender dome closing the cuff (no flat cut, no hollow tube)
            res = _bm2.ops.create_icosphere(hb, subdivisions=2, radius=1.0)
            _bm2.ops.transform(hb, matrix=to_ph @ capm @ Matrix.Diagonal((rad * 1.02, rad * 1.02, rad * 0.45, 1.0)),
                               verts=res["verts"])
            outfit = body.data.materials[0]
            if outfit.name not in [m.name for m in hm.materials]:
                hm.materials.append(outfit)
            oi = [m.name for m in hm.materials].index(outfit.name)
            for f_ in {f_ for v in res["verts"] for f_ in v.link_faces}:
                f_.material_index = oi
            # no separate wrist: the cuff ends right at the mitten, which tucks into it
            hb.to_mesh(hm); hb.free()
            for p_ in hm.polygons:
                p_.use_smooth = False
        else:
            po = bpy.context.scene.get("phone_offset", (0.0, 0.0, 0.06))
            sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
            from phone_model import build_phone        # modelled in Blender: rounded body, glass back, camera module
            ph_ob = build_phone("Phone", tuple(bpy.context.scene.get("phone_size", (0.074, 0.009, 0.152))),
                                tuple(bpy.context.scene.get("phone_color", (0.012, 0.012, 0.016))),
                                camera=not bpy.context.scene.get("phone_plain", False))
            ph_ob.matrix_world = body.matrix_world @ Matrix.LocRotScale(
                hand + Vector(po), Euler([math.radians(a) for a in bpy.context.scene.get("phone_rot", (-18, 0, 8))]), None)
        ph_ob.hide_render = True
        for c in ph_ob.children:
            c.hide_render = True
        glow = bpy.context.scene.get("phone_glow")
        if glow:                                   # soft cool-white light from the screen onto her chin and glasses
            ld = bpy.data.lights.new("PhoneGlow", "POINT")
            ld.color = tuple(glow[:3]); ld.energy = glow[3]; ld.shadow_soft_size = 0.04
            lo = bpy.data.objects.new("PhoneGlow", ld)
            bpy.context.scene.collection.objects.link(lo)
            lo.parent = ph_ob
            lo.location = tuple(bpy.context.scene.get("phone_glow_loc", (0.0, 0.05, 0.02)))   # in front of the screen side (+Y), toward her face
            lo.hide_render = True
    if bpy.context.scene.get("mitten_hands") and bpy.context.scene.get("hand_rest"):
        # both hands become the same smooth rounded mitten as the one on the phone; her own fists hide
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        from phone_model import mitten_mesh
        hands.hide_render = True
        root_ = hands.parent
        for nm, r in zip(("Mitten_R", "Mitten_L"), bpy.context.scene["hand_rest"]):
            ob = bpy.data.objects.new(nm, mitten_mesh(nm, tuple(bpy.context.scene.get("phone_hand_color", (0.888, 0.479, 0.330)))))
            bpy.context.scene.collection.objects.link(ob)
            ob.parent = root_
            c, d = Vector(r[:3]), Vector(r[3:])
            d.z = 0.0
            c += d.normalized() * float(bpy.context.scene.get("mitten_push", 0.0))   # small hands peek out of the cuffs
            ob.matrix_parent_inverse = Matrix.Identity(4)
            ob.matrix_basis = Matrix.Translation(c) @ d.normalized().to_track_quat("Z", "Y").to_matrix().to_4x4()
    if bpy.context.scene.get("chin_style") == "cheek":
        # cheek: the *lower* forearm stands up on its elbow, fist against the side of her face
        # (reference pose); the top forearm stays lying across the desk
        E, H = L0, L1
        fore = piece(body, (L0 + L1) / 2, (L1 - L0).normalized())
        hand_v = piece(hands, L1)
        chin_target = Vector(bpy.context.scene.get("cheek_target", (0.16, -0.26, 1.21)))
    else:
        fore = piece(body, (E + H) / 2, (H - E).normalized())
        hand_v = piece(hands, H)
        chin_target = Vector((0.115, -0.27, 1.19))

    def pose(target):
        q = (H - E).rotation_difference(target - E)
        return lambda p: E + q @ (p - E)          # rigid swing about the elbow: sleeve keeps its shape

    for ob, sel in ((body, fore), (hands, hand_v)):
        if not ob.data.shape_keys:
            ob.shape_key_add(name="Basis", from_mix=False)
        basis = [v.co.copy() for v in ob.data.vertices]
        for name, target in (("Arm_Chin", chin_target),
                             ("Arm_Raise", Vector(bpy.context.scene.get("arm_raise", (0.23, -0.50, 1.10)))),
                             ("Arm_Drop", Vector(bpy.context.scene.get("arm_drop", (-0.30, -0.12, 0.40))))):
            kb = ob.shape_key_add(name=name, from_mix=False)
            mv = pose(target)
            for i, c in enumerate(basis):
                kb.data[i].co = mv(c) if i in sel else c
    return True


def style_for_episode():
    """Reference-style tweaks: darker, smaller mouth; tighter close-up on Maya;
    shallow depth of field so the window lights turn into big bokeh."""
    m = bpy.data.materials.get("M_Char_Mouth")
    if m:
        bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        bsdf.inputs["Base Color"].default_value = (0.07, 0.015, 0.02, 1)
    cams = {"Cam_Human": ((0.22, -0.98, 1.40), (0.45, 0.45, 1.27), 36, 1.6),   # headroom for captions
            "Cam_Mascot": ((0.06, -1.02, 0.98), (0.14, -0.20, 0.85), 45, 1.6),   # her face sits above the caption band
            "Cam_Wide": ((-0.02, -1.85, 1.16), (0.04, 0.30, 1.03), 35, 2.8)}   # tighter, desk-level, monitor in frame (reference)
    if bpy.context.scene.get("set", "desk") != "desk":
        return                                  # the alternate set placed its own cameras
    sp = os.path.join(EP_DIR, "script.py")     # an episode can frame its own shots (CAMS in script.py)
    if os.path.exists(sp):
        import importlib.util
        spec = importlib.util.spec_from_file_location("ep_cams", sp)
        mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
        cams.update({k: v for k, v in getattr(mod, "CAMS", {}).items() if len(v) == 4})   # 6-tuples: built later
        sky = bpy.data.materials.get("M_TwilightSky")
        stops = getattr(mod, "SKY_STOPS", None)     # (position, (r, g, b)) bottom -> top
        if sky and stops:
            ramp = next(n for n in sky.node_tree.nodes if n.type == "VALTORGB").color_ramp
            while len(ramp.elements) > 1:
                ramp.elements.remove(ramp.elements[-1])
            ramp.elements[0].position, ramp.elements[0].color = stops[0][0], (*stops[0][1], 1)
            for pos, col in stops[1:]:
                ramp.elements.new(pos).color = (*col, 1)
        if hasattr(mod, "EXPOSURE"):
            bpy.context.scene.view_settings.exposure = mod.EXPOSURE
    for name, (loc, tgt, lens, fstop) in cams.items():
        cam = bpy.data.objects[name]
        cam.location = loc
        cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        cam.data.lens = lens
        cam.data.dof.aperture_fstop = fstop
        if "base_lens" in cam:
            del cam["base_lens"]


# ---------------------------------------------------------------- classroom board
MARKER = {"blue": (47, 95, 208), "red": (216, 58, 58), "green": (46, 158, 91), "black": (12, 12, 16)}


POINTER_Q = {}
POINTER_S = {}                                   # frame -> stick length scale (tip reaches the item, reference)


def classroom_board():
    """Classroom set: the whiteboard is written on line by line (marker handwriting,
    strike-throughs, little drawings, arrows, wipes) from the episode's BOARD list, and
    Claude's pointer swings to whatever was just written.
    BOARD entries: (line_index, seconds_into_line, op, ...)
      ("title", text)                       title + underline across the top
      ("write", id, text, (u, v), colour[, size])   words, u/v in 0..1 of the board
      ("strike", id)                        red line through an item
      ("draw", id, kind, (u, v), size[, colour])    kind: stick | box | circle | check
      ("arrow", id, (u0, v0), (u1, v1), colour)
      ("wipe",)                             eraser clears the board"""
    sc = bpy.context.scene
    if sc.get("set") != "classroom":
        return
    sp = os.path.join(EP_DIR, "script.py")
    events = []
    mod = None
    if os.path.exists(sp):
        import importlib.util
        spec = importlib.util.spec_from_file_location("ep_board", sp)
        mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
        events = list(getattr(mod, "BOARD", []))
    from PIL import Image, ImageDraw, ImageFont
    H = 990
    _bg = sc.get("board_geom")
    W = int(round(H * _bg[3] / _bg[4])) if _bg else 1400      # texture matches the board's aspect (no stretch)
    font_path = sc.get("board_font")
    title_path = sc.get("board_title_font") or font_path   # episodes can set a bold title face (reference)
    fonts = {}
    PEN = getattr(mod, "BOARD_PEN", 11)          # marker line width (px); episodes can use a finer, neater pen
    TXT_W = getattr(mod, "BOARD_TEXT_WEIGHT", 3)
    KEEP_TITLE = getattr(mod, "BOARD_WIPE_KEEPS_TITLE", False)

    def font(size, path=None):
        key = (size, path or font_path)
        if key not in fonts:
            fonts[key] = ImageFont.truetype(key[1], size)
        return fonts[key]

    def ifont(it):
        return font(it["size"], title_path if it["op"] == "title" else None)

    # ---- timeline of states: each event becomes a few reveal steps
    steps = []                                   # (time, op, args, progress)
    for ev in events:
        line, dt, op, *args = ev
        t0 = LINES[line]["t"] + dt
        if op in ("write", "title"):
            text = args[1] if op == "write" else args[0]
            dur, n = min(1.4, 0.06 * len(text) + 0.25), 6
        elif op == "wipe":
            dur, n = 0.6, 4
        else:
            dur, n = 0.45, 4
        for k in range(1, n + 1):
            steps.append((t0 + dur * k / n, op, args, k / n))
    steps.sort(key=lambda x: x[0])

    items = {}                                   # id -> dict
    order = []

    def bbox(it):
        if it["op"] in ("write", "title"):
            f = ifont(it)
            x0, y0, x1, y1 = f.getbbox(it["text"])
            cx, cy = it["xy"]
            if it["op"] == "title":
                return (cx - (x1 - x0) / 2, cy - (y1 - y0) / 2 - 8, cx + (x1 - x0) / 2, cy + (y1 - y0) / 2 + 8)
            return (cx, cy - (y1 - y0) / 2 - 6, cx + (x1 - x0), cy + (y1 - y0) / 2 + 6)
        if it["op"] == "draw":
            cx, cy = it["xy"]; r = it["size"]
            return (cx - r, cy - r, cx + r, cy + r)
        if it["op"] == "arrow":
            (x0, y0), (x1, y1) = it["p0"], it["p1"]
            return (min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1))
        return (0, 0, 0, 0)

    def render(path, wipe_band=None):
        img = Image.new("RGB", (W, H), (250, 250, 250))
        d = ImageDraw.Draw(img)
        for iid in order:
            it = items[iid]
            p = it["p"]
            col = MARKER.get(it.get("col", "black"), MARKER["black"])
            if it["op"] in ("write", "title"):
                f = ifont(it)
                layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                ld = ImageDraw.Draw(layer)
                anchor = "mm" if it["op"] == "title" else "lm"
                ld.text(it["xy"], it["text"], font=f, fill=(*col, 255), anchor=anchor, stroke_width=TXT_W, stroke_fill=(*col, 255))   # marker weight
                x0, y0, x1, y1 = bbox(it)
                cut = int(x0 + (x1 - x0) * min(1.0, p * 1.05))
                if p < 1:
                    layer.paste((0, 0, 0, 0), (max(0, cut), 0, W, H))
                img.paste(layer, (0, 0), layer)
                if it["op"] == "title":
                    ux = 120 + (W - 240) * min(1.0, max(0.0, p * 1.4 - 0.4))
                    if ux > 120:
                        d.line((120, y1 + 18, ux, y1 + 18), fill=MARKER["black"], width=PEN + 1)
            elif it["op"] == "draw":
                cx, cy = it["xy"]; r = it["size"]; w = PEN
                if it["kind"] == "stick":
                    strokes = [("ell", (cx - r * 0.28, cy - r, cx + r * 0.28, cy - r * 0.45)),
                               ("ln", (cx, cy - r * 0.45, cx, cy + r * 0.35)),
                               ("ln", (cx - r * 0.45, cy - r * 0.15, cx + r * 0.45, cy - r * 0.15)),
                               ("ln", (cx, cy + r * 0.35, cx - r * 0.35, cy + r)),
                               ("ln", (cx, cy + r * 0.35, cx + r * 0.35, cy + r))]
                elif it["kind"] == "box":
                    strokes = [("ln", (cx - r, cy - r * 0.8, cx + r, cy - r * 0.8)), ("ln", (cx - r * 0.85, cy - r * 0.8, cx - r * 0.85, cy + r)),
                               ("ln", (cx + r * 0.85, cy - r * 0.8, cx + r * 0.85, cy + r)), ("ln", (cx - r * 0.85, cy + r, cx + r * 0.85, cy + r))]
                elif it["kind"] == "spider":                # doodle spider: round body, head on top, 4 bent legs a side
                    strokes = [("ell", (cx - r * 0.42, cy - r * 0.38, cx + r * 0.42, cy + r * 0.46)),
                               ("ell", (cx - r * 0.24, cy - r * 0.84, cx + r * 0.24, cy - r * 0.38))]
                    for k in range(4):
                        for sgn in (-1, 1):
                            strokes.append(("poly", (cx + sgn * r * 0.38, cy + (-0.24 + 0.20 * k) * r,
                                                     cx + sgn * r * 0.85, cy + (-0.78 + 0.36 * k) * r,
                                                     cx + sgn * r * 1.18, cy + (-0.30 + 0.48 * k) * r)))
                elif it["kind"] == "rect":                  # wide box (reference "BOX"): half-width r, half-height 0.62 r
                    hh = r * 0.62
                    strokes = [("ln", (cx - r, cy - hh, cx + r, cy - hh)), ("ln", (cx + r, cy - hh, cx + r, cy + hh)),
                               ("ln", (cx + r, cy + hh, cx - r, cy + hh)), ("ln", (cx - r, cy + hh, cx - r, cy - hh))]
                elif it["kind"] == "lines":                 # label lines drawn inside a box
                    strokes = [("ln", (cx - r, cy - r * 0.16, cx + r, cy - r * 0.16)), ("ln", (cx - r, cy + r * 0.16, cx + r, cy + r * 0.16))]
                elif it["kind"] == "circle":
                    strokes = [("ell", (cx - r, cy - r, cx + r, cy + r))]
                elif it["kind"] == "card":                  # index card: rectangle with two text lines
                    strokes = [("ln", (cx - r, cy - r * 0.6, cx + r, cy - r * 0.6)), ("ln", (cx + r, cy - r * 0.6, cx + r, cy + r * 0.6)),
                               ("ln", (cx + r, cy + r * 0.6, cx - r, cy + r * 0.6)), ("ln", (cx - r, cy + r * 0.6, cx - r, cy - r * 0.6)),
                               ("ln", (cx - r * 0.65, cy - r * 0.15, cx + r * 0.65, cy - r * 0.15)),
                               ("ln", (cx - r * 0.65, cy + r * 0.22, cx + r * 0.35, cy + r * 0.22))]
                elif it["kind"].startswith("phone"):        # phone with its own plug: body, cord, plug (wide | thin | square)
                    bw2 = r * 0.6
                    strokes = [("ln", (cx - bw2, cy - r, cx + bw2, cy - r)), ("ln", (cx + bw2, cy - r, cx + bw2, cy + r)),
                               ("ln", (cx + bw2, cy + r, cx - bw2, cy + r)), ("ln", (cx - bw2, cy + r, cx - bw2, cy - r)),
                               ("ln", (cx, cy + r, cx, cy + r * 2.1))]
                    pw, ph = {"phone": (0.47, 0.245), "phone_thin": (0.18, 0.40), "phone_sq": (0.30, 0.29)}.get(it["kind"], (0.3, 0.3))
                    y0p = cy + r * 2.1
                    strokes += [("ln", (cx - r * pw, y0p, cx + r * pw, y0p)), ("ln", (cx + r * pw, y0p, cx + r * pw, y0p + 2 * r * ph)),
                                ("ln", (cx + r * pw, y0p + 2 * r * ph, cx - r * pw, y0p + 2 * r * ph)), ("ln", (cx - r * pw, y0p + 2 * r * ph, cx - r * pw, y0p))]
                elif it["kind"] == "rect_tall":             # upright box (e.g. the reference "Claude" box)
                    hw = r * 0.85
                    strokes = [("ln", (cx - hw, cy - r, cx + hw, cy - r)), ("ln", (cx + hw, cy - r, cx + hw, cy + r)),
                               ("ln", (cx + hw, cy + r, cx - hw, cy + r)), ("ln", (cx - hw, cy + r, cx - hw, cy - r))]
                elif it["kind"] == "tangle":                # drawer of cables: crossed lines
                    strokes = [("ln", (cx - r, cy - r * 0.10, cx + r * 0.95, cy + r * 0.18)), ("ln", (cx - r * 0.95, cy + r * 0.20, cx + r, cy - r * 0.16)),
                               ("ln", (cx - r * 0.40, cy - r * 0.30, cx + r * 0.42, cy + r * 0.30))]
                else:                                       # check mark
                    strokes = [("ln", (cx - r, cy, cx - r * 0.3, cy + r * 0.7)), ("ln", (cx - r * 0.3, cy + r * 0.7, cx + r, cy - r * 0.8))]
                n = max(1, int(round(len(strokes) * p)))
                for kind, xy in strokes[:n]:
                    if kind == "ell":
                        d.ellipse(xy, outline=col, width=w)
                    else:
                        d.line(xy, fill=col, width=w, joint="curve")
            elif it["op"] == "arrow":
                (x0, y0), (x1, y1) = it["p0"], it["p1"]
                ex, ey = x0 + (x1 - x0) * p, y0 + (y1 - y0) * p
                d.line((x0, y0, ex, ey), fill=col, width=PEN)
                if p >= 1 and it.get("head", True):          # ("arrow", id, p0, p1, colour, False) = plain line
                    ang = math.atan2(y1 - y0, x1 - x0)
                    for da in (2.6, -2.6):
                        d.line((x1, y1, x1 + 3.8 * PEN * math.cos(ang + da), y1 + 3.8 * PEN * math.sin(ang + da)), fill=col, width=PEN)
            if it.get("strike", 0) > 0:
                x0, y0, x1, y1 = bbox(it)
                ym = (y0 + y1) / 2
                d.line((x0 - 8, ym, x0 - 8 + (x1 - x0 + 16) * it["strike"], ym), fill=MARKER["red"], width=PEN + 1)
        if wipe_band is not None:                           # eraser sweeping across (below the headline if it stays)
            top = int(bbox(items["_title"])[3] + 30) if KEEP_TITLE and "_title" in items else 0
            d.rectangle((0, top, int(W * wipe_band), H), fill=(250, 250, 250))
        img.save(path)

    out = os.path.join(EP_DIR, "board")
    seq = os.path.join(out, "seq")
    os.makedirs(seq, exist_ok=True)
    for fn in os.listdir(seq):
        os.remove(os.path.join(seq, fn))
    states = []                                  # (time, png)
    first = os.path.join(out, "state_000.png")
    render(first)
    states.append((-1e9, first))                 # (a title with a negative time is already on the board)
    targets = []                                 # (time, (u, v)) - where the pointer goes
    for k, (t, op, args, p) in enumerate(steps):
        band = None
        if op == "title":
            it = items.setdefault("_title", {"op": "title", "text": args[0], "size": int(sc.get("board_title_size", 104)), "xy": (W / 2, 105), "p": 0})
            if "_title" not in order:
                order.insert(0, "_title")
            it["p"] = p
        elif op == "write":
            iid, text, uv, col, *rest = args
            if iid not in items:
                items[iid] = {"op": "write", "text": text, "size": rest[0] if rest else 96, "col": col,
                              "xy": (uv[0] * W, uv[1] * H), "p": 0}
                order.append(iid)
                targets.append((t, uv))
            items[iid]["p"] = p
        elif op == "strike":
            items[args[0]]["strike"] = p
            if p == 1.0 or len(targets) == 0 or targets[-1][1] != items[args[0]]["xy"]:
                it = items[args[0]]
                targets.append((t, (it["xy"][0] / W + 0.06, it["xy"][1] / H)))
        elif op == "draw":
            iid, kind, uv, size, *rest = args
            if iid not in items:
                items[iid] = {"op": "draw", "kind": kind, "xy": (uv[0] * W, uv[1] * H), "size": size,
                              "col": rest[0] if rest else "black", "p": 0}
                order.append(iid)
                targets.append((t, uv))
            items[iid]["p"] = p
        elif op == "arrow":
            iid, p0, p1, col, *rest = args
            if iid not in items:
                items[iid] = {"op": "arrow", "p0": (p0[0] * W, p0[1] * H), "p1": (p1[0] * W, p1[1] * H), "col": col, "p": 0,
                              "head": rest[0] if rest else True}
                order.append(iid)
                targets.append((t, p1))
            items[iid]["p"] = p
        elif op == "wipe":
            band = p
            if p >= 1.0:
                keep = "_title" if KEEP_TITLE and "_title" in items else None   # episode option: the headline stays (reference)
                kept = items.get(keep)
                items.clear(); order.clear(); band = None
                if kept:
                    items["_title"] = kept; order.append("_title")
        path = os.path.join(out, f"state_{k + 1:03d}.png")
        render(path, band)
        states.append((t, path))

    # one image per frame (symlinks to the state shown at that frame) -> image sequence
    si = 0
    for f in range(1, LAST_FRAME + 1):
        t = (f - 1) / FPS
        while si + 1 < len(states) and states[si + 1][0] <= t:
            si += 1
        os.symlink(os.path.abspath(states[si][1]), os.path.join(seq, f"{f:04d}.png"))
    mat = bpy.data.materials.get("M_Board_Face")
    tex = mat.node_tree.nodes.get("BoardImage")
    img = bpy.data.images.load(os.path.join(seq, "0001.png"), check_existing=False)
    img.source = "SEQUENCE"
    tex.image = img
    tex.image_user.frame_duration = LAST_FRAME
    tex.image_user.frame_start = 1
    tex.image_user.frame_offset = 0
    tex.image_user.use_auto_refresh = True

    sc["board_times"] = [tt for tt, _uv in targets]           # Claude turns to the board as these are written
    if os.path.exists(sp):                                     # episode extra aims: (line, dt, (u, v)) - point without writing
        targets = sorted(targets + [(LINES[ln]["t"] + dt, uv) for ln, dt, uv in getattr(mod, "POINTER_AT", [])])
    # ---- pointer: swings to the newest item, taps while Claude talks
    ptr = bpy.data.objects.get("Claude_Pointer")
    if not ptr:
        return
    bx, by, bz, bw, bh = sc["board_geom"]
    pivot = Vector(sc["pointer_pivot"])

    def world(uv):
        return Vector((bx + (uv[0] - 0.5) * bw, by, bz + (0.5 - uv[1]) * bh))
    rest_uv = getattr(mod, "POINTER_REST", (0.25, 0.85))
    PTR_REACH = getattr(mod, "POINTER_REACH", 0)  # 0 = fixed stick; ~0.97 = tip just short of the board
    prev_q = None
    for f in range(1, LAST_FRAME + 1, 1):
        t = (f - 1) / FPS
        cur = rest_uv
        t_set, prev_uv = 0.0, rest_uv
        for tt, uv in targets:
            if tt - 0.35 <= t:                     # lead the writing a little
                prev_uv, cur, t_set = cur, uv, tt - 0.35
        k = ease((t - t_set) / 0.4)
        uv = (prev_uv[0] + (cur[0] - prev_uv[0]) * k, prev_uv[1] + (cur[1] - prev_uv[1]) * k)
        d = (world(uv) - pivot).normalized()
        q = Vector((0, 0, 1)).rotation_difference(d)
        cl = speaking(t, "C")
        if cl:                                     # little teaching taps while he talks
            side = d.cross(Vector((0, 0, 1))).normalized()
            q = Quaternion(side, 0.035 * math.sin(t * 9.0)) @ q
        POINTER_Q[f] = q                           # world aim; keyed in the main loop (counter to Claude's turn)
        if PTR_REACH:                              # telescopes so the tip always sits on the item (reference)
            POINTER_S[f] = max(0.6, (world(uv) - pivot).length * PTR_REACH / 0.86)


# ---------------------------------------------------------------- animation
SHOT_CAM = {"maya": "Cam_Human", "claude": "Cam_Mascot", "wide": "Cam_Wide", "board": "Cam_Board", "screen": "Cam_Screen", "navi": "Cam_Navi", "wide2": "Cam_Wide2", "maya2": "Cam_Human2"}


def animate():
    sc = bpy.context.scene
    sc.frame_start, sc.frame_end = 1, LAST_FRAME
    sc.render.fps = FPS
    try:                                         # per-frame keys: no Bezier overshoot
        bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"
    except Exception:
        pass

    style_for_episode()
    emod = None
    if sc.get("set", "desk") == "desk" and os.path.exists(os.path.join(EP_DIR, "script.py")):
        import importlib.util
        sys.path.insert(0, HERE)
        import desk_extras
        spec = importlib.util.spec_from_file_location("ep_extras", os.path.join(EP_DIR, "script.py"))
        emod = importlib.util.module_from_spec(spec); spec.loader.exec_module(emod)
        desk_extras.extra_cams(emod)                 # e.g. Cam_Screen
        desk_extras.screen_sequence(emod, EP_DIR, LINES, LAST_FRAME, FPS)
        desk_extras.rain(emod, EP_DIR, LAST_FRAME)

    # Camera cuts + slow push-in (lens +5% across each shot)
    sc.timeline_markers.clear()
    moves = {}
    sp = os.path.join(EP_DIR, "script.py")
    if os.path.exists(sp):
        import importlib.util
        spec = importlib.util.spec_from_file_location("ep_moves", sp)
        mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
        moves = {i: (a, b) for i, _cam, a, b in getattr(mod, "CAM_MOVES", [])}
        early = getattr(mod, "CUT_EARLY", {})       # cut to a line's shot sooner (e.g. the screen before it's read)
        if hasattr(mod, "EXPOSURE"):                # episode exposure (any set), e.g. a darker night mood
            sc.view_settings.exposure = mod.EXPOSURE
    else:
        early = {}
    # Episode-defined cameras: CAMS = {shot: (cam_name, loc, target, lens, fstop, focus_object_or_point)}
    # New angles for one episode (built from its reference) without touching the set's standard cameras.
    for shot, spec6 in (getattr(mod, "CAMS", {}) if os.path.exists(sp) else {}).items():
        if len(spec6) != 6:                       # desk episodes use 4-tuples for the standard cameras
            continue
        cname, loc, target, lens, fstop, focus = spec6
        cam = bpy.data.objects.get(cname)
        if cam is None:
            cd = bpy.data.cameras.new(cname)
            cam = bpy.data.objects.new(cname, cd)
            sc.collection.objects.link(cam)
            ref = bpy.data.objects["Cam_Wide"].data
            cd.sensor_fit, cd.sensor_width, cd.sensor_height = ref.sensor_fit, ref.sensor_width, ref.sensor_height
            cd.clip_start, cd.clip_end = ref.clip_start, ref.clip_end
        cam.location = loc
        cam.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        _roll = getattr(mod, "CAM_ROLL", {}).get(shot, 0.0)   # dutch angle in degrees (e.g. her face level in the close-up)
        if _roll:
            cam.rotation_euler = (cam.rotation_euler.to_quaternion() @ Quaternion((0, 0, 1), math.radians(_roll))).to_euler()
        cam.data.lens = lens
        cam.data.dof.use_dof = True
        cam.data.dof.aperture_fstop = fstop
        if isinstance(focus, str):
            cam.data.dof.focus_object = bpy.data.objects.get(focus)
        else:
            cam.data.dof.focus_object = None
            cam.data.dof.focus_distance = (Vector(focus) - Vector(loc)).length
        if "base_lens" in cam:
            del cam["base_lens"]
        SHOT_CAM[shot] = cname
    inserts = getattr(mod, "INSERT_SHOTS", {}) if os.path.exists(sp) else {}
    segs = []
    for i, l in enumerate(LINES):
        start = 1 if i == 0 else int(round((l["t"] - CUT_LEAD - early.get(i, 0.0)) * FPS)) + 1
        if i in inserts:                          # a silent cutaway just before this line (e.g. Navi pops up)
            ishot, isec = inserts[i]
            segs.append((start - int(round(isec * FPS)), ishot))
        segs.append((start, l["shot"]))
    for i, (start, shot) in enumerate(segs):
        end = segs[i + 1][0] - 1 if i + 1 < len(segs) else LAST_FRAME
        cam = bpy.data.objects[SHOT_CAM[shot]]
        m = sc.timeline_markers.new(f"{i:02d}_{shot}", frame=start)
        m.camera = cam
        base = cam.get("base_lens") or cam.data.lens
        cam["base_lens"] = base
        lens0, lens1 = base, base * 1.05
        if i in moves:                            # episode-specific move (e.g. the ending pulls back)
            lens0, lens1 = moves[i]
        cam.data.lens = lens0
        cam.data.keyframe_insert("lens", frame=start)
        cam.data.lens = lens1
        cam.data.keyframe_insert("lens", frame=end)
        if i in moves:                            # hold the camera's normal lens on its other shots
            cam.data.lens = base
            cam.data.keyframe_insert("lens", frame=start - 1)
        cpath = getattr(mod, "CAM_PATH", {}).get(i) if os.path.exists(sp) else None
        if cpath:                                 # hold the framing, then move to a new one over the last N frames
            n, to_loc, to_tgt, to_lens = cpath
            f0 = max(start, end - n)
            cam.data.lens = lens0
            cam.data.keyframe_insert("lens", frame=f0)
            cam.data.lens = to_lens
            cam.data.keyframe_insert("lens", frame=end)
            cam.keyframe_insert("location", frame=f0)
            cam.keyframe_insert("rotation_euler", frame=f0)
            cam.location = to_loc
            cam.rotation_euler = (Vector(to_tgt) - Vector(to_loc)).to_track_quat("-Z", "Y").to_euler()
            cam.keyframe_insert("location", frame=end)
            cam.keyframe_insert("rotation_euler", frame=end)
    sc.camera = bpy.data.objects[SHOT_CAM[segs[0][1]]]
    global SHOT_AT
    SHOT_AT = {}
    for i, (start, shot) in enumerate(segs):
        end = segs[i + 1][0] - 1 if i + 1 < len(segs) else LAST_FRAME
        for fr in range(start, end + 1):
            SHOT_AT[fr] = shot
    shot_turn = getattr(mod, "MASCOT_SHOT_ROT", {}) if os.path.exists(sp) else {}
    # SHOT_XFORM = {shot: {object: ((x, y), rot_z_deg, scale)}}: a prop cheated into place for one shot
    xf = getattr(mod, "SHOT_XFORM", {}) if os.path.exists(sp) else {}
    names = {n for d in xf.values() for n in d}
    for n in names:
        ob = bpy.data.objects[n]
        base = (ob.location.copy(), ob.rotation_euler.z, ob.scale.copy())
        for i, (start, shot) in enumerate(segs):
            o = xf.get(shot, {}).get(n)
            if o:
                ob.location = (o[0][0], o[0][1], base[0].z)
                ob.rotation_euler.z = math.radians(o[1]) if o[1] is not None else base[1]
                ob.scale = ((o[2],) * 3 if isinstance(o[2], (int, float)) else o[2]) if o[2] else base[2]
            else:
                ob.location, ob.rotation_euler.z, ob.scale = base
            for path in ("location", "rotation_euler", "scale"):
                ob.keyframe_insert(path, frame=start)
        for fc in all_fcurves(ob.animation_data.action):
            for kp in fc.keyframe_points:
                kp.interpolation = "CONSTANT"
        ob.location, ob.rotation_euler.z, ob.scale = base
    shot_pos = getattr(mod, "MASCOT_SHOT_POS", {}) if os.path.exists(sp) else {}
    if emod is not None:
        import desk_extras
        desk_extras.navi(emod, LINES, LAST_FRAME, FPS, SHOT_AT)
    global head_turn
    head_turn = getattr(mod, "HEAD_SHOT_ROT", {}) if os.path.exists(sp) else {}
    global head_line, pupil_line
    head_line = getattr(mod, "HEAD_LINE_ROT", {}) if os.path.exists(sp) else {}
    pupil_line = getattr(mod, "PUPIL_LINE", {}) if os.path.exists(sp) else {}
    global smile_lines
    smile_lines = getattr(mod, "SMILE_LINES", []) if os.path.exists(sp) else []
    sad_lines = getattr(mod, "SAD_LINES", {}) if os.path.exists(sp) else {}   # line -> how far the mouth corners turn down
    global arm_drop_shots
    arm_drop_shots = getattr(mod, "ARM_DROP_SHOTS", []) if os.path.exists(sp) else []   # near arm out of frame (cheat)
    only = dict(getattr(mod, "SHOT_ONLY", {}) if os.path.exists(sp) else {})
    all_shots = {sh for _, sh in segs}
    for name, shots in (getattr(mod, "SHOT_HIDE", {}) if os.path.exists(sp) else {}).items():
        only[name] = [sh for sh in all_shots if sh not in shots]       # hidden in these shots only
    for name, shots in only.items():
        root_ob = bpy.data.objects.get(name)                # prop seen only in some shots (cheated in, like the reference)
        if not root_ob:
            continue
        obs = [o for o in [root_ob] + list(root_ob.children_recursive) if not o.hide_render]   # leave parts hidden by design alone
        if name == "DeskLamp" and bpy.data.objects.get("Practical_DeskLamp"):
            obs.append(bpy.data.objects["Practical_DeskLamp"])
        prev = None
        for fr in range(1, LAST_FRAME + 1):
            hide = SHOT_AT.get(fr) not in shots
            if hide != prev:
                for ob in obs:
                    ob.hide_render = hide
                    ob.keyframe_insert("hide_render", frame=fr)
                prev = hide
    classroom_board()

    head = bpy.data.objects["Human_Head"]
    brows = bpy.data.objects["Human_Eyebrows"]
    brow_base = brows.location.copy()
    mouth = bpy.data.objects["Human_Mouth"].data.shape_keys.key_blocks
    lids = bpy.data.objects["Human_Eyelids"].data.shape_keys.key_blocks
    root = bpy.data.objects["Mascot_Root"]
    root_rz = root.rotation_euler.z
    root_loc = root.location.copy()
    eyes = bpy.data.objects["Mascot_Eyes"]
    # Dot-eye face: blinks squash the dots into lines (pupils scaled about their centre)
    pupils = bpy.data.objects["Human_Pupils"]
    dot_eyes = bpy.data.objects["Human_EyeWhites"].hide_render
    if dot_eyes:
        pm = pupils.data
        pc = sum((v.co for v in pm.vertices), Vector()) / len(pm.vertices)
        for v in pm.vertices:
            v.co -= pc
        pupils.location = pupils.location + pc
    pupil_base = pupils.location.copy()

    # Re-centre the mascot eyes' origin so they squint/blink in place
    me = eyes.data
    c = sum((v.co for v in me.vertices), Vector()) / len(me.vertices)
    for v in me.vertices:
        v.co -= c
    eyes.location = c
    sq_key = None                                  # squint widening key (made after the re-centre above)
    if float(bpy.context.scene.get("squint_x", 1.0)) != 1.0:
        _sx = float(bpy.context.scene["squint_x"])
        if not eyes.data.shape_keys:
            eyes.shape_key_add(name="Basis", from_mix=False)
        sq_key = eyes.shape_key_add(name="Squint_W", from_mix=False)
        for side in (-1, 1):
            ids = [v.index for v in eyes.data.vertices if v.co.x * side > 0]
            cx = sum(eyes.data.vertices[i].co.x for i in ids) / len(ids)
            for i in ids:
                sq_key.data[i].co.x = cx + (eyes.data.vertices[i].co.x - cx) * _sx


    vis = analyze_voice()
    xroot = bpy.data.objects.get("Codex_Root")        # Codex (sets that have him): talks with glow + tiny hops
    no_voice = {k: not any(v[0] for v in vis[k].values()) for k in ("M", "C")}   # placeholder audio: use line envelopes
    pose_off = tuple(bpy.context.scene.get("head_pose_offset", (0.0, 0.0, 0.0)))   # set-specific resting pose
    lid_base = float(bpy.context.scene.get("lid_base", 0.0))                       # tired: lids rest lower
    add_mouth_visemes()
    if getattr(mod, "MOUTH_BOX", False):          # small clean rectangle mouth: thin line closed, little box when talking
        _kb = bpy.data.objects["Human_Mouth"].data.shape_keys.key_blocks
        _zc = sum(d.co.z for d in _kb["Closed"].data) / 8
        def _box(name, hw, top, bot, rnd=0.0015, iw=None):
            iw = iw if iw is not None else hw * 0.34
            xs = (-hw, -iw, iw, hw)
            for i, d in enumerate(_kb[name].data):
                corner = i % 4 in (0, 3)
                z = _zc + (top if i < 4 else -bot)
                if corner:
                    z += -rnd if i < 4 else rnd      # corners pulled in: softly rounded box
                d.co.x, d.co.z = xs[i % 4], z
        _box("Closed", 0.0125, 0.0018, 0.0018, 0.0)
        _box("Talk_Open", 0.0105, 0.0035, 0.0085)
        _box("Talk_Wide", 0.0135, 0.0025, 0.0055)
        _box("Talk_O", 0.0075, 0.0040, 0.0090)
        for d in _kb["Smile"].data:
            d.co.x *= 0.62
        for v, d in zip(bpy.data.objects["Human_Mouth"].data.vertices, _kb["Closed"].data):
            v.co = d.co
    if bpy.context.scene.get("set") == "classroom" and os.path.exists(os.path.join(EP_DIR, "script.py")):
        import importlib.util                   # classroom episodes can opt into the hand-at-cheek pose
        _spec = importlib.util.spec_from_file_location("ep_arms", os.path.join(EP_DIR, "script.py"))
        _em = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(_em)
        _sc = bpy.context.scene
        if getattr(_em, "ARM_POSES", False):
            _sc["arm_poses"] = 1
        if getattr(_em, "CHIN_STYLE", None):
            _sc["chin_style"] = _em.CHIN_STYLE
        if getattr(_em, "CHIN_HOLD", False):
            _sc["chin_hold"] = 1
        if getattr(_em, "CHEEK_TARGET", None):
            _sc["cheek_target"] = _em.CHEEK_TARGET
    arms = add_arm_poses()
    if bpy.context.scene.get("torso_down"):
        extend_torso(float(bpy.context.scene["torso_down"]))
    phone_ob = bpy.data.objects.get("Phone")
    _pu = bpy.context.scene.get("phone_until")
    phone_until = ((int(round((LINES[_pu]["t"] - CUT_LEAD) * FPS)) + 1) if _pu < len(LINES) else 10 ** 9) if _pu is not None else 1
    _pf = int(bpy.context.scene.get("phone_from", 0))      # phone picked up at this line's cut (0 = from the start)
    phone_from = (int(round((LINES[_pf]["t"] - CUT_LEAD - float(bpy.context.scene.get("phone_from_early", 0.0))) * FPS)) + 1) if _pf > 0 else 1
    def _held(f):
        return phone_from <= f < phone_until
    phone_hide = set(bpy.context.scene.get("phone_hide_shots", []))
    static_rig = bool(bpy.context.scene.get("static_rig", False))
    pupil_phone_dz = float(bpy.context.scene.get("pupil_phone_dz", 0.0))
    phone_prev = None
    arm_keys = [o.data.shape_keys.key_blocks for o in (bpy.data.objects['Human_Body'], bpy.data.objects['Human_Hands'])] if arms else []

    # Natural blinks for Maya (every 2.5-4.5 s) and the mascot (every 3-6 s)
    rnd = random.Random(7)
    maya_blinks, t = [], 1.5
    _be = bpy.context.scene.get("blink_every")          # episode: blink every N frames (with a little jitter)
    while t < AUDIO_LEN:
        maya_blinks.append(t)
        t += (_be / FPS + rnd.uniform(-0.15, 0.15)) if _be else rnd.uniform(2.5, 4.5)
    mascot_blinks, t = [], 2.7
    while t < AUDIO_LEN:
        mascot_blinks.append(t)
        t += rnd.uniform(3.0, 6.0)

    def blink_amount(t, times, dur=0.17):
        for b in times:
            if b <= t < b + dur:
                x = (t - b) / dur
                return 1 - abs(2 * x - 1)
        return 0.0

    classroom = bpy.context.scene.get("set") == "classroom"
    board_times = list(bpy.context.scene.get("board_times", [])) if classroom else []
    pointer = bpy.data.objects.get("Claude_Pointer") if classroom else None
    for f in range(1, LAST_FRAME + 1):
        t = (f - 1) / FPS

        # ---------------- Maya ----------------
        me_env = env_s(t, "M")
        ml = speaking(t, "M")
        last_m = last_line_of(t, "M")
        act = last_m["act"] if last_m else "flat"
        since = t - last_m["t"] if last_m else 0.0
        fade_in = ease(since / 0.35) if last_m else 0.0

        o, wd, rd = vis["M"].get(f, (0.0, 0.0, 0.0))
        if no_voice["M"]:                                # no voice audio yet: open/close from the line's envelope
            o, wd, rd = env_at(t, "M"), 0.0, 0.0
        talk = clamp(0.95 * o * (1 - 0.5 * wd) * (1 - 0.6 * rd))  # "ah" (subtle, like the reference)
        talk_w = clamp(0.8 * o * wd)                         # "ee" / "s"
        talk_o = clamp(0.8 * o * rd)                         # "oo" / "oh"
        me_env = o
        smile = 0.0
        lid = blink_amount(t, maya_blinks)
        brow_dz = 0.0
        hx = hy = hz = 0.0

        if act == "worried":
            brow_dz, hy, hx = 0.006, 0.10, 0.04
        elif act == "flat":
            lid = max(lid, 0.32 * fade_in)           # deadpan half-lidded
        elif act == "surprised":
            brow_dz, hx = 0.014 * fade_in, -0.07 * fade_in
            talk = clamp(talk + 0.25 * fade_in) if ml else talk
        elif act == "thinking":
            hx, hy, hz = -0.07 * fade_in, -0.14 * fade_in, 0.10 * fade_in
        elif act == "chin":                          # cheek resting on her hand
            hy, hz = 0.10 * fade_in, -0.05 * fade_in
        elif act == "gesture":
            hx = -0.03 * fade_in
        elif act == "sleepy":                        # eyes half closed, head sinking into the pillow
            lid = max(lid, 0.80 * fade_in)
            hx += 0.06 * fade_in
            last_maya = [l for l in LINES if l["who"] == "M"][-1]
            if last_m is last_maya and t > last_m["t"] + last_m["d"]:   # she drifts off: eyes close
                drift = ease((t - last_m["t"] - last_m["d"] - 0.3) / 1.4)
                lid = max(lid, 0.80 + 0.20 * drift)
                hx += 0.03 * drift
        elif act == "wink":
            smile = 0.8 * fade_in
            hy = 0.14 * fade_in
            if ml and abs(t - (ml["t"] + ml["d"] - 0.25)) < 0.12:   # playful blink at the end
                lid = 1.0
        if ml:
            hx += me_env * 0.035                     # little nods on stressed syllables
        hx += 0.018 * math.sin(t * 0.7)              # slow idle head drift
        hy += 0.03 * math.sin(t * 0.45 + 1.0)

        # While Claude talks, Maya turns toward the mascot (down and to her right)
        cl = speaking(t, "C")
        listen = 0.0
        if cl:
            listen = ease((t - cl["t"]) / 0.5)
        elif last_line_of(t, "C") and not ml:
            lc = last_line_of(t, "C")
            listen = 1 - ease((t - (lc["t"] + lc["d"])) / 0.5)
        # Reference: while Claude talks she stays still in the background
        # (no turn toward him; idle drift eases out)
        hx -= 0.018 * math.sin(t * 0.7) * listen
        hy -= 0.03 * math.sin(t * 0.45 + 1.0) * listen
        if classroom:                                # while Claude explains she looks up at the board
            hx -= 0.16 * listen
            hz -= 0.10 * listen

        # Warm ending: she smiles at the final "Especially those."
        if t >= LINES[-1]["t"] - 0.2 and act != "sleepy":
            smile = max(smile, 0.7 * ease((t - LINES[-1]["t"] + 0.2) / 0.6))
            lid = max(lid if lid >= 0.9 else 0.0, 0.0)

        mouth["Talk_Open"].value = talk
        mouth["Talk_Open"].keyframe_insert("value", frame=f)
        mouth["Talk_Wide"].value = talk_w
        mouth["Talk_Wide"].keyframe_insert("value", frame=f)
        mouth["Talk_O"].value = talk_o
        mouth["Talk_O"].keyframe_insert("value", frame=f)
        if smile_lines and max([i for i, l in enumerate(LINES) if l["t"] - 0.05 <= t] or [0]) in smile_lines:
            smile = max(smile, 0.6)                  # warm smile at Navi (reference)
        _li = max([i for i, l in enumerate(LINES) if l["t"] - 0.05 <= t] or [0])
        if sad_lines and _li in sad_lines and LINES[_li]["who"] == "M":
            mouth["Smile"].slider_min = -1.0             # negative smile: corners turn down (sad, reference)
            smile = min(smile, -float(sad_lines[_li]) * ease((t - LINES[_li]["t"] + 0.05) / 0.4))
        elif sad_lines and _li - 1 in sad_lines and LINES[_li]["who"] != "M" and smile <= 0:
            smile = -float(sad_lines[_li - 1]) * (1 - ease((t - LINES[_li]["t"]) / 0.5))   # eases back after
        mouth["Smile"].value = smile
        mouth["Smile"].keyframe_insert("value", frame=f)
        if arm_keys:
            # chin: hand rests at her cheek while the 'chin' line and Claude's reply play;
            # gesture: hand lifts while she talks, then settles back to the desk
            chin = 0.0
            if act == "chin" and last_m:
                end = last_m["t"] + last_m["d"]
                chin = fade_in * (1 - ease((t - end - 0.3) / 0.6)) if t > end + 0.3 else fade_in
                if bpy.context.scene.get("chin_hold"):    # reference: the hand stays at her cheek until her next line
                    chin = fade_in
            raise_ = 0.0
            if act == "gesture" and last_m:
                end = last_m["t"] + last_m["d"]
                raise_ = fade_in * (1 - ease((t - end) / 0.5)) if t > end else fade_in
                raise_ *= 1 + 0.08 * math.sin(t * 5.0) * (1 if ml else 0)     # small beat while speaking
            prev = last_m and LINES.index(last_m) > 0 and [l for l in LINES[:LINES.index(last_m)] if l["who"] == "M"]
            if prev and prev[-1]["act"] == "chin" and act != "chin" and since < 0.5:   # ease the hand back down
                chin = max(chin, 1 - ease(since / 0.5))
            for kb in arm_keys:
                kb["Arm_Chin"].value = clamp(chin)
                kb["Arm_Chin"].keyframe_insert("value", frame=f)
                kb["Arm_Raise"].value = clamp(raise_)
                kb["Arm_Raise"].keyframe_insert("value", frame=f)
                kb["Arm_Drop"].value = 1.0 if SHOT_AT.get(f) in arm_drop_shots else 0.0
                kb["Arm_Drop"].keyframe_insert("value", frame=f)
                if "Arm_Phone" in kb:                     # phone up until the cut set by PHONE_UNTIL (reference)
                    kb["Arm_Phone"].value = 1.0 if (_held(f) and SHOT_AT.get(f) not in phone_hide) else 0.0
                    kb["Arm_Phone"].keyframe_insert("value", frame=f)
            if phone_ob is not None:
                _hid = (not _held(f)) or SHOT_AT.get(f) in phone_hide
                if _hid != phone_prev:                   # phone shown only while held, and not in PHONE_HIDE_SHOTS
                    for _o in (phone_ob, bpy.data.objects.get("PhoneGlow"), bpy.data.objects.get("PhoneHand")):
                        if _o is not None:
                            _o.hide_render = _hid
                            _o.keyframe_insert("hide_render", frame=f)
                    _mr = bpy.data.objects.get("Mitten_R")      # her right mitten rests on the desk once the phone is down
                    if _mr is not None:
                        _mr.hide_render = not _hid
                        _mr.keyframe_insert("hide_render", frame=f)
                    phone_prev = _hid
        lid = max(lid, lid_base)
        lids["Blink"].value = clamp(lid)
        lids["Blink"].keyframe_insert("value", frame=f)
        if dot_eyes:
            _ps = getattr(mod, "PUPIL_SCALE", (1.0, 1.0)) if os.path.exists(sp) else (1.0, 1.0)         # episode: pupil shape (e.g. tall ovals like the reference)
            pupils.scale = (_ps[0], 1.0, _ps[1] * (1.0 - 0.85 * clamp(lid)))
            pupils.keyframe_insert("scale", frame=f)
        if static_rig and _held(f):
            brow_dz += float(bpy.context.scene.get("brow_phone_dz", 0.0))
        brows.location = brow_base + Vector((0, 0, brow_dz))
        brows.keyframe_insert("location", index=2, frame=f)
        # resting pose like the reference: head turned a little and tipped down
        ht = head_turn.get(SHOT_AT.get(f), (0.0, 0.0, 0.0))     # per-shot look (e.g. at the monitor)
        # per-line look (head turn + gaze), eased in over 0.35 s from the previous line's look
        li = max([i for i, l in enumerate(LINES) if l["t"] - 0.05 <= t] or [0])
        def _look(tab, i, n):
            return tuple(tab.get(i, (0.0,) * n))
        a = ease((t - LINES[li]["t"] + 0.05) / 0.35) if li > 0 else 1.0
        hl = [p + (c - p) * a for p, c in zip(_look(head_line, li - 1, 3), _look(head_line, li, 3))]
        ht = tuple(x + y for x, y in zip(ht, hl))
        pg = [p + (c - p) * a for p, c in zip(_look(pupil_line, li - 1, 2), _look(pupil_line, li, 2))]
        _psh = (getattr(mod, "PUPIL_SHOT", {}) if os.path.exists(sp) else {}).get(SHOT_AT.get(f), (0.0, 0.0))   # per-shot gaze offset
        pg = [pg[0] + _psh[0], pg[1] + _psh[1]]
        gaze = Matrix.Rotation(pg[0], 3, "Z") @ Matrix.Rotation(-pg[1], 3, "X")   # eyeball-style: (yaw right, up)
        if static_rig:                                 # head locked straight; pupils only drop while she reads the phone
            pupils.location = pupil_base + Vector((float(bpy.context.scene.get("pupil_dx", 0.0)), 0.0, 0.0)) + (Vector((float(bpy.context.scene.get("pupil_phone_dx", 0.0)), 0.0, pupil_phone_dz))
                                            if _held(f) else Vector())   # eyes on the phone, level after; pupil_dx = resting glance (+ = screen right)
            pupils.rotation_euler = (0.0, 0.0, 0.0)
            head.rotation_euler = (math.radians(float(bpy.context.scene.get("head_phone_pitch", 0.0))) if _held(f) else 0.0, 0.0,
                                 math.radians(float(bpy.context.scene.get("head_yaw_phone", bpy.context.scene.get("head_yaw", 0.0)))
                                              if _held(f) else float(bpy.context.scene.get("head_yaw", 0.0))))   # + = toward Claude (screen right)
        else:
            _pd = (getattr(mod, "PUPIL_SHOT_SHIFT", {}) if os.path.exists(sp) else {}).get(SHOT_AT.get(f), (0.0, 0.0))   # per-shot parallel shift (both eyes move together)
            pupils.location = gaze @ pupil_base + Vector((_pd[0], 0.0, _pd[1]))
            pupils.rotation_euler = gaze.to_euler()
            head.rotation_euler = (hx + 0.07 + pose_off[0] + ht[0], hy + 0.06 + pose_off[1] + ht[1], hz - 0.12 + pose_off[2] + ht[2])
        pupils.keyframe_insert("location", frame=f)
        pupils.keyframe_insert("rotation_euler", frame=f)
        head.keyframe_insert("rotation_euler", frame=f)

        # ---------------- Claude mascot ----------------
        ce = env_at(t, "C") if no_voice["C"] else vis["C"].get(f, (0.0, 0.0, 0.0))[0]
        cl_line = cl
        last_c = last_line_of(t, "C")
        cact = last_c["act"] if last_c else ""
        csince = t - last_c["t"] if last_c else 0.0
        hop = 0.0
        squash = 0.035 * math.sin(t * 2.2)           # gentle idle breathing
        tilt = 0.0                                   # stays upright: no talking lean
        rz = root_rz
        eye_z = 1.0

        def bump(x, a, b):                           # 0 -> 1 -> 0 between a and b
            return math.sin(math.pi * clamp((x - a) / (b - a))) if a <= x <= b else 0.0

        jx = jy = jr = 0.0
        if cl_line:
            squash += -0.10 * ce                     # tiny upright pulse on syllables
            # Reference: a slight vibration while talking (tiny frame-to-frame jitter)
            rr = random.Random(f * 7919)
            amp = 0.35 + ce
            jx = (rr.random() - 0.5) * 0.006 * amp
            jy = (rr.random() - 0.5) * 0.003 * amp
            jr = (rr.random() - 0.5) * math.radians(3.0) * amp
            # ...and a quick little hop as each line starts
            if cact not in ("bounce", "excited"):
                s0 = t - cl_line["t"]
                hop = max(hop, 0.18 * bump(s0, 0.04, 0.34))
                squash += 0.16 * bump(s0, 0.0, 0.06) + 0.18 * bump(s0, 0.34, 0.46)
        if cact in ("bounce", "excited") and last_c:
            hops = (0.0,) if cact == "bounce" else (0.0, 0.62)
            amp = 0.32 if cact == "bounce" else 0.45
            for h0 in hops:
                s = csince - h0
                squash += 0.30 * bump(s, 0.0, 0.10)              # anticipation squat
                air = bump(s, 0.10, 0.50)
                hop = max(hop, amp * air)
                squash -= 0.22 * air                              # stretch in the air
                squash += 0.32 * bump(s, 0.50, 0.66)             # landing squash
        if cact == "look-away" and last_c:
            w = ease(csince / 0.35) * (1 - ease((csince - last_c["d"] - 0.3) / 0.4))
            rz = root_rz - math.radians(25) * w      # turns away, no lean
        if cact == "squint" and last_c:
            w = ease((csince - 0.1) / 0.3) * (1 - ease((csince - last_c["d"] - 0.4) / 0.3))
            eye_z = 1 - (1 - bpy.context.scene.get("squint_z", 0.30)) * w
        if cact == "tilt" and last_c:                # brief curious head-tilt, then upright
            w = ease(csince / 0.3) * (1 - ease((csince - 0.9) / 0.4))
            tilt = 0.22 * w
        if static_rig and not (os.path.exists(sp) and getattr(mod, "MASCOT_ALIVE", False)):   # Claude stands still on the desk: no hop, squash, lean or jitter
            hop = tilt = squash = 0.0
            jx = jy = jr = 0.0
            rz = root_rz
        elif not (os.path.exists(sp) and getattr(mod, "MASCOT_EYES_FIXED", False)):   # episode: eyes never shrink (moves only)
            eye_z *= 1 - 0.18 * ce                    # eyes flex with the voice
            eye_z *= 1 - 0.72 * blink_amount(t, mascot_blinks, 0.16)   # blink: eyes squash to small squares

        root["hop"], root["tilt"], root["squash"] = clamp(hop), clamp(tilt, -1, 1), clamp(squash, -1, 1)
        for p in ("hop", "tilt", "squash"):
            root.keyframe_insert(f'["{p}"]', frame=f)
        bturn = getattr(mod, "CLAUDE_BOARD_TURN_DEG", 35 if getattr(mod, "CLAUDE_TURNS_TO_BOARD", True) else 0)
        if board_times and bturn:                     # classroom: turns to the board while it's written, else faces camera
            wb = 0.0
            for tt in board_times:
                wb = max(wb, ease((t - tt + 0.55) / 0.35) * (1 - ease((t - tt - 1.3) / 0.45)))
            rz += math.radians(bturn) * wb
        if static_rig and SHOT_AT.get(f) in shot_turn:      # locked rig: exact facing per shot (straight at that camera)
            rz = math.radians(shot_turn[SHOT_AT[f]])
        elif SHOT_AT.get(f) in shot_turn and not static_rig:   # e.g. faces the monitor in the over-the-shoulder screen shot
            if getattr(mod, "MASCOT_SHOT_ROT_ABS", False):   # exact angle for that shot, no extra turns
                rz, jr = math.radians(shot_turn[SHOT_AT[f]]), 0.0
            else:
                rz += math.radians(shot_turn[SHOT_AT[f]]) - root_rz
        root.rotation_euler.z = rz + jr
        root.keyframe_insert("rotation_euler", index=2, frame=f)
        if f in POINTER_Q and pointer:                # pointer stays on the board item however Claude turns
            pointer.rotation_quaternion = Quaternion((0, 0, 1), -(rz + jr - root_rz)) @ POINTER_Q[f]
            pointer.keyframe_insert("rotation_quaternion", frame=f)
        if f in POINTER_S and pointer:
            pointer.scale = (1.0, 1.0, POINTER_S[f])
            pointer.keyframe_insert("scale", frame=f)
        base_loc = root_loc
        if SHOT_AT.get(f) in shot_pos and (not static_rig or bpy.context.scene.get("static_shot_pos")):   # cheated position for one shot
            px, py = shot_pos[SHOT_AT[f]]
            base_loc = Vector((px, py, root_loc.z))
        root.location = base_loc + Vector((jx, jy, 0.0))
        root.keyframe_insert("location", frame=f)
        eyes.scale = (1.0, 1.0, eye_z * float(getattr(mod, "MASCOT_EYE_Z", 1.0)))   # episode can make the eye bars taller
        eyes.keyframe_insert("scale", index=2, frame=f)
        if sq_key is not None:                         # squint also widens each bar about its own centre
            sq_key.value = clamp((1 - eye_z) / max(1e-6, 1 - float(bpy.context.scene.get("squint_z", 0.30))))
            sq_key.keyframe_insert("value", frame=f)

        # ---------------- Codex mascot ----------------
        if xroot is not None:
            xl = speaking(t, "X")
            xe = vis.get("X", {}).get(f, (0.0, 0.0, 0.0))[0] if xl else 0.0
            xs = 0.03 * math.sin(t * 1.9 + 1.3)          # idle breathing, out of step with Claude
            xh = 0.0
            if xl:
                s0 = t - xl["t"]
                xh = 0.14 * bump(s0, 0.03, 0.30)          # one small dry hop as he starts
                xs += 0.14 * bump(s0, 0.0, 0.05) + 0.14 * bump(s0, 0.30, 0.42) - 0.08 * xe
            xroot["hop"], xroot["squash"], xroot["tilt"] = clamp(xh), clamp(xs, -1, 1), 0.0
            xroot["glow"] = 1.0 + 0.7 * xe                 # ">_" brightens with his voice
            xroot["cursor"] = 1.0                          # ">_" always complete (his look never changes)
            for p in ("hop", "squash", "tilt", "glow", "cursor"):
                xroot.keyframe_insert(f'["{p}"]', frame=f)

    # Lip sync / acting curves: linear between per-frame keys
    for ob in (bpy.data.objects["Human_Mouth"].data.shape_keys, bpy.data.objects["Human_Eyelids"].data.shape_keys,
               brows, head, root, eyes) + ((xroot,) if xroot is not None else ()):
        ad = ob.animation_data
        if ad and ad.action:
            for fc in all_fcurves(ad.action):
                for kp in fc.keyframe_points:
                    kp.interpolation = "LINEAR"


# ------------------------------------------------------------------ render
def setup_render(res, samples):
    sc = bpy.context.scene
    w, h = (int(x) for x in res.split("x"))
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = w, h, 100
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    sc.cycles.adaptive_threshold = 0.05
    sc.cycles.max_bounces, sc.cycles.diffuse_bounces, sc.cycles.glossy_bounces = 4, 2, 1
    sc.render.use_persistent_data = True
    sc.render.image_settings.file_format = "JPEG"
    sc.render.image_settings.quality = 92


def render(out_dir, step, start, end):
    sc = bpy.context.scene
    os.makedirs(out_dir, exist_ok=True)
    for f in range(start, end + 1, step):
        path = os.path.join(out_dir, f"f{f:05d}.jpg")
        if os.path.exists(path):
            continue
        sc.frame_set(f)
        _ms = [m for m in sc.timeline_markers if m.frame <= f and m.camera]
        cam = max(_ms, key=lambda m: m.frame).camera if _ms else sc.camera
        if cam.name != getattr(render, "_last_cam", None):   # the first render after a camera change comes out
            bpy.ops.render.render(write_still=False)         # stale (props drawn from the old view): warm it up
            render._last_cam = cam.name
            sc.frame_set(f)                                  # re-evaluate after the warm-up (only this clears it)
        sc.render.filepath = path
        bpy.ops.render.render(write_still=True)
        print(f"frame {f}/{end}", flush=True)


if __name__ == "__main__":
    build()
    animate()
    blend = arg("--blend")
    _sp = os.path.join(EP_DIR, "script.py")
    if os.path.exists(_sp):                      # episode camera names (e.g. Cam_Maya_Phone), applied after the build
        import importlib.util
        _spec = importlib.util.spec_from_file_location("ep_rename", _sp)
        _m = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(_m)
        for _old, _new in getattr(_m, "CAM_RENAME", {}).items():
            _o = bpy.data.objects.get(_old)
            if _o is not None:
                _o.name = _new
                _o.data.name = _new
        _hook = getattr(_m, "POST_BUILD", None)   # episode-specific touches after the build (e.g. a phone that buzzes)
        if _hook is not None:
            _hook(bpy, LINES, FPS, CUT_LEAD)
    if blend:
        bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(blend))
    frames = arg("--frames")
    if frames:
        setup_render(arg("--res", "720x1280"), int(arg("--samples", "16")))
        step = int(arg("--step", "2"))
        render(os.path.abspath(frames), step, int(arg("--start", "1")), int(arg("--end", str(LAST_FRAME))))
    print("episode frames:", LAST_FRAME)
