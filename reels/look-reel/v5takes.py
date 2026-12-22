"""v5 takes (user: Claude voices not good, "You had 42" / "Sev" too slow, Maya's "I love this already" can be better).
Claude: every line made on its own with ElevenLabs multilingual v2 in his voice: steadier, truer to his voice than v3,
and read at natural speed. Cut-off answers are read whole and clipped.
Maya line 18: a standalone v3 take with an expressive setting. Each take is made once and cached in vo/v5/."""
import hashlib, json, os, urllib.request
VOICES = {'M': 'dzZghL9aPTcCifX82myZ', 'C': 'K6tqiJ0lVwyTVpsyAgQq'}
C_TEXT = {1: "You had forty-two", 3: "Eight thousand five hundred", 5: "Seven",
          7: "You ask me the same four things every morning.", 9: "I noticed. Fine. I'll go where you actually look.",
          12: "I made a widget.", 13: "It's connected to your lead tracker.", 15: "You got numbers. Numbers get a chart.",
          17: "Glance.", 20: "Shared it. Subscribe.", 22: "That was the plan."}
M_TEXT = {18: "[delighted, smiling] Oh, I love this already!",
          14: "[surprised] Wait... now it's a chart.",
          21: "[playfully] So now... I'll look at you more than Instagram."}
# Codex: his line is the reference's exact words, so it is the reference reading re-voiced in his voice (speech-to-speech),
# the delivery that worked in earlier reels (characters/voices.json)
X_TAKE = {19: "vo/pt/19.mp3"}


def tts(who, text, model, settings, extra=None):
    body = {'text': text, 'model_id': model, 'voice_settings': settings}
    if extra: body.update(extra)
    h = hashlib.sha1(json.dumps([who, body], sort_keys=True).encode()).hexdigest()[:10]
    out = f'vo/v5/{who}_{h}.mp3'
    if not os.path.exists(out):
        r = urllib.request.Request(f'https://api.elevenlabs.io/v1/text-to-speech/{VOICES[who]}?output_format=mp3_44100_128',
                                   data=json.dumps(body).encode(), headers={'xi-api-key': 'proxy-injected', 'Content-Type': 'application/json'})
        open(out, 'wb').write(urllib.request.urlopen(r, timeout=300).read())
    return out


def take(i):
    if i == 17:
        return 'vo/v5/C_79ec52c239.mp3'   # 'Glance.': the natural-speed take was heard as 'Glitz'; the earlier clear take of the one word
    if i in C_TEXT:
        return tts('C', C_TEXT[i], 'eleven_multilingual_v2',
                   {'stability': 0.45, 'similarity_boost': 0.85, 'style': 0.35, 'use_speaker_boost': True, 'speed': 1.0})   # natural speed (user: v5 'voice going fast')
    if i in X_TAKE:
        return X_TAKE[i]
    if i in M_TEXT:
        return tts('M', M_TEXT[i], 'eleven_v3', {'stability': 0.0})
    return None


if __name__ == '__main__':
    for i in sorted(list(C_TEXT) + list(M_TEXT) + list(X_TAKE)):
        print(i, take(i))
