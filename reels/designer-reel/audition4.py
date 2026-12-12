"""Audition 4: reference reading, then the new line with the reference's delivery carried onto the script's words."""
import os, subprocess, importlib.util
from PIL import Image, ImageDraw, ImageFont
sp = importlib.util.spec_from_file_location('ep', 'script.py'); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
REF = {0: (0.40, 2.05), 1: (2.48, 3.80), 2: (4.24, 7.80), 3: (8.40, 9.10), 7: (29.24, 32.62), 8: (24.84, 26.40), 9: (33.0, 35.36)}
F = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf', 60); f2 = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf', 44)
os.makedirs('aud_tmp4', exist_ok=True); parts = []; n = 0
SEQ = {0: [('NEW', 'vo/sp/00.mp3')], 1: [('NEW', 'vo/sp/01.mp3')], 2: [('NEW', 'vo/sp/02.mp3')], 7: [('NEW', 'vo/sp/07.mp3')],
       8: [('OPTION A', 'vo/sp/08.mp3'), ('OPTION B', 'vo/sp/18.mp3')], 9: [('NEW', 'vo/sp/09.mp3')]}
REF[8] = (2.48, 3.80)
REF8B = (8.40, 9.10)
for i, takes in SEQ.items():
    items = [('REFERENCE', 'ref.mp3', REF[i])] + [(lab, p, None) for lab, p in takes]
    if i == 8: items = [('STYLE A', 'ref.mp3', REF[8]), ('OPTION A', 'vo/sp/08.mp3', None), ('STYLE B', 'ref.mp3', REF8B), ('OPTION B', 'vo/sp/18.mp3', None)]
    for lab, p, span in items:
        img = Image.new('RGB', (720, 1280), (70, 30, 30) if span else (30, 60, 40)); d = ImageDraw.Draw(img)
        d.text((360, 470), f'LINE {i+1}  {lab}', font=F, fill=(255, 210, 90), anchor='mm')
        cap = m.CAPTIONS[i] if not (span and i == 8) else ("That's Hamza's job. (style)" if lab == 'STYLE A' else 'Give me a minute. (style)')
        words, cur_l, y, lines = cap.split(), '', 600, []
        for w in words:
            if d.textlength(cur_l + ' ' + w, font=f2) > 620 and cur_l: lines.append(cur_l); cur_l = w
            else: cur_l = (cur_l + ' ' + w).strip()
        for ln in lines + [cur_l]: d.text((360, y), ln, font=f2, fill=(255, 255, 255), anchor='mm'); y += 58
        img.save(f'aud_tmp4/{n:03d}.png')
        cut = ['-ss', str(span[0]), '-to', str(span[1])] if span else []
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-loop', '1', '-i', f'aud_tmp4/{n:03d}.png'] + cut + ['-i', p, '-filter_complex',
                        '[1:a]aresample=44100,aformat=channel_layouts=stereo,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,loudnorm=I=-16,adelay=300|300,apad=pad_dur=0.7[a]',
                        '-map', '0:v', '-map', '[a]', '-shortest', '-r', '24', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-c:a', 'aac',
                        f'aud_tmp4/{n:03d}.mp4'], check=True)
        parts.append(f'{n:03d}.mp4'); n += 1
open('aud_tmp4/list.txt', 'w').write(''.join(f"file '{p}'\n" for p in parts))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', 'aud_tmp4/list.txt', '-c', 'copy', 'voice_audition4.mp4'], check=True)
print('wrote voice_audition4.mp4')
