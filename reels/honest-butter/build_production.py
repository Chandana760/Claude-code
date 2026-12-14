"""Builds production.json for the Honest Butter reel and checks that the shot
narration slices join back into narration.txt exactly."""
import json, pathlib

HERE = pathlib.Path(__file__).parent

CHARACTER_STYLE = (
    "Stop-motion claymation puppet with natural adult proportions: head about one sixth of body height, "
    "full-length torso and legs, tall and grounded, never chibi or stubby. Sculpted from matte terracotta-toned "
    "plasticine with no shine: warm orange-terracotta skin showing visible sculpting-tool strokes, fine thumbprints "
    "and slightly uneven hand-smoothed surfaces. A long face with a long, heavy, slightly drooping rounded nose. "
    "Large off-white eyeballs with small black pupils, framed above by a thick heavy upper eyelid covering the top "
    "third of each eye and below by a puffy sculpted fold, like an under-eye bag, beneath each eye. Thick sculpted "
    "eyebrows with tool-line texture, a small mouth, large simple ears, big chunky hands with thick fingers. Hair, "
    "beards and moustaches are chunky sculpted clay with deep tool grooves. Clothes are sculpted clay with soft folds "
    "and a subtle felt-like texture, buttons as small clay discs."
)
SET_STYLE = (
    "Hand-built stop-motion miniature puppet set, everything sculpted from matte plasticine and simple painted wood, "
    "simplified chunky rounded shapes, smooth surfaces with subtle thumbprints, clean uncluttered composition with "
    "only a few large hero props, slightly exaggerated proportions, cohesive warm palette, tilt-shift shallow depth "
    "of field, looks like a real tabletop stop-motion set photographed in a studio. Not photorealistic, no real-world "
    "clutter, no realistic stone, brick or plant textures, no people, no text."
)

CHARACTERS = {
    "FARMER": "Middle-aged farmer, tall and lean with slightly stooped shoulders. Deep terracotta-brown clay skin. "
              "Clean-shaven chin with a thick dark-brown sculpted walrus moustache, curly dark-brown hair poking out "
              "under the hat, square jaw, round bulb nose, bushy dark-brown eyebrows. Wide-brimmed woven straw hat, "
              "cream collarless linen shirt with rolled sleeves, brown suspenders, dark brown trousers with a round "
              "knee patch, brown leather work boots. Usually carries a block of butter on a white cloth. Calm, sly, "
              "good-natured; gestures: shrug with palms up, hat held to chest, raised index finger.",
    "BAKER": "Middle-aged baker, tall with a round belly. Light terracotta clay skin. Small pointed reddish-brown "
             "goatee and short sideburns, no moustache, full round cheeks, thick reddish-brown eyebrows. Tall white "
             "pleated chef's toque, white double-breasted chef jacket with clay-disc buttons, long white apron dusted "
             "with flour, dark grey trousers, black clogs. Proud, suspicious, hot-tempered; gestures: narrowed eyes, "
             "squinting at butter, face flushing bright red.",
    "JUDGE": "Elderly judge, tall and thin. Warm orange-terracotta clay skin. Silver-white hair combed straight back, "
             "clean chin with long white sculpted side-whiskers, small half-moon spectacles low on a long narrow nose, "
             "bushy white eyebrows. Black judge's robe with a white neck cloth, black shoes. Patient, shrewd, fair; "
             "gestures: peering over glasses, leaning forward, weighing items on a scale.",
    "TOWNSFOLK": "A group of ten village townsfolk of mixed ages, varied terracotta skin tones from light to deep "
                 "terracotta-brown, varied chunky clay hairstyles and caps, simple clothes in teal, rust, mustard, "
                 "plum and cream, brown shoes.",
}

SETS = {
    "BAKERY": "Small village bakery interior: sage-green plaster walls, teal-painted wooden shelves of round clay "
              "loaves, a thick wooden counter, a copper balance scale with a 1 lb copper weight, a doorway with a "
              "teal frame opening onto a sunny cobbled lane. Warm morning light from the doorway.",
    "LANE": "Village lane at sunrise: rounded clay cobbles, a few chunky round trees, the bakery front with a teal "
            "door and a blank wooden sign. Warm low golden sunrise light.",
    "SQUARE": "Village square: rounded cobbles leading to a small cream clock-tower courthouse with a rust-red flag, "
              "a few chunky trees, blue sky. Bright warm midday light.",
    "COURTROOM": "Small courtroom: slate-blue plaster walls, tall arched window, a high walnut judge's bench with a "
                 "gavel and a small copper balance scale, rows of walnut benches for the public. Warm shafts of "
                 "window light.",
    "FARMHOUSE": "Farmhouse kitchen: cream plaster wall with one small square window, a rustic wooden table with an "
                 "old wooden balance scale, a clay butter crock. Warm golden window light.",
}

# (vo, visual, shot, camera, characters, set, mood, source, still_move, motion_prompt, sfx)
S = [
 ("Every single morning,", "A wooden paddle presses into a pale butter block on a sage-green cloth; the cut edge slumps slightly.", "macro", "slow push-in", [], "BAKERY", "warm", "animate", None, "The wooden paddle slowly presses down and slices into the soft butter, the edge slumps.", None),
 ("a farmer carried a pound of fresh butter", "The farmer walks along the cobbled lane at sunrise, holding a butter block on a white cloth in both hands, gentle smile.", "medium", "slow tracking", ["FARMER"], "LANE", "warm", "animate", None, "He walks calmly toward camera, butter held level, a small content smile.", None),
 ("down to the village bakery.", "Seen from inside, the farmer stands framed in the teal bakery doorway holding the butter on a cloth, sunny lane behind him.", "wide", "static", ["FARMER"], "BAKERY", "warm", "still", "push_in", None, {"prompt": "small shop bell jingles", "duration": 1.5}),
 ("He traded it for one loaf of bread,", "Close-up on the counter: the farmer's chunky hands slide the butter across while the baker's hands push a round loaf back.", "close-up", "static", ["FARMER", "BAKER"], "BAKERY", "warm", "animate", None, "The butter slides one way across the counter and the loaf slides the other way.", None),
 ("and it went on like that for years.", "Wide shot inside the bakery: the same handover at the counter, bright green summer trees through the doorway.", "wide", "static", ["FARMER", "BAKER"], "BAKERY", "warm", "still", "static", None, None),
 ("But one day", "The same wide handover, now with snow outside the doorway and a frosty window.", "wide", "static", ["FARMER", "BAKER"], "BAKERY", "cool", "still", "static", None, {"prompt": "soft winter wind gust", "duration": 1.5}),
 ("the baker began to wonder.", "Close-up of the baker behind the counter, eyes narrowing with suspicion, one eyebrow raised, butter in front of him.", "close-up", "slow push-in", ["BAKER"], "BAKERY", "warm", "animate", None, "His eyes slowly narrow and one eyebrow rises.", None),
 ("The butter looked a little small.", "The baker holds the butter block up between thumb and finger and squints at it.", "medium close-up", "static", ["BAKER"], "BAKERY", "warm", "still", "push_in", None, None),
 ("He set it on his own scale,", "Macro: the butter block is set onto one copper pan of a balance scale, a 1 lb copper weight on the other pan.", "macro", "static", [], "BAKERY", "warm", "animate", None, "A chunky clay hand sets the butter on the pan; the pans wobble.", {"prompt": "copper scale pans clink and wobble", "duration": 1.5}),
 ("and it came up short.", "Macro: the butter pan floats high while the 1 lb weight pan sinks low.", "macro", "rack focus", [], "BAKERY", "warm", "still", "push_in", None, None),
 ("The next day, short again,", "The same scale with the butter pan high, grey rainy light, raindrops on the window behind.", "insert", "static", [], "BAKERY", "cool", "still", "pan_right", None, {"prompt": "light rain on window", "duration": 2}),
 ("and the day after that.", "The same scale with the butter pan high, the baker's large shadow falling across it, cool blue light.", "low-angle", "static", [], "BAKERY", "cool", "still", "push_in", None, None),
 ("The baker was furious.", "Close-up of the baker, jaw clenched, cheeks flushing red, flour puffing off his toque.", "close-up", "slow push-in", ["BAKER"], "BAKERY", "warm", "animate", None, "His cheeks flush red and his jaw clenches; a small puff of flour lifts off his hat.", None),
 ("How long had this farmer been cheating him?", "Over the baker's shoulder, through the doorway: the farmer strolls happily away down the lane with a loaf under his arm.", "over-the-shoulder", "static", ["BAKER", "FARMER"], "BAKERY", "warm", "still", "push_in", None, None),
 ("He grabbed him by the collar", "The red-faced baker grabs the surprised farmer by the shirt collar over the counter.", "two-shot", "static", ["BAKER", "FARMER"], "BAKERY", "warm", "animate", None, "The baker reaches out and grabs the farmer's collar; the farmer's eyebrows jump.", {"prompt": "cloth grab and startled gasp", "duration": 1}),
 ("and marched him straight to the judge.", "Wide, framed by a wooden doorway: the baker drags the farmer across the cobbled square toward the clock-tower courthouse.", "wide", "static", ["BAKER", "FARMER"], "SQUARE", "warm", "animate", None, "The baker strides toward the courthouse, pulling the stumbling farmer behind him.", {"prompt": "hurried footsteps on cobbles", "duration": 2}),
 ('"Is this true?', "Low-angle close-up of the judge on the high bench, peering down over half-moon glasses, a butter block on the bench.", "low-angle", "slow push-in", ["JUDGE"], "COURTROOM", "warm", "still", "push_in", None, {"prompt": "single gavel knock in a quiet room", "duration": 1}),
 ('Is your butter too light?"', "The judge taps the butter block on the bench with one finger.", "insert", "static", ["JUDGE"], "COURTROOM", "warm", "still", "static", None, None),
 ("The farmer just shrugged.", "The farmer stands before the bench, lifts his straw hat and shrugs, easy half-smile, crowd on benches behind.", "medium", "static", ["FARMER", "TOWNSFOLK"], "COURTROOM", "warm", "animate", None, "He lifts his hat slightly and shrugs his shoulders, calm smile.", {"prompt": "quiet crowd murmur", "duration": 2}),
 ('"Your Honour, I\'m a simple farmer.', "The farmer holds his straw hat to his chest and dips his head humbly.", "medium close-up", "static", ["FARMER"], "COURTROOM", "warm", "still", "push_in", None, None),
 ('I don\'t even own a set of weights."', "The farmer turns his palms outward, hands empty, eyebrows raised.", "medium", "static", ["FARMER"], "COURTROOM", "warm", "animate", None, "He slowly opens his empty hands, palms out.", None),
 ('"Then how do you weigh it?"', "Close-up of the judge frowning and leaning forward, glasses sliding down his nose.", "close-up", "static", ["JUDGE"], "COURTROOM", "warm", "still", "push_in", None, None),
 ('"That\'s simple," said the farmer.', "Close-up of the farmer raising one index finger with a knowing smile.", "close-up", "static", ["FARMER"], "COURTROOM", "warm", "animate", None, "He raises one finger and gives a small knowing smile.", None),
 ('"I have an old balance scale.', "The farmhouse kitchen: a wooden balance scale on a rustic table in warm window light, the farmer beside it.", "wide", "slow pull-out", ["FARMER"], "FARMHOUSE", "warm", "still", "pull_out", None, None),
 ("Each morning I put the baker's one-pound loaf on one side,", "The farmer sets a round loaf on the left pan of the wooden scale, which drops.", "medium", "static", ["FARMER"], "FARMHOUSE", "warm", "animate", None, "He places the loaf on the left pan and it sinks.", {"prompt": "wooden scale creak", "duration": 1.5}),
 ("then add butter to the other", "Close-up: butter is spooned onto the right pan.", "close-up", "static", [], "FARMHOUSE", "warm", "still", "push_in", None, None),
 ('until it\'s level."', "Macro: the wooden beam settles perfectly level, loaf on one side, butter on the other.", "macro", "static", [], "FARMHOUSE", "warm", "still", "static", None, None),
 ("The whole room turned to the baker,", "Wide from behind the judge: the packed courtroom, every head turns toward the baker standing in the aisle.", "wide", "static", ["TOWNSFOLK", "BAKER", "FARMER", "JUDGE"], "COURTROOM", "warm", "animate", None, "All the townsfolk turn their heads together toward the baker.", {"prompt": "crowd gasp then hush", "duration": 2}),
 ("and his face went bright red.", "Close-up of the baker as his face turns from terracotta to bright tomato red, a puff of steam from his toque.", "close-up", "slow push-in", ["BAKER"], "COURTROOM", "warm", "animate", None, "His whole face turns bright red and a small puff of steam rises from his hat.", {"prompt": "kettle-like steam puff", "duration": 1}),
 ("Because the butter weighed exactly as much", "The judge places a loaf and a butter block on the copper scale on his bench.", "medium", "static", ["JUDGE"], "COURTROOM", "warm", "still", "push_in", None, {"prompt": "copper pans clink", "duration": 1}),
 ("as his bread.", "Insert: the copper pans settle perfectly level.", "insert", "static", [], "COURTROOM", "warm", "still", "static", None, None),
 ("And his bread had never weighed a pound.", "Macro: the loaf alone against the 1 lb copper weight; the loaf pan floats up.", "macro", "slow push-in", [], "COURTROOM", "warm", "still", "push_in", None, None),
 ("In life, the scale you use on others", "The empty bakery at dusk, the copper scale on the counter in a single sunbeam.", "wide", "slow pull-out", [], "BAKERY", "warm", "still", "pull_out", None, None),
 ("is the one they end up using on you.", "The humbled baker slides an extra loaf across the counter to the farmer; both smile a little.", "two-shot", "static", ["BAKER", "FARMER"], "BAKERY", "warm", "animate", None, "The baker sheepishly slides a second loaf across; the farmer smiles and tips his hat.", None),
 ("Follow, so you don't miss the next story.", "End card: the channel handle over a soft-focus bakery counter with the copper scale.", "static", "static", [], "BAKERY", "warm", "still", "static", None, None),
]

def char_sheet(cid):
    return (f"Claymation character turnaround sheet. {CHARACTER_STYLE} Character: {CHARACTERS[cid]} Three full-body views "
            "of the same puppet side by side: front, three-quarter and side, with the identical outfit and footwear in "
            "every view. Neutral standing pose, plain warm grey backdrop, soft warm studio light, no labels, no text.")

def build():
    shots = []
    for i, (vo, vis, sh, cam, chars, st, mood, src, mv, mot, sfx) in enumerate(S, 1):
        light = "warm amber light" if mood == "warm" else "cool blue light"
        d = {"id": f"S{i:02d}", "vo": vo, "visual": vis, "shot": sh, "camera": cam, "characters": chars,
             "set": st, "mood": mood, "source": src,
             "image_prompt": f"{vis} {sh} shot, vertical 9:16, mouths closed, {light}, claymation stop-motion miniature."}
        if src == "animate": d["motion_prompt"] = mot
        else: d["still_move"] = mv
        if sfx: d["sfx"] = sfx
        shots.append(d)
    shots[-1]["hold"] = 2.5
    prod = {
        "slug": "honest-butter", "title": "The Honest Butter",
        "lesson": "The scale you use on others is the one they end up using on you.",
        "callback": "", "cta": "Follow, so you don't miss the next story.", "budget_usd": 8, "looks_approved": False,
        "voice_direction": "warm, calm, mid-low male storyteller telling a fable, unhurried, small pause before the reveal and the lesson",
        "music": {"prompt": "Gentle whimsical instrumental storybook music: pizzicato strings, felt piano, music box, light clarinet, ~70 bpm, lifts gently near the reveal and resolves warmly, no vocals."},
        "characters": [{"id": k, "name": k.title(), "card": v, "sheet_prompt": char_sheet(k)} for k, v in CHARACTERS.items()],
        "sets": [{"id": k, "card": v, "plate_prompt": f"Empty stop-motion set: {v} {SET_STYLE} Soft shadows. 9:16 vertical."} for k, v in SETS.items()],
        "shots": shots,
    }
    narr = " ".join(open(HERE / "narration.txt").read().split())
    joined = " ".join(s["vo"] for s in shots)
    assert joined == narr, "vo slices do not match narration"
    (HERE / "production.json").write_text(json.dumps(prod, indent=2, ensure_ascii=False))
    print(f"ok: {len(shots)} shots, {sum(s['source']=='animate' for s in shots)} animated")

if __name__ == "__main__":
    build()
