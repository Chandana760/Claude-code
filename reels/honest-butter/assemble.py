"""Assembles the 9:16 reel from production.json + audio/.

For each shot it uses, in order: clips/SXX.mp4, stills/SXX.png|jpg, or a
placeholder storyboard card. Cuts and captions are timed to the narration's
word timestamps (audio/words.json). Output: out/honest-butter.mp4
"""
import json, pathlib, subprocess, textwrap, shutil
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = pathlib.Path(__file__).parent
W, H, FPS = 1080, 1920, 24
TMP = HERE / "out" / "tmp"
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
YELLOW, OUTLINE = (255, 214, 10), (58, 30, 12)
PALETTE = {"BAKERY": (138, 168, 140), "LANE": (214, 170, 110), "SQUARE": (150, 185, 205),
           "COURTROOM": (92, 112, 140), "FARMHOUSE": (196, 150, 100)}

def run(cmd):
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)

def shot_times(shots, words, audio_len):
    i, starts = 0, []
    for s in shots:
        n = len(s["vo"].split())
        starts.append(words[i][1] if n else None)
        s["_words"] = words[i:i + n]
        i += n
    starts[0] = 0.0
    times = []
    for k, s in enumerate(shots):
        end = starts[k + 1] if k + 1 < len(shots) else audio_len + s.get("hold", 0.8)
        times.append((starts[k], end))
    return times

def placeholder(shot, path):
    img = Image.new("RGB", (W, H), PALETTE.get(shot["set"], (120, 120, 120)))
    d = ImageDraw.Draw(img)
    big, small = ImageFont.truetype(FONT, 90), ImageFont.truetype(FONT, 46)
    d.text((80, 260), shot["id"], font=big, fill=(255, 255, 255))
    d.text((80, 380), f'{shot["shot"]} · {shot["set"].lower()} · {shot["source"]}', font=small, fill=(240, 240, 230))
    y = 520
    for line in textwrap.wrap(shot["visual"], 30):
        d.text((80, y), line, font=small, fill=(255, 255, 255)); y += 62
    img.save(path)

def caption_cards(shot):
    """Split a shot's words into 2-4 word cards, breaking after punctuation."""
    cards, cur = [], []
    for w in shot["_words"]:
        cur.append(w)
        if len(cur) >= 4 or (len(cur) >= 2 and w[0][-1] in ".,?!\"") :
            cards.append(cur); cur = []
    if cur:
        if cards and len(cur) == 1 and len(cards[-1]) < 4: cards[-1] += cur
        else: cards.append(cur)
    return cards

def caption_png(text, path):
    words = text.split()
    mid = (len(words) + 1) // 2 if len(words) > 2 else len(words)
    lines = [" ".join(words[:mid]), " ".join(words[mid:])] if len(words) > 2 else [text]
    font = ImageFont.truetype(FONT, 78)
    img = Image.new("RGBA", (W, 300), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    y = 20
    for ln in lines:
        if not ln: continue
        tw = d.textlength(ln, font=font)
        d.text(((W - tw) / 2, y), ln, font=font, fill=YELLOW, stroke_width=7, stroke_fill=OUTLINE)
        y += 92
    shadow = img.filter(ImageFilter.GaussianBlur(6))
    out = Image.new("RGBA", img.size, (0, 0, 0, 0))
    out.alpha_composite(Image.eval(shadow, lambda v: v // 2)); out.alpha_composite(img)
    out.save(path)

def zoom_expr(move, frames):
    p = f"(on/{max(frames - 1, 1)})"
    if move == "push_in":  return f"1+0.12*{p}", "iw/2-(iw/zoom/2)", "ih/2-(ih/zoom/2)"
    if move == "pull_out": return f"1.12-0.12*{p}", "iw/2-(iw/zoom/2)", "ih/2-(ih/zoom/2)"
    if move == "pan_left": return "1.12", f"(iw-iw/zoom)*(1-{p})", "ih/2-(ih/zoom/2)"
    if move == "pan_right": return "1.12", f"(iw-iw/zoom)*{p}", "ih/2-(ih/zoom/2)"
    if move == "tilt_up":  return "1.12", "iw/2-(iw/zoom/2)", f"(ih-ih/zoom)*(1-{p})"
    return "1.0", "0", "0"

def render_shot(shot, dur, out):
    frames = max(int(round(dur * FPS)), 1)
    clip = HERE / "clips" / f'{shot["id"]}.mp4'
    still = next((p for p in [HERE / "stills" / f'{shot["id"]}.{e}' for e in ("png", "jpg", "jpeg", "webp")] if p.exists()), None)
    if clip.exists():
        run(["ffmpeg", "-y", "-stream_loop", "-1", "-ss", str(shot.get("clip_start", 0)), "-i", str(clip), "-frames:v", str(frames),
             "-vf", f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},setsar=1",
             "-an", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "veryfast", str(out)])
        return
    if still is None:
        still = TMP / f'{shot["id"]}_ph.png'; placeholder(shot, still)
    move = shot.get("still_move") or "push_in"
    z, x, y = zoom_expr(move, frames)
    run(["ffmpeg", "-y", "-loop", "1", "-i", str(still), "-frames:v", str(frames),
         "-vf", f"scale={W*2}:{H*2}:force_original_aspect_ratio=increase,crop={W*2}:{H*2},"
                f"zoompan=z='{z}':x='{x}':y='{y}':d={frames}:s={W}x{H}:fps={FPS},setsar=1",
         "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "veryfast", str(out)])

def main():
    prod = json.loads((HERE / "production.json").read_text())
    words = json.loads((HERE / "audio" / "words.json").read_text())
    voice = HERE / "audio" / "voice.mp3"
    alen = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(voice)]))
    shutil.rmtree(TMP, ignore_errors=True); TMP.mkdir(parents=True)
    shots = prod["shots"]
    times = shot_times(shots, words, alen)

    # 1. shot segments, timed so cumulative frames track the voice
    seglist, frames_done = [], 0
    for s, (a, b) in zip(shots, times):
        target = int(round(b * FPS)) - frames_done
        seg = TMP / f'{s["id"]}.mp4'
        render_shot(s, target / FPS, seg)
        frames_done += target
        seglist.append(f"file '{seg}'")
    (TMP / "list.txt").write_text("\n".join(seglist))
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(TMP / "list.txt"), "-c", "copy", str(TMP / "video.mp4")])

    # 2. captions
    cards = []
    for s in shots:
        for c in caption_cards(s):
            cards.append((c[0][1], " ".join(w[0] for w in c)))
    total = frames_done / FPS
    inputs, filt, last = [], [], "0:v"
    for k, (t0, text) in enumerate(cards):
        t1 = cards[k + 1][0] if k + 1 < len(cards) else min(alen + 0.3, total)
        p = TMP / f"cap{k:03d}.png"; caption_png(text, p)
        inputs += ["-i", str(p)]
        filt.append(f"[{last}][{k+1}:v]overlay=0:{int(H*0.70)}:enable='between(t,{t0:.3f},{t1:.3f})'[v{k}]")
        last = f"v{k}"
    n = len(cards)
    music = HERE / "audio" / "music.mp3"
    filt.append(f"[{n+1}:a]volume=1.0[vo];[{n+2}:a]volume=0.16,afade=t=out:st={total-2:.2f}:d=2[mu];"
                f"[vo][mu]amix=inputs=2:duration=longest:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,atrim=0:{total:.3f}[a]")
    (TMP / "filter.txt").write_text(";".join(filt))
    out = HERE / "out" / "honest-butter.mp4"
    run(["ffmpeg", "-y", "-i", str(TMP / "video.mp4"), *inputs, "-i", str(voice), "-i", str(music),
         "-filter_complex_script", str(TMP / "filter.txt"), "-map", f"[{last}]", "-map", "[a]",
         "-c:v", "libx264", "-crf", "19", "-preset", "medium", "-pix_fmt", "yuv420p",
         "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", str(out)])
    print(f"wrote {out} ({total:.1f}s, {len(shots)} shots, {n} caption cards)")

if __name__ == "__main__":
    main()
