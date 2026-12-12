"""Second audition for the lines not yet approved: natural model with dialogue context (previous/next line),
several seeds and speeds per line, each generated once and cached in vo/aud2/."""
import json, os, urllib.request, importlib.util
sp = importlib.util.spec_from_file_location('ep', 'script.py'); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
VOICES = {'M': 'dzZghL9aPTcCifX82myZ', 'C': 'K6tqiJ0lVwyTVpsyAgQq'}
CTX = [c for c in m.CAPTIONS.values()]
TEXT = {0: "Claude… can you design an ad?", 1: "That's Alex's job.",
        2: "Alex is on leave until Monday. The campaign launches tomorrow!", 3: "Give me a minute.",
        7: "He replied! He's asking who made this.", 8: "Tell him it was a team effort.",
        9: "He says… “Move the logo three pixels to the left.”"}
# per take: (stability, style, speed, seed)
VAR = [(0.30, 0.55, 1.0, 11), (0.30, 0.55, 1.08, 23), (0.40, 0.40, 1.04, 37), (0.25, 0.70, 1.06, 51)]
def gen(i, k):
    path = f'vo/aud2/{i:02d}_{k}.mp3'
    if os.path.exists(path): return path
    st, sty, spd, seed = VAR[k]
    body = {'text': TEXT[i], 'model_id': 'eleven_multilingual_v2', 'seed': seed,
            'voice_settings': {'stability': st, 'similarity_boost': 0.8, 'style': sty, 'use_speaker_boost': True, 'speed': spd}}
    if i > 0: body['previous_text'] = CTX[i - 1]
    if i + 1 < len(CTX): body['next_text'] = CTX[i + 1]
    r = urllib.request.Request(f'https://api.elevenlabs.io/v1/text-to-speech/{VOICES[m.SCRIPT[i][0]]}?output_format=mp3_44100_128',
                               data=json.dumps(body).encode(), headers={'xi-api-key': 'proxy-injected', 'Content-Type': 'application/json'})
    open(path, 'wb').write(urllib.request.urlopen(r).read()); print('generated', path); return path
if __name__ == '__main__':
    for i in TEXT:
        for k in range(len(VAR)): gen(i, k)

# ---- audition video: the reference reading first, then the two closest new takes, so they can be compared by ear
REF = {0: (0.40, 2.05), 1: (2.48, 3.80), 2: (4.24, 7.80), 3: (8.40, 9.10), 7: (29.24, 32.62), 9: (33.0, 35.36)}
SHOW = {0: (3, 1), 1: (3, 2), 2: (2, 0), 3: (0, 2), 7: (3, 2), 8: (3, 0), 9: (3, 1)}   # closest to the reference by length and pitch movement
def build():
    import subprocess
    from PIL import Image, ImageDraw, ImageFont
    F = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf', 60); f2 = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf', 44)
    os.makedirs('aud_tmp2', exist_ok=True); parts = []; n = 0
    for i, (k1, k2) in SHOW.items():
        items = ([('REFERENCE', 'ref.mp3', REF[i])] if i in REF else []) + [('TAKE 1', gen(i, k1), None), ('TAKE 2', gen(i, k2), None)]
        for lab, p, span in items:
            img = Image.new('RGB', (720, 1280), (70, 30, 30) if span else (40, 22, 70)); d = ImageDraw.Draw(img)
            d.text((360, 470), f'LINE {i+1}  {lab}', font=F, fill=(255, 210, 90), anchor='mm')
            words, cur_l, y, lines = m.CAPTIONS[i].split(), '', 600, []
            for w in words:
                if d.textlength(cur_l + ' ' + w, font=f2) > 620 and cur_l: lines.append(cur_l); cur_l = w
                else: cur_l = (cur_l + ' ' + w).strip()
            for ln in lines + [cur_l]: d.text((360, y), ln, font=f2, fill=(255, 255, 255), anchor='mm'); y += 58
            img.save(f'aud_tmp2/{n:03d}.png')
            cut = ['-ss', str(span[0]), '-to', str(span[1])] if span else []
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-loop', '1', '-i', f'aud_tmp2/{n:03d}.png'] + cut + ['-i', p, '-filter_complex',
                            '[1:a]aresample=44100,aformat=channel_layouts=stereo,loudnorm=I=-16,adelay=300|300,apad=pad_dur=0.6[a]',
                            '-map', '0:v', '-map', '[a]', '-shortest', '-r', '24', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-c:a', 'aac',
                            f'aud_tmp2/{n:03d}.mp4'], check=True)
            parts.append(f'{n:03d}.mp4'); n += 1
    open('aud_tmp2/list.txt', 'w').write(''.join(f"file '{p}'\n" for p in parts))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', 'aud_tmp2/list.txt', '-c', 'copy', 'voice_audition2.mp4'], check=True)
    print('wrote voice_audition2.mp4')
if __name__ == '__main__':
    build()
