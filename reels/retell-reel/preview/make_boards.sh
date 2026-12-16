cd /home/user/Claude-code/reels/retell-reel; S=/tmp/claude-0/-home-user-Claude-code/41d8dec4-f9fb-50bd-ac20-09717ba681f0/scratchpad/va; R=/root/.claude/uploads/41d8dec4-f9fb-50bd-ac20-09717ba681f0/cc75b771-MyAIVoiceAgent.mp4; mkdir -p preview; python3 -W ignore - <<EOF
import json, subprocess, runpy
from PIL import Image, ImageDraw, ImageFont
E=json.load(open('lines.json')); L=E['lines']
fr=[int(x) for x in open('$S/fr.txt').read().strip().split(',')]
RT=[1.5,3.8,8.0,11.5,13.5,15.6,18.5,21.0,25.0,28.5,31.0,33.6,20.0,23.0,35.5,39.0,42.5,46.0]
CAM={'wide':'WIDE: her left of centre, Claude front-left, mug, monitor right (still)',
 'claude':'CLAUDE close-up at desk level, her soft behind (still)',
 'phone':'HER VIEW of the phone: Recents, monitor behind (slow push-in)',
 'maya':'HER close-up, phone at her chest (still)',
 'screen':'MONITOR close-up: Retell agent page, Live (slight push-in)',
 'call':'HER VIEW of the phone: calling Bright Smile Dental (push-in)',
 'screen2':'MONITOR close-up: calendar, new booking Sat 10:00 (slight push-in)',
 'end':'END WIDE: pulls back (reference)'}
F=lambda w,s: ImageFont.truetype(f'/usr/share/fonts/opentype/inter/Inter-{w}.otf',s)
W,H=270,480
def pill(im,text):
    d=ImageDraw.Draw(im); f=F('Bold',13); words=text.split(); lines=[]; cur=''
    for w in words:
        if d.textlength(cur+' '+w,font=f)>200 and cur: lines.append(cur); cur=w
        else: cur=(cur+' '+w).strip()
    lines.append(cur); hh=len(lines)*17+10; ww=max(d.textlength(l,font=f) for l in lines)+20; y=75
    d.rounded_rectangle(((W-ww)/2,y,(W+ww)/2,y+hh),9,fill=(30,28,32,220))
    for k,l in enumerate(lines): d.text((W/2,y+6+k*17),l,font=f,fill='white',anchor='ma')
    return im
cells=[]
for i,l in enumerate(L):
    o=Image.open('$S/t6/f%05d.jpg'%fr[i]).convert('RGB').resize((W,H)); pill(o,l['text'])
    if RT[i] is not None:
        subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-ss',str(RT[i]),'-i','$R','-frames:v','1','-vf','scale=270:480','$S/rr.png'])
        r=Image.open('$S/rr.png').convert('RGB')
    else:
        r=Image.new('RGB',(W,H),(35,30,40)); ImageDraw.Draw(r).text((W/2,H/2),'NEW LINE\n(no reference shot)\ndesigned in the\nreference style →',font=F('Bold',18),fill=(220,210,230),anchor='mm',align='center')
    who={'M':'HER','C':'CLAUDE','A':'AGENT'}[l['who']]
    c=Image.new('RGB',(2*W+10,H+110),(22,18,26)); c.paste(r,(0,0)); c.paste(o,(W+10,0)); d=ImageDraw.Draw(c)
    d.text((6,H+8),f"{i+1:02d}  {who}",font=F('Bold',18),fill='white')
    cam=CAM[l['shot']]
    if i==12: cam='NEW SHOT · MONITOR close-up: calendar, Sat 10:00 slot open (push-in)'
    if i==13: cam='NEW SHOT · HER VIEW of the phone: on the call, thumb on screen (push-in)'
    d.text((6,H+34),cam,font=F('Medium',13),fill=(215,200,230))
    t=l['text']; d.text((6,H+58),t[:78],font=F('Regular',13),fill=(190,185,200)); d.text((6,H+76),t[78:],font=F('Regular',13),fill=(190,185,200))
    cells.append(c)
cw,ch=cells[0].size
for k in range(2):
    part=cells[k*9:(k+1)*9]
    b=Image.new('RGB',(3*cw+40,90+3*(ch+10)),(14,12,18)); d=ImageDraw.Draw(b)
    d.text((16,20),f'RETELL AI REEL: SHOT BOARD {k+1}/2   (reference left · ours right)',font=F('Black',30),fill='white')
    for j,c in enumerate(part): b.paste(c,(10+(j%3)*(cw+10),80+(j//3)*(ch+10)))
    b.save(f'preview/shot_board_{k+1}.jpg',quality=88)
EOF
ls preview