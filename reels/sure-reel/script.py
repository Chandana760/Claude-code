"""Daily life: "Are you sure?" -- same desk set and shot pattern as the reference (ce8249e1-Are_you_sure.mp4):
maya2  her front close-up, face centred, white mug held in both hands at the bottom (lines 0-11), hands down after
claude Claude close-up at desk level, sitting on his seat (coral-red box on a dark teal book), her soft behind at the left
wide   front wide: monitor at the left turned toward her, keyboard, mug, sticky notes, Claude on his seat front-right
wide2  end: the same wide, slow pull-back
Sunset window (purple -> pink -> orange) with dark city blocks and lit windows, like the reference.
Captions show the user's script exactly."""
SCRIPT = [   # (who, text with ElevenLabs v3 tags, shot, act, unused)  -- reference shot for each line in the comment
  ('M', "[calm, a little suspicious] Claude, are you sure?", 'maya2', 'neutral', 0),                                   # 0  REF 0
  ('C', "[eager, agreeable] You're absolutely right. The CTR is one point four percent.", 'claude', 'bounce', 0),   # 1  REF 1
  ('M', "[deadpan] You said one point two percent.", 'maya2', 'neutral', 0),                                     # 2  REF 2
  ('C', "[cheerful, quick] It was one point two percent. Then you asked.", 'claude', 'talk', 0),                    # 3  REF 3
  ('M', "[patient, flat] I asked if you were sure.", 'maya2', 'neutral', 0),                                            # 4  REF 4
  ('C', "[calm, honest] I heard you're wrong.", 'claude', 'talk', 0),                                              # 5  REF 5
  ('M', "[deadpan, quick] So which CTR is it?", 'wide', 'neutral', 0),                                                    # 6  REF 6 (wide)
  ('C', "[helpful, eager] Which one do you want?", 'claude', 'talk', 0),                                           # 7  REF 7
  ('M', "[deadpan, quick] The correct one.", 'maya2', 'neutral', 0),                                                        # 8  REF 8
  ('C', "[cheerful, quick] One point two percent.", 'claude', 'talk', 0),                                                # 9  REF 9
  ('M', "[deadpan, suspicious] Are you sure?", 'maya2', 'neutral', 0),                                                     # 10 REF 10
  ('C', "[quick, a little unsure] One point four percent.", 'claude', 'squint', 0),                                     # 11 REF 11
  ('M', "[slow, careful, firm] Okay. Don't change your answer. Is it one point two percent?", 'maya2', 'neutral', 0),   # 12 REF 12
  ('C', "[quick, confident] Yes.", 'claude', 'talk', 0),                                                           # 13 REF 13 (+ her silent reaction, REF 14)
  ('C', "[quick, hedging] Unless you think it isn't.", 'claude', 'squint', 0),                            # 14 REF 15
  ('M', "[deadpan, quick] I think it is.", 'maya2', 'neutral', 0),                                                   # 15 REF 16
  ('C', "[cheerful, quick] Then I'm sure.", 'claude', 'talk', 0),                                              # 16 REF 17
  ('C', "[cheerful, quick] You check every metric twice.", 'wide', 'talk', 0),                                      # 17 REF 18 (wide)
  ('M', "[deadpan, quick] I know.", 'maya2', 'neutral', 0),                                                       # 18 REF 19
  ('C', "[cheerful, quick] It's why it works.", 'claude', 'talk', 0),                                                         # 19 REF 20
  ('M', "[hesitant, quick] It works.", 'maya2', 'neutral', 0),                                                          # 20 REF 21
  ('C', "[innocent, quick] Are you sure?", 'claude', 'talk', 0),                                                 # 21 REF 22
  ('M', "[deadpan, quick] Pull the report again.", 'wide2', 'neutral', 0),                                                # 22 REF 23 (end wide)
]
CAPTIONS = {0: "Claude, are you sure?", 1: "You're absolutely right. The CTR is 1.4%.", 2: "You said 1.2%.",
            3: "It was 1.2%, then you asked.", 4: "I asked if you were sure.", 5: "I heard you're wrong.",
            6: "So which CTR is it?", 7: "Which one do you want?", 8: "The correct one.", 9: "1.2%.",
            10: "Are you sure?", 11: "1.4%.", 12: "Okay. Don't change your answer. Is it 1.2%?", 13: "Yes,",
            14: "unless you think it isn't.", 15: "I think it is.", 16: "Then I'm sure.", 17: "You check every metric twice.",
            18: "I know.", 19: "It's why it works.", 20: "It works.", 21: "Are you sure?", 22: "Pull the report again."}
INSERT_SHOTS = {14: ("maya2", 1.4)}    # REF 14: her silent look between "Yes." and "...unless you think it isn't."
TAIL = 2.0                             # end wide keeps going after the last line

# ---- desk set: the designer-reel desk (solved to this creator's wide) with the reference's sunset window
DESK_LAYOUT = {
  "Monitor":     ((-0.30, 0.02), 74, (1.05, 1.2, 1.32)),      # REF wide: at her right (screen left), turned toward her
  "Keyboard":    ((0.31, -0.15), 0, 1.25),                    # dark keyboard across her front
  "Mug":         ((0.252, -0.464), 0, (1.69, 1.69, 1.35)),    # white mug front-left of centre (REF end wide)
  "StickyNotes": ((0.29, -0.53), 4, (1.85, 1.25, 1.0)),
  "Mascot_Root": ((0.610, -0.430), None, None),               # Claude front-right, on his seat (REF wide)
}
SCREEN = [(0, 0.0, "code")]            # code lines on the monitor (reference)
SCREEN_GLOW = 6.0                      # bright code screen like the reference
MONITOR_LIGHT = (10.0, (0.55, 0.65, 1.0), (0.45, 0.45, 1.20))
MUG_HANDLE_FIX = True
MONITOR_SCREEN_DROP = 0.08
RAIN = False
LIGHT_SET = {"Key_DeskWarm": (120, (1.15, -1.7, 2.2), (0.45, 0.25, 1.25)),
             "Key_MayaWarm": (55, (-0.45, -1.3, 1.75), (0.45, 0.25, 1.25)),
             "Practical_DeskLamp": (0, None, None),
             "Rim_MascotWarm": (45, None, None),
             "Rim_WindowPurple": (60, None, None)}
LIGHT_COLORS = {"Key_DeskWarm": (1.0, 0.86, 0.72), "Key_MayaWarm": (1.0, 0.88, 0.86)}   # warm sunset light (reference)
LIGHT_SIZE = {"Key_DeskWarm": 2.2, "Key_MayaWarm": 1.6}
MASCOT_ROT_Z = -9
MASCOT_SHOT_ROT = {"claude": 0}
MASCOT_SHOT_POS = {"claude": (0.76, -0.43)}   # close-up: Claude cheated right so she sits soft at the left edge (REF)       # close-up: Claude square to the camera (reference)
PROP_COLORS = {"M_NoteOrange": (1.0, 0.36, 0.08), "M_Paper": (1.0, 0.80, 0.12),   # yellow note under the mug + orange sticky notes (reference)
              
               "M_Keycaps": (0.028, 0.028, 0.045), "M_KeycapsAccent": (0.05, 0.05, 0.08),
               "M_WarmWood": (0.16, 0.115, 0.105), "M_WarmWoodDark": (0.075, 0.055, 0.05), "M_DeskFront": (0.045, 0.032, 0.028),
               "M_MonitorPlastic": (0.012, 0.012, 0.014)}
DESK_HIDE = ["DeskLamp", "Window_Frame"]
SET_ENV = {"HUMAN_ROT_Z": -2}
STATIC_RIG = True                      # head steady (reference)
MASCOT_ALIVE = True                    # Claude still moves like the reference: hop as he starts, bounce with the voice, blinks, squint
HEAD_YAW = 0                           # (unused: head follows HEAD_LINE_ROT)
PUPIL_DX = 0.0
PUPIL_SCALE = (1.0, 1.0)               # her original eyes (user: keep Maya's eyes as they were)
DESK_EXTEND_LEFT = 0.25
DESK_EXTEND_BACK = 0.06
TORSO_DOWN = 0.44
DESK_EXTEND_FRONT = 0.30
DESK_RAISE = -0.02
DESK_EXTEND_RIGHT = 0.40
TYPING = ((-0.062, -0.534, 1.03), (0.038, -0.534, 1.03))   # both hands level, one each side of the mug at her centre, wrapping it (REF)
TYPING_REACH_ARMS = (0.65, 1.0)        # her right forearm is longer: foreshortened (toward camera) so both hands meet on the mug
HANDS_DOWN = ((-0.07, -0.56, 0.875), (0.09, -0.56, 0.875))   # from line 12: both hands rest on the desk in front of her (REF 18, 23)
ELBOWS = ((-0.27, -0.22, 0.87), (0.27, -0.21, 0.83))         # animate.py add_arm_poses: E, L0 (root space)
HEAD_LINE_ROT = {i: (0.0, -0.06, 0.06) for i in range(23)}   # REF close-ups: face square to the camera (Claude sits just in front of her)
HEAD_SHOT_ROT = {"wide": (0.06, 0.0, 0.10), "wide2": (0.06, 0.0, 0.10)}   # REF wide: face square to Claude in front of her, a slight nod down
PUPIL_LINE = {i: (0.0, 0.0) for i in range(23)}   # no eye rotation (it made the eyes look crossed)
PUPIL_SHOT_SHIFT = {"wide": (0.010, -0.010), "wide2": (0.010, -0.010), "maya2": (0.008, 0.0)}   # both eyes shift together toward Claude (wide: down-right; close-up: right)
DESK_PROPS = {
  "DeskFront": ("panel", (0.075, -0.665, 0.34, 2.35, 0.68), 0),
  "GlassBars": ("glasswall", (0.0, 1.30, 0.0, (-1.05, -0.20, 0.85, 1.70), (1.95,), (-1.1, 1.1), (0.95, 2.75), 0.95), 0),
  "CityBokeh": ("bokeh", (0.0, 2.6, 0.0, 14, (-1.4, 2.0), (0.9, 2.5), [(1.0, 0.85, 0.55), (1.0, 0.42, 0.30)], 2.5), 0),
}
SHOT_HIDE = {"Monitor": ["maya2"]}
POST_HIDE = {"Ball_Orange": ["claude"], "Note_Orange2": ["claude"], "Stack_Teal": ["claude"], "Stack_Yellow": ["claude"], "Stack_Red": ["claude"]}   # POST_BUILD props kept out of Claude's close-up
CAMS = {
  "Cam_Wide":   ((0.45, -1.966, 1.58), (0.182, 0.30, 0.953), 31.5, 2.8),
  "Cam_Human":  ((0.462, -0.87, 1.398), (0.462, 0.30, 1.398), 40, 2.2),
  "Cam_Mascot": ((0.76, -2.90, 0.95), (0.76, -0.43, 0.95), 130, 2.8),   # REF: long lens from far back -- her body soft at the left, her face above the frame   # from the right: she is soft at the left edge (REF)
}
EXTRA_CAMS = {
  "Cam_Human2": ((0.39, -0.87, 1.36), (0.39, 0.30, 1.30), 45, 2.2, 1.12),   # tighter: her face as large as the reference (eyes read bigger)   # REF her close-up: glasses ~60% of the width, centred
  "Cam_Wide2":  ((0.45, -1.966, 1.58), (0.182, 0.30, 0.953), 31.5, 2.8, 2.35),
}
EXPOSURE = -0.30
SKY_STOPS = [(0.0, (1.0, 0.35, 0.10)), (0.42, (0.95, 0.16, 0.38)), (0.70, (0.48, 0.08, 0.45)), (1.0, (0.16, 0.05, 0.32))]   # orange horizon -> magenta -> purple (REF)
CAM_PATH = {23: (72, (0.45, -3.29, 2.17), (0.18, 0.30, 0.90), 39.5)}   # end wide pulls back (reference)
MUG_HELD_UNTIL = 12                   # mug in her hands through line 11 (REF 0-10), back on the desk from line 12
SEAT = {"book": ((0.34, 0.24, 0.020), (0.02, 0.12, 0.12)),    # dark teal book
        "box":  ((0.31, 0.21, 0.024), (0.62, 0.10, 0.05))}
SEAT_FWD = -0.04                       # seat sits a little forward: Claude's feet stand in its middle (REF)
MUG_HELD_SCALE = 0.54                  # held mug a touch bigger, still wrapped by both hands (user)
EXTRA = {   # (kind, location, size, colour, rot_z): desk dressing from the reference wide
  "Note_Orange2": ("box", (0.70, -0.60, 0.732), (0.15, 0.09, 0.004), (1.0, 0.40, 0.08), 3),
  "Phone_Flat":   ("box", (0.02, -0.50, 0.735), (0.13, 0.065, 0.009), (0.015, 0.015, 0.02), -6),
  "Stack_Teal":   ("box", (1.04, -0.32, 0.745), (0.22, 0.16, 0.03), (0.02, 0.14, 0.14), -8),
  "Stack_Yellow": ("box", (1.05, -0.32, 0.773), (0.20, 0.15, 0.026), (0.95, 0.72, 0.10), -5),
  "Stack_Red":    ("box", (1.04, -0.33, 0.799), (0.19, 0.14, 0.026), (0.80, 0.18, 0.08), -9),
  "Ball_Orange":  ("ball", (0.87, -0.56, 0.81), (0.08,), (0.95, 0.30, 0.06), 0),
  "Shelf_L1":     ("box", (-0.60, 0.60, 1.45), (0.04, 0.30, 1.40), (0.45, 0.17, 0.06), 0),
  "Shelf_L2":     ("box", (-0.85, 0.60, 1.45), (0.04, 0.30, 1.40), (0.45, 0.17, 0.06), 0),
  "Shelf_Board":  ("box", (-0.72, 0.60, 1.40), (0.28, 0.30, 0.03), (0.45, 0.17, 0.06), 0),
  "Plant_Ball":   ("ball", (-0.70, 0.58, 1.50), (0.09,), (0.55, 0.62, 0.06), 0),
}    # coral-red box Claude sits on


def POST_BUILD(bpy, LINES, FPS, CUT_LEAD):
    """Claude's seat (box on a book) and the mug in her hands for the first lines."""
    from mathutils import Vector
    sc = bpy.context.scene
    root = bpy.data.objects["Mascot_Root"]
    base = root.matrix_world.translation.copy()
    z = base.z
    sc.frame_set(1)
    lift = sum(SEAT[k][0][2] for k in ("book", "box"))
    for k, key in enumerate(("book", "box")):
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
    pp = bpy.data.objects.get("Desk_Paper")
    if pp:
        pp.scale.x *= 0.42; pp.scale.y *= 0.80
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
