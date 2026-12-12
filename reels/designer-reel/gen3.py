"""Fresh base readings (eleven_v3), cached in vo/aud3/."""
import json, os, urllib.request
VOICES = {'M': 'dzZghL9aPTcCifX82myZ', 'C': 'K6tqiJ0lVwyTVpsyAgQq'}
G = {
    'M9a': ('M', "[reading a message, a little deflated] He says... move the logo three pixels to the left.", 0.5, 7),
    'M9b': ('M', "[dry, unimpressed, reading his feedback] He says... move the logo three pixels to the left.", 0.5, 19),
    'M7a': ('M', "[amused, reading her phone] He replied. He's asking who made this.", 0.5, 7),
    'M7b': ('M', "[reading a message, curious] He replied. He's asking who made this.", 0.5, 19),
    'M9c': ('M', "[reading his message out loud, flat] He says... move the logo three pixels to the left.", 0.5, 43),
    'M9d': ('M', "[reading feedback aloud, a little unimpressed] He says... move the logo three pixels to the left.", 0.5, 57),
    'M7c': ('M', "[reading her phone, amused] He replied... He's asking who made this.", 0.5, 61),
    'M7d': ('M', "[reading a message, intrigued] He replied... He's asking who made this!", 0.5, 73),
    'C8a': ('C', "Tell him it was a team effort.", 0.5, 7),
    'C8b': ('C', "[dryly] Tell him it was a team effort.", 0.5, 19),
    'C8c': ('C', "[modest, a little smug] Tell him it was a team effort.", 0.5, 31),
}
def gen(k):
    who, text, stab, seed = G[k]; path = f'vo/aud3/{k}.mp3'
    if os.path.exists(path): return path
    body = json.dumps({'text': text, 'model_id': 'eleven_v3', 'seed': seed, 'voice_settings': {'stability': stab}}).encode()
    r = urllib.request.Request(f'https://api.elevenlabs.io/v1/text-to-speech/{VOICES[who]}?output_format=mp3_44100_128', data=body,
                               headers={'xi-api-key': 'proxy-injected', 'Content-Type': 'application/json'})
    open(path, 'wb').write(urllib.request.urlopen(r).read()); return path
if __name__ == '__main__':
    from prosody_transfer import words_of
    for k in G: p = gen(k); print(k, [w['text'] for w in words_of(p)])
