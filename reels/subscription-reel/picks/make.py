import json, subprocess, urllib.request, numpy as np
V = {'M': 'dzZghL9aPTcCifX82myZ', 'C': 'K6tqiJ0lVwyTVpsyAgQq'}
LINES = {
 'line01_maya': ('M', [
   "[worried, anxious, rushed] Claude... my free trial charges me at midnight. [panicking] How do I cancel?!",
   "[panicked, worried, voice shaking] Claude! My free trial charges me at midnight! [desperate] How do I cancel?",
   "[stressed, frantic, talking fast] Claude, my free trial charges me at midnight. How do I cancel?! [worried]",
   "[nervous, worried, then panicking] Claude? My free trial... charges me at midnight. How do I cancel?!"]),
 'line12_maya': ('M', [
   "[tempted, hopeful] Fifty percent off, though?",
   "[sheepish, tempted, quick] Fifty percent off, though?",
   "[hesitates, tempted] ...Fifty percent off, though?",
   "[hopeful, slightly embarrassed, rising] Fifty percent off... though?"]),
 'line16_claude': ('C', [
   "[sulky, quietly] ...I was close.",
   "[disappointed, mumbles] I was close.",
   "[defensive, small voice] ...I was close.",
   "[deadpan, under his breath] I was close."]),
}
SR = 44100
for name, (who, texts) in LINES.items():
    parts = []
    for k, t in enumerate(texts):
        p = f'picks/{name}_{k + 1}.mp3'
        body = json.dumps({'text': t, 'model_id': 'eleven_v3', 'voice_settings': {'stability': 0.5}}).encode()
        r = urllib.request.Request(f'https://api.elevenlabs.io/v1/text-to-speech/{V[who]}?output_format=mp3_44100_128', data=body,
                                   headers={'xi-api-key': 'x', 'Content-Type': 'application/json'})
        open(p, 'wb').write(urllib.request.urlopen(r).read())
        a = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True).stdout, np.float32)
        parts.append((k + 1, a))
    out = []; t0 = 0.0; marks = []
    for k, a in parts:
        marks.append((k, round(t0, 1))); out += [a, np.zeros(int(1.5 * SR), np.float32)]; t0 += len(a) / SR + 1.5
    mix = np.concatenate(out)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-b:a', '160k', f'picks/{name}_choices.mp3'], input=mix.tobytes())
    print(name, marks)
