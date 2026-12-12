"""Audition: 3 readings per line (A natural v2 model, B v3 natural no tags, C current take) -> audition.mp4 with labels.
Each take generated once and cached in vo/aud/."""
import json, os, re, subprocess, urllib.request, importlib.util
from PIL import Image, ImageDraw, ImageFont
sp = importlib.util.spec_from_file_location('ep', 'script.py'); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
VOICES = {'M': 'dzZghL9aPTcCifX82myZ', 'C': 'K6tqiJ0lVwyTVpsyAgQq'}
PLAIN = {0: "Claude… can you design an ad?", 1: "That's Alex's job.", 2: "Alex is on leave until Monday. The campaign launches tomorrow.",
         3: "Give me a minute.", 4: "Wait… you made this?", 5: "With Higgsfield MCP.", 6: "I'm sending it to Alex.",
         7: "He replied. He's asking who made this.", 8: "Tell him it was a team effort.",
         9: "He says, “Move the logo three pixels to the left.”"}
LINES = sorted(PLAIN)
def tts(who, text, model, settings, path):
    if os.path.exists(path): return path
    body = json.dumps({'text': text, 'model_id': model, 'voice_settings': settings}).encode()
    r = urllib.request.Request(f'https://api.elevenlabs.io/v1/text-to-speech/{VOICES[who]}?output_format=mp3_44100_128', data=body,
                               headers={'xi-api-key': 'proxy-injected', 'Content-Type': 'application/json'})
    open(path, 'wb').write(urllib.request.urlopen(r).read()); print('  generated', path); return path
cur = {i: l for i, l in enumerate(json.load(open('lines.json'))['lines'])}
import voices_pick_cache  # noqa: E402  (written below: current picked take per line)
segs = []
for i in LINES:
    who = m.SCRIPT[i][0]
    a = tts(who, PLAIN[i], 'eleven_multilingual_v2', {'stability': 0.45, 'similarity_boost': 0.8, 'style': 0.35, 'use_speaker_boost': True}, f'vo/aud/{i:02d}A.mp3')
    b = tts(who, PLAIN[i], 'eleven_v3', {'stability': 0.5}, f'vo/aud/{i:02d}B.mp3')
    c = voices_pick_cache.PICKED[i]
    segs += [(i, 'A', a), (i, 'B', b), (i, 'C', c)]
F = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf', 64); f2 = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf', 44)
os.makedirs('aud_tmp', exist_ok=True); parts = []
for n, (i, tk, p) in enumerate(segs):
    img = Image.new('RGB', (720, 1280), (40, 22, 70)); d = ImageDraw.Draw(img)
    d.text((360, 470), f'LINE {i+1}  TAKE {tk}', font=F, fill=(255, 210, 90), anchor='mm')
    words, cur_l, y = m.CAPTIONS.get(i, PLAIN[i]).split(), '', 600
    lines = []
    for w in words:
        if d.textlength(cur_l + ' ' + w, font=f2) > 620 and cur_l: lines.append(cur_l); cur_l = w
        else: cur_l = (cur_l + ' ' + w).strip()
    for ln in lines + [cur_l]: d.text((360, y), ln, font=f2, fill=(255, 255, 255), anchor='mm'); y += 58
    img.save(f'aud_tmp/{n:03d}.png')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-loop', '1', '-i', f'aud_tmp/{n:03d}.png', '-i', p, '-filter_complex',
                    '[1:a]aresample=44100,aformat=channel_layouts=stereo,loudnorm=I=-16,adelay=300|300,apad=pad_dur=0.6[a]',
                    '-map', '0:v', '-map', '[a]', '-shortest', '-r', '24', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-c:a', 'aac',
                    f'aud_tmp/{n:03d}.mp4'], check=True)
    parts.append(f'aud_tmp/{n:03d}.mp4')
open('aud_tmp/list.txt', 'w').write(''.join(f"file '{os.path.basename(p)}'\n" for p in parts))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', 'aud_tmp/list.txt', '-c', 'copy', 'voice_audition.mp4'], check=True)
print('wrote voice_audition.mp4')
