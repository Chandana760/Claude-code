"""Audition 6: reference reading, then the new line with the reference's delivery carried onto the script's words."""
import os, subprocess, importlib.util
from PIL import Image, ImageDraw, ImageFont
sp = importlib.util.spec_from_file_location('ep', 'script.py'); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
REF = {0: (0.40, 2.05), 1: (2.48, 3.80), 2: (4.24, 7.80), 3: (8.40, 9.10), 7: (29.24, 32.62), 8: (24.84, 26.40), 9: (33.0, 35.36)}
F = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf', 60); f2 = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf', 44)
os.makedirs('aud_tmp6', exist_ok=True); parts = []; n = 0
V = {'07d': 'vo/sp/07d.mp3', '07e': 'vo/sp/07e.mp3', '07f': 'vo/sp/07f.mp3', '09d': 'vo/sp/09d.mp3', '09e': 'vo/sp/09e_r1.mp3', '09f': 'vo/sp/09f.mp3', 'C8a': 'vo/aud3/C8a.mp3', 'C8b': 'vo/aud3/C8b.mp3', 'C8c': 'vo/aud3/C8c.mp3'}
SEQ = {7: ['07d', '07e', '07f'], 8: ['C8a', 'C8b', 'C8c'], 9: ['09d', '09e', '09f']}
STY = {'C8a': 'plain', 'C8b': 'dry', 'C8c': 'modest, a little smug'}
for i, ks in SEQ.items():
    items = ([('REFERENCE', 'ref.mp3', REF[i])] if i != 8 else []) + [(f'TAKE {n + 1}', V[k], None) for n, k in enumerate(ks)]
    for lab, p, span in items:
        img = Image.new('RGB', (720, 1280), (70, 30, 30) if span else (30, 60, 40)); d = ImageDraw.Draw(img)
        d.text((360, 470), f'LINE {i+1}  {lab}', font=F, fill=(255, 210, 90), anchor='mm')
        cap = m.CAPTIONS[i] + ('' if span or i != 8 else '  (' + STY[ks[int(lab[-1]) - 1]] + ')')
        words, cur_l, y, lines = cap.split(), '', 600, []
        for w in words:
            if d.textlength(cur_l + ' ' + w, font=f2) > 620 and cur_l: lines.append(cur_l); cur_l = w
            else: cur_l = (cur_l + ' ' + w).strip()
        for ln in lines + [cur_l]: d.text((360, y), ln, font=f2, fill=(255, 255, 255), anchor='mm'); y += 58
        img.save(f'aud_tmp6/{n:03d}.png')
        cut = ['-ss', str(span[0]), '-to', str(span[1])] if span else []
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-loop', '1', '-i', f'aud_tmp6/{n:03d}.png'] + cut + ['-i', p, '-filter_complex',
                        '[1:a]aresample=44100,aformat=channel_layouts=stereo,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,loudnorm=I=-16,adelay=300|300,apad=pad_dur=0.7[a]',
                        '-map', '0:v', '-map', '[a]', '-shortest', '-r', '24', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-c:a', 'aac',
                        f'aud_tmp6/{n:03d}.mp4'], check=True)
        parts.append(f'{n:03d}.mp4'); n += 1
open('aud_tmp6/list.txt', 'w').write(''.join(f"file '{p}'\n" for p in parts))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', 'aud_tmp6/list.txt', '-c', 'copy', 'voice_audition6.mp4'], check=True)
print('wrote voice_audition6.mp4')
