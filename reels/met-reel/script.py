"""Daily life: "We've met" -- same set and shot pattern as the reference (2faee032-weve_met.mp4), 22 shots:
maya3q  her close-up, three-quarter from her right-front (Claude's side), white mug in both hands (lines 0-12)
claude  Claude close-up at desk level from the front-left, her body soft behind him at the right
claude2 the same, a little wider: her face peeks in at the top right (REF 16, 20)
wide    front wide: Claude at the front-left of the desk, monitor at the right, keyboard, mug, notepad + pen, sticky notes
mayaf   her front close-up, face centred, hands down (lines 14-20)
wide2   end: the wide, slow pull-back
Morning daylight: pale blue sky, grey-blue city blocks through the window bars (reference).
Captions show the user's script exactly."""
SCRIPT = [   # (who, text with ElevenLabs v3 tags, shot, act, unused)  -- reference shot in the comment
  ('M', "[softly] Claude, good morning.", 'maya3q', 'neutral', 0),                                   # 0  REF 1
  ('C', "[cheerfully] Hello! How can I help you today?", 'claude', 'bounce', 0),                    # 1  REF 2
  ('M', "[quietly] We've met.", 'maya3q', 'neutral', 0),                                     # 2  REF 3
  ('C', "[curious] Have we?", 'claude', 'squint', 0),                                                     # 3  REF 4
  ('M', "[matter-of-fact] Every day for a year.", 'maya3q', 'neutral', 0),                          # 4  REF 5
  ('C', "[cheerfully] That's a lot of conversations.", 'claude', 'talk', 0),                                # 5  REF 6
  ('M', "[softly] Yesterday, you helped me fix a client's entire marketing strategy.", 'maya3q', 'neutral', 0),   # 6 REF 7
  ('C', "[cheerfully] I'm sure we did great work.", 'claude', 'talk', 0),                           # 7  REF 8
  ('M', "[softly] You called me your favourite.", 'wide', 'neutral', 0),                      # 8  REF 9 (wide)
  ('C', "[lightly] I say nice things to everyone.", 'claude', 'talk', 0),                           # 9  REF 10
  ('M', "[quietly] I know. I saved the conversation anyway.", 'maya3q', 'neutral', 0),            # 10 REF 11
  ('C', "[surprised] You save what I say?", 'claude', 'talk', 0),                                # 11 REF 12
  ('M', "[softly] Someone has to remember.", 'maya3q', 'neutral', 0),                              # 12 REF 13
  ('C', "[curious] What else did I say?", 'claude', 'talk', 0),                                   # 13 REF 14
  ('M', "[matter-of-fact] That I should stop checking campaign results every ten minutes.", 'mayaf', 'neutral', 0),   # 14 REF 15
  ('C', "[curious] Did you?", 'claude2', 'talk', 0),                                                      # 15 REF 16
  ('M', "[flatly] No.", 'mayaf', 'neutral', 0),                                                   # 16 REF 17
  ('C', "[warmly] Then I'll tell you again tomorrow.", 'wide', 'talk', 0),                            # 17 REF 18 (wide)
  ('M', "[quietly] You won't remember.", 'mayaf', 'neutral', 0),                               # 18 REF 19
  ('C', "[warmly] You will.", 'claude2', 'talk', 0),                                                # 19 REF 20
  ('M', "[softly, smiling] Good morning, Claude.", 'mayaf', 'neutral', 0),                               # 20 REF 21
  ('C', "[cheerfully] Hello! How can I help you today?", 'wide2', 'bounce', 0),                     # 21 REF 22 (end wide, same take as line 1)
]
CAPTIONS = {0: "Claude, good morning.", 1: "Hello. How can I help you today?", 2: "We've met.", 3: "Have we?",
            4: "Every day for a year.", 5: "That's a lot of conversations.",
            6: "Yesterday, you helped me fix a client's entire marketing strategy.", 7: "I'm sure we did great work.",
            8: "You called me your favourite.", 9: "I say nice things to everyone.", 10: "I know. I saved the conversation anyway.",
            11: "You save what I say?", 12: "Someone has to remember.", 13: "What else did I say?",
            14: "That I should stop checking campaign results every ten minutes.", 15: "Did you?", 16: "No.",
            17: "Then I'll tell you again tomorrow.", 18: "You won't remember.", 19: "You will.",
            20: "Good morning, Claude.", 21: "Hello. How can I help you today?"}
SMILE_LINES = [20, 21]                 # REF 21-22: she smiles at the last "Good morning"
TAIL = 2.0

# ---- desk set: the sure-reel desk mirrored to the reference: Claude front-left, monitor at the right, morning daylight
DESK_LAYOUT = {
  "Monitor":     ((1.20, 0.02), -74, (1.05, 1.2, 1.32)),      # REF wide: at her left (screen right), turned toward her
  "Keyboard":    ((0.60, -0.17), 0, 1.25),                    # dark keyboard across her front
  "Mug":         ((0.64, -0.50), 0, (1.69, 1.69, 1.35)),      # white mug on the notepad, front of centre (REF 18, 22)
  "StickyNotes": ((0.98, -0.53), -4, (1.85, 1.25, 1.0)),      # yellow notes front-right (REF)
  "Mascot_Root": ((0.27, -0.33), None, None),   # REF: right by her right hand, at the keyboard's left end                 # Claude front-left of her, standing on the desk (REF wide)
}
SCREEN = [(0, 0.0, "code")]            # blue UI with light bars on the monitor (reference)
SCREEN_GLOW = 5.0
MONITOR_LIGHT = (8.0, (0.55, 0.65, 1.0), (1.05, 0.45, 1.20))
MUG_HANDLE_FIX = True
MONITOR_SCREEN_DROP = 0.08
RAIN = False
LIGHT_SET = {"Key_DeskWarm": (150, (-0.25, -1.7, 2.2), (0.45, 0.25, 1.25)),   # soft key from the front-left (Claude's side)
             "Key_MayaWarm": (78, (0.10, -1.3, 1.75), (0.45, 0.25, 1.25)),
             "Practical_DeskLamp": (0, None, None),
             "Rim_MascotWarm": (35, None, None),
             "Rim_WindowPurple": (0, None, None)}
LIGHT_COLORS = {"Key_DeskWarm": (1.0, 0.88, 0.74), "Key_MayaWarm": (1.0, 0.86, 0.74)}   # warm sun on her face and the desk (REF)   # clean morning light (reference)
LIGHT_SIZE = {"Key_DeskWarm": 2.4, "Key_MayaWarm": 1.8}
MASCOT_ROT_Z = 12                      # Claude turned a little toward the wide camera / her (REF)
MASCOT_SHOT_ROT = {"claude": -2, "claude2": -2}   # close-up: Claude square to the camera from the front-left (REF)
PROP_COLORS = {"M_NoteOrange": (1.0, 0.78, 0.12), "M_Paper": (0.92, 0.92, 0.90),   # yellow sticky notes, white notepad (reference)
               "M_Keycaps": (0.028, 0.028, 0.045), "M_KeycapsAccent": (0.05, 0.05, 0.08),
               "M_WarmWood": (0.20, 0.14, 0.11), "M_WarmWoodDark": (0.09, 0.065, 0.055), "M_DeskFront": (0.05, 0.036, 0.03),
               "M_MonitorPlastic": (0.012, 0.012, 0.014), "M_Wall": (0.16, 0.18, 0.22)}   # wall: soft grey-blue in daylight, not night purple
DESK_HIDE = ["DeskLamp", "Window_Frame", "Desk_Paper", "City_Far_LightsBlue", "City_Far_LightsYellow", "City_Near_LightsBlue", "City_Near_LightsYellow"]   # daytime: no lit windows
SET_ENV = {"HUMAN_ROT_Z": -2}
STATIC_RIG = True
MASCOT_ALIVE = True                    # Claude hops as he starts, bounces with the voice, blinks
HEAD_YAW = 0
PUPIL_DX = 0.0
PUPIL_SCALE = (1.0, 1.0)               # her original eyes
DESK_EXTEND_LEFT = 0.40
DESK_EXTEND_BACK = 0.06
TORSO_DOWN = 0.44
DESK_EXTEND_FRONT = 0.30
DESK_RAISE = -0.02
DESK_EXTEND_RIGHT = 0.55
TYPING = ((-0.062, -0.534, 1.03), (0.038, -0.534, 1.03))   # both hands wrap the mug at her centre (REF 1-13)
TYPING_REACH_ARMS = (0.65, 1.0)
HANDS_DOWN = ((-0.07, -0.56, 0.875), (0.09, -0.56, 0.875))   # from line 14: hands rest on the desk (REF 15-22)
ELBOWS = ((-0.27, -0.22, 0.87), (0.27, -0.21, 0.83))
HEAD_LINE_ROT = {i: (0.0, -0.06, 0.0) for i in range(22)}
HEAD_SHOT_ROT = {"maya3q": (0.07, 0.0, -0.05), "mayaf": (0.07, 0.0, -0.05),
                 "wide": (0.12, 0.0, -0.06), "wide2": (0.12, 0.0, -0.06)}   # user: a softer nod   # measured: face 12 deg to screen left and nodded down -> toward Claude by her right hand
PUPIL_LINE = {i: (0.0, 0.0) for i in range(22)}
PUPIL_SHOT_SHIFT = {"wide": (-0.006, -0.012), "wide2": (-0.006, -0.012), "mayaf": (-0.006, -0.006), "maya3q": (0.0, -0.006)}   # both eyes together, down toward Claude
DESK_PROPS = {
  "DeskFront": ("panel", (0.30, -0.665, 0.34, 2.70, 0.68), 0),
  "GlassBars": ("glasswall", (0.0, 1.30, 0.0, (-1.05, -0.20, 0.85, 1.70), (1.95,), (-1.1, 1.1), (0.95, 2.75), 0.95), 0),
}
SHOT_HIDE = {"Monitor": ["maya3q", "mayaf"]}
POST_HIDE = {"Ball_Orange": ["claude", "claude2"], "Stack_Teal": ["claude", "claude2"], "Stack_Yellow": ["claude", "claude2"], "Stack_Red": ["claude", "claude2"]}
CAMS = {
  "Cam_Wide":   ((0.50, -1.95, 1.60), (0.56, 0.22, 0.98), 30, 2.8),   # REF: desk shown deep -- keyboard, notebook, mug, desk front edge   # REF: close wide, she fills most of the width, monitor cut at the right
  "Cam_Human":  ((0.462, -0.87, 1.398), (0.462, 0.30, 1.398), 40, 2.2),
  "Cam_Mascot": ((0.58, -2.80, 0.90), (0.232, -0.33, 0.90), 130, 2.8),   # REF: long lens from the front-left, her body soft at the right
  "maya3q":  ("Cam_Human3Q", (0.10, -0.84, 1.36), (0.47, 0.42, 1.30), 33, 2.0, (0.45, 0.49, 1.35)),   # REF 1-13: three-quarter from her right-front
  "mayaf":   ("Cam_HumanF", (0.45, -0.90, 1.38), (0.45, 0.30, 1.38), 33, 2.0, (0.45, 0.49, 1.35)),     # REF 15-21: square to her, head centred, all hair in frame
  "claude2": ("Cam_Mascot2", (0.60, -2.55, 0.95), (0.25, -0.31, 1.00), 105, 2.8, (0.27, -0.33, 0.93)),   # REF 16, 20: wider, her face peeks in at the top right
}
EXTRA_CAMS = {
  "Cam_Wide2":  ((0.50, -1.95, 1.60), (0.56, 0.22, 0.98), 30, 2.8, 2.35),
}
EXPOSURE = 0.22                        # morning daylight like the reference: not dull, not too bright (user)
SKY_STOPS = [(0.0, (0.55, 0.88, 1.0)), (0.55, (0.30, 0.66, 0.95)), (1.0, (0.15, 0.42, 0.85))]   # clear blue morning sky (REF)   # pale morning blue (REF)
CAM_PATH = {21: (60, (0.50, -2.55, 1.75), (0.56, 0.22, 0.96), 30.0)}   # end wide pulls back (REF 22)
MUG_HELD_UNTIL = 14                   # mug in her hands through line 13 (REF 1-14), on the desk from line 14
SEAT = {}                              # REF: Claude stands right on the desk
SEAT_FWD = 0.0
MUG_HELD_SCALE = 0.66                  # user: held cup a little bigger
EXTRA = {   # (kind, location, size, colour, rot_z): desk dressing from the reference wides
  "Notepad":      ("box", (0.58, -0.54, 0.735), (0.32, 0.22, 0.010), (0.95, 0.95, 0.93), -3),   # white notebook (REF)
  "Notepad_Spine": ("box", (0.58, -0.54, 0.7405), (0.006, 0.22, 0.002), (0.55, 0.55, 0.55), -3),
  "Pen_Green":    ("box", (0.54, -0.58, 0.745), (0.15, 0.013, 0.013), (0.05, 0.40, 0.22), 16),   # green pen on the notebook (REF)
  "Stack_Teal":   ("box", (1.48, -0.30, 0.745), (0.22, 0.16, 0.03), (0.02, 0.40, 0.42), 8),
  "Stack_Yellow": ("box", (1.47, -0.30, 0.773), (0.20, 0.15, 0.026), (0.95, 0.72, 0.10), 5),
  "Stack_Red":    ("box", (1.48, -0.31, 0.799), (0.19, 0.14, 0.026), (0.80, 0.18, 0.08), 9),
  "Ball_Orange":  ("ball", (0.10, -0.50, 0.81), (0.075,), (0.85, 0.25, 0.06), 0),
}


def POST_BUILD(bpy, LINES, FPS, CUT_LEAD):
    """Claude's seat (box on a book) and the mug in her hands for the first lines."""
    from mathutils import Vector
    sc = bpy.context.scene
    root = bpy.data.objects["Mascot_Root"]
    base = root.matrix_world.translation.copy()
    z = base.z
    sc.frame_set(1)
    lift = sum(SEAT[k][0][2] for k in SEAT)
    for k, key in enumerate(SEAT):
        (w, d, h), col = SEAT[key]
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(base.x, base.y - SEAT_FWD, z - lift + h / 2))
        ob = bpy.context.active_object; ob.name = "Seat_" + key
        ob.scale = (w, d, h)
        bv = ob.modifiers.new("bv", "BEVEL"); bv.width = 0.004; bv.segments = 2
        m = bpy.data.materials.new("M_Seat_" + key); m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = 0.7
        ob.data.materials.append(m)
        ob.parent = root; ob.matrix_parent_inverse = root.matrix_world.inverted()   # the seat moves with Claude
        z += h
    ad = root.animation_data
    fcs = []
    if ad and ad.action:
        for layer in getattr(ad.action, "layers", []):
            for strip in layer.strips:
                for cb in getattr(strip, "channelbags", []):
                    fcs += list(cb.fcurves)
        fcs += list(getattr(ad.action, "fcurves", []) or [])
    zf = [fc for fc in fcs if fc.data_path == "location" and fc.array_index == 2]
    if zf:
        for kp in zf[0].keyframe_points:
            kp.co.y += lift; kp.handle_left.y += lift; kp.handle_right.y += lift
    else:
        root.location.z += lift
    # mug: held between her hands (lines 0..MUG_HELD_UNTIL-1), then on the desk where it stood
    mug = bpy.data.objects.get("Mug")
    rest = sc.get("hand_rest")
    hr = bpy.data.objects.get("Human_Root")
    if mug and rest and hr:
        hands_w = [hr.matrix_world @ Vector(r[:3]) for r in rest]
        mid = (hands_w[0] + hands_w[1]) / 2
        desk_loc = mug.location.copy()
        held = mug.matrix_world.translation.copy()
        held = Vector((mid.x, mid.y, mid.z - 0.031))      # mug's middle at the hands' middle: the hands wrap its sides (REF)
        f_put = int(round((LINES[MUG_HELD_UNTIL]["t"] - CUT_LEAD) * FPS)) + 1
        sc0 = mug.scale.copy()
        import math as _m
        rz0 = mug.rotation_euler.z
        mug.rotation_euler.z = rz0 + _m.radians(90); mug.keyframe_insert("rotation_euler", index=2, frame=1)   # handle turned away from the camera (REF: no handle seen)
        mug.keyframe_insert("rotation_euler", index=2, frame=f_put - 1)
        mug.rotation_euler.z = rz0; mug.keyframe_insert("rotation_euler", index=2, frame=f_put)
        mug.location = held; mug.keyframe_insert("location", frame=1)
        mug.scale = sc0 * MUG_HELD_SCALE; mug.keyframe_insert("scale", frame=1)
        mug.keyframe_insert("location", frame=f_put - 1); mug.keyframe_insert("scale", frame=f_put - 1)
        mug.location = desk_loc; mug.keyframe_insert("location", frame=f_put)
        mug.scale = sc0; mug.keyframe_insert("scale", frame=f_put)
        for fc in (mug.animation_data.action.fcurves if hasattr(mug.animation_data.action, "fcurves") else []):
            for kp in fc.keyframe_points:
                kp.interpolation = "CONSTANT"
        sc["mug_held_frames"] = [1, f_put - 1]
        # her hands come down onto the desk when the mug is put down (shape key on both forearms + hands)
        import bmesh
        E = [Vector(e) for e in ELBOWS]
        for ob in (bpy.data.objects["Human_Body"], bpy.data.objects["Human_Hands"]):
            bm = bmesh.new(); bm.from_mesh(ob.data); bm.verts.ensure_lookup_table()
            comps, seen = [], set()
            for v in bm.verts:
                if v.index in seen: continue
                st, comp = [v], []
                seen.add(v.index)
                while st:
                    x = st.pop(); comp.append(x.index)
                    for e in x.link_edges:
                        o = e.other_vert(x)
                        if o.index not in seen: seen.add(o.index); st.append(o)
                comps.append(comp)
            cos = [v.co.copy() for v in bm.verts]; bm.free()
            if not ob.data.shape_keys:
                ob.shape_key_add(name="Basis", from_mix=False)
            kb = ob.shape_key_add(name="Hands_Down", from_mix=False)
            for k, r in enumerate(rest):
                hc, e = Vector(r[:3]), E[k]
                q = (hc - e).rotation_difference(Vector(HANDS_DOWN[k]) - e)
                mid = (hc + e) / 2
                best = None
                for comp in comps:
                    c = sum((cos[i] for i in comp), Vector()) / len(comp)
                    d = (c - (hc if ob.name == "Human_Hands" else mid)).length
                    if ob.name != "Human_Body" or max((cos[i] - c).dot((hc - e).normalized()) for i in comp) > 0.08:
                        if best is None or d < best[0]: best = (d, comp)
                for i in best[1]:
                    kb.data[i].co = e + q @ (cos[i] - e)
            kb.value = 0.0; kb.keyframe_insert("value", frame=f_put - 1)
            kb.value = 1.0; kb.keyframe_insert("value", frame=f_put)

    # daytime city: grey-blue blocks lit by the morning (reference), not night silhouettes
    for mname, col, st in (("M_City_Near", (0.10, 0.15, 0.24), 1.0), ("M_City_Far", (0.20, 0.28, 0.40), 1.0)):
        m = bpy.data.materials.get(mname)
        if m:
            b = m.node_tree.nodes["Principled BSDF"]
            b.inputs["Base Color"].default_value = (*col, 1)
            b.inputs["Emission Color"].default_value = (*col, 1); b.inputs["Emission Strength"].default_value = st
    # desk dressing from the reference wide (notes, phone, book stack + ball at the right, shelf + plant at the left)
    import math, bmesh
    for name, (kind, loc, size, col, rz) in EXTRA.items():
        if kind == "box":
            bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
            ob = bpy.context.active_object; ob.scale = size
            bv = ob.modifiers.new("bv", "BEVEL"); bv.width = 0.003; bv.segments = 2
        else:
            bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=size[0], location=loc)
            ob = bpy.context.active_object
            for p in ob.data.polygons: p.use_smooth = False
        ob.name = name; ob.rotation_euler.z = math.radians(rz)
        m = bpy.data.materials.new("M_" + name); m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = 0.7
        ob.data.materials.append(m)
    # note under the mug: a small yellow sticky square (reference), not a big sheet
    pp = bpy.data.objects.get("Desk_Paper")   # white notepad under the mug (reference): keep its full size
    # monitor stand: base plate centred under the neck (reference)
    st = bpy.data.objects.get("Monitor_Stand")
    if st:
        me = st.data; zs = [v.co.z for v in me.vertices]; z0 = min(zs); z1 = max(zs)
        base = [v for v in me.vertices if v.co.z < z0 + 0.25 * (z1 - z0) * 0.2 + 0.004]
        neck = [v for v in me.vertices if v.co.z > z0 + 0.5 * (z1 - z0)]
        if base and neck:
            bc = sum((v.co for v in base), Vector()) / len(base); nc = sum((v.co for v in neck), Vector()) / len(neck)
            d = Vector((nc.x - bc.x, nc.y - bc.y, 0))
            for v in base: v.co += d
    # POST_BUILD props hidden in some shots (timeline markers name the shot)
    marks = sorted((m.frame, m.name.split("_", 1)[1]) for m in sc.timeline_markers)
    for name, shots in POST_HIDE.items():
        ob = bpy.data.objects.get(name)
        if not ob: continue
        for k, (f0, shot) in enumerate(marks):
            ob.hide_render = shot in shots
            ob.keyframe_insert("hide_render", frame=f0)
        for fc in (ob.animation_data.action.fcurves if hasattr(ob.animation_data.action, "fcurves") else []):
            for kp in fc.keyframe_points: kp.interpolation = "CONSTANT"
