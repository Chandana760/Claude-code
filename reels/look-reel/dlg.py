"""Voice the whole script as ONE natural conversation with ElevenLabs v3 dialogue (text-to-dialogue), in the user's own
voices (Maya, Claude, Codex), so turns flow like real talk. Made once and cached in vo/dlg/; each line is cut out by the
API's own per-line timestamps (voice_segments). take(i) gives a line's audio file."""
import base64, hashlib, json, os, subprocess, urllib.request
VOICES = {'M': 'dzZghL9aPTcCifX82myZ', 'C': 'K6tqiJ0lVwyTVpsyAgQq', 'X': 'r7RYga8dg1UIIL7P5C7G'}
from script import SCRIPT
SAY = {   # spoken text (light v3 delivery tags only); captions keep the user's script words
    0: "[curious] Claude, how many leads came in yesterday?",
    1: "You had forty-two\u2014",
    2: "How much did we spend on ads?",
    3: "Eight thousand five hund\u2014",
    4: "How many converted?",
    5: "Sev\u2014",
    6: "When's my next call?",
    7: "[dryly] You ask me the same four things every morning.",
    8: "[sheepish] And every morning I forget to open you.",
    9: "I noticed. Fine. I'll go where you actually look.",
    10: "Where's that?",
    11: "[surprised] You're on my home screen.",
    12: "I made a widget.",
    13: "It's connected to your lead tracker.",
    14: "Wait... now it's a chart.",
    15: "You got numbers. Numbers get a chart.",
    16: "What did you even use?",
    17: "Glance.",
    18: "[excited] Oh, I love this already!",
    19: "[deadpan] Can I have that widget?",
    20: "Shared it. Subscribe.",
    21: "So now I'll look at you more than Instagram.",
    22: "[smug] That was the plan.",
}
D = 'vo/dlg'


def make(seed=7):
    inputs = [{"text": SAY[i], "voice_id": VOICES[w]} for i, (w, *_r) in enumerate(SCRIPT)]
    key = hashlib.sha1(json.dumps([inputs, seed]).encode()).hexdigest()[:10]
    js = f'{D}/full_{key}.json'
    if not os.path.exists(js):
        body = json.dumps({"inputs": inputs, "model_id": "eleven_v3", "seed": seed}).encode()
        r = urllib.request.Request("https://api.elevenlabs.io/v1/text-to-dialogue/with-timestamps?output_format=mp3_44100_128",
                                   data=body, headers={"xi-api-key": "proxy-injected", "Content-Type": "application/json"})
        d = json.loads(urllib.request.urlopen(r, timeout=600).read())
        open(f'{D}/full_{key}.mp3', 'wb').write(base64.b64decode(d.pop("audio_base64")))
        json.dump(d, open(js, 'w'))
        print('generated', js)
    return key


def split(key):
    d = json.load(open(f'{D}/full_{key}.json'))
    segs = {}
    for s in d["voice_segments"]:
        i = s["dialogue_input_index"]
        a, b = segs.get(i, (s["start_time_seconds"], s["end_time_seconds"]))
        segs[i] = (min(a, s["start_time_seconds"]), max(b, s["end_time_seconds"]))
    for i, (a, b) in segs.items():
        out = f'{D}/{key}_{i:02d}.wav'
        if not os.path.exists(out):
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{a:.3f}', '-to', f'{b:.3f}', '-i', f'{D}/full_{key}.mp3',
                            '-ac', '1', '-ar', '44100', out], check=True)
    return segs


KEY = {}
OWN = {17: "vo/17_C_5e7cf57b52.mp3"}   # "Glance." read flat as a statement (the dialogue take rose like a question)            # line -> dialogue take key to use (default: the first full take)
_DEFAULT = None


def take(i):
    global _DEFAULT
    if _DEFAULT is None:
        _DEFAULT = make()
        split(_DEFAULT)
    if i in OWN:
        return OWN[i]
    k = KEY.get(i, _DEFAULT)
    split(k)
    return f'{D}/{k}_{i:02d}.wav'


if __name__ == '__main__':
    k = make(); print(k); print(split(k))
