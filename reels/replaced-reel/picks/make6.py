"""Four takes of each line the user wants changed: 1-2 Eleven v3 (natural tags), 3-4 Multilingual v2
(the most natural, least robotic reading of the same voice). Writes picks/<name>_<n>.mp3 and a
<name>_choices.mp3 with all four in order (1.5 s gaps)."""
import json, subprocess, urllib.request, numpy as np
V = {'M': 'dzZghL9aPTcCifX82myZ'}
V3 = {'stability': 0.5}
V2 = {'stability': 0.45, 'similarity_boost': 0.85, 'style': 0.25, 'use_speaker_boost': True}
V['C'] = 'K6tqiJ0lVwyTVpsyAgQq'
LINES = {   # Claude's "You're the only one who tells me": warm, quiet, a little touched (reference)
 'line20_onlyone': ('C', [('eleven_v3', "[warmly, softly, a little touched] You're the only one who tells me.", V3),
                          ('eleven_v3', "[quiet, sincere, gentle smile] You're the only one who tells me.", V3),
                          ('eleven_multilingual_v2', "You're the only one who tells me.", {'stability': 0.5, 'similarity_boost': 0.85, 'style': 0.25, 'use_speaker_boost': True}),
                          ('eleven_multilingual_v2', "You're the only one who tells me.", {'stability': 0.4, 'similarity_boost': 0.85, 'style': 0.4, 'use_speaker_boost': True})]),
}
SR = 44100
for name, (who, takes) in LINES.items():
    parts = []
    for k, (model, t, vs) in enumerate(takes):
        p = f'picks/{name}_{k + 1}.mp3'
        body = json.dumps({'text': t, 'model_id': model, 'voice_settings': vs}).encode()
        r = urllib.request.Request(f'https://api.elevenlabs.io/v1/text-to-speech/{V[who]}?output_format=mp3_44100_128', data=body,
                                   headers={'xi-api-key': 'x', 'Content-Type': 'application/json'})
        open(p, 'wb').write(urllib.request.urlopen(r).read())
        a = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True).stdout, np.float32)
        parts.append(a)
    out = []
    for a in parts:
        out += [a, np.zeros(int(1.5 * SR), np.float32)]
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-b:a', '160k', f'picks/{name}_choices.mp3'], input=np.concatenate(out).tobytes())
    print(name, [round(len(a) / SR, 2) for a in parts])
