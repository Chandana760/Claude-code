"""Caption pills + frames (rendered on twos) + voices/music -> 1080x1920 phone-ready MP4.

Usage: python3 make_reel.py [frames_dir] [out.mp4] [episode_dir]
Reads ../first-reel/lines.json (caption text + timing) and ../first-reel/mix.wav (voices + music).
"""
import re
import glob
import json
import os
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
EP_DIR = os.path.abspath(sys.argv[3]) if len(sys.argv) > 3 else os.path.normpath(os.path.join(HERE, "..", "first-reel"))
FRAMES = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "frames")
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "first-reel-lowpoly.mp4")
W, H = 1080, 1920
CAP_Y = int(os.environ.get("CAP_Y", "310"))
CAP_FILL = tuple(int(v) for v in os.environ.get("CAP_FILL", "30,24,44,200").split(","))
CAP_R = int(os.environ.get("CAP_R", "20"))
FONT = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Bold.otf", int(os.environ.get("CAP_SIZE", "44")))

lines = json.load(open(os.path.join(EP_DIR, "lines.json")))["lines"]
cap_dir = os.path.join(EP_DIR, "captions")
os.makedirs(cap_dir, exist_ok=True)


def wrap(d, text, maxw):
    words, out, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=FONT) > maxw and cur:
            out.append(cur)
            cur = w
        else:
            cur = t
    out = out + [cur]
    ws = text.split()
    if len(out) >= 2 and len(ws) > 1:                        # balance into two lines when they fit (no lone word, no extra page)
        two = min(([" ".join(ws[:k]), " ".join(ws[k:])] for k in range(1, len(ws))),
                  key=lambda r: max(d.textlength(x, font=FONT) for x in r))
        if len(out) == 2 or max(d.textlength(x, font=FONT) for x in two) <= maxw * 1.12:
            out = two
    return out


caps = []
LH = int(os.environ.get("CAP_LH", "56"))
MAXW = int(os.environ.get("CAP_W", "820"))
# CAP_SIDE="line:x_left,...": that line's caption sits centred in [x_left, W - 24] (negative x: in [24, -x]) instead of the
# frame centre - e.g. close-ups where the board fills the left of the frame (captions never on the board)
SIDE = {int(a): int(b) for a, b in (p.split(":") for p in os.environ.get("CAP_SIDE", "").split(",") if p)}
# CAP_YS="line:y,...": that line's caption top at y instead of CAP_Y (e.g. a close-up with less headroom)
YS = {int(a): int(b) for a, b in (p.split(":") for p in os.environ.get("CAP_YS", "").split(",") if p)}
# CAP_MAXLINES=1: one line on screen at a time (a slim caption band); CAP_WORDSYNC=1: each page appears on its
# first spoken word (lines.json "words") instead of a share of the line by characters. Defaults keep old reels as they were.
MAXL = int(os.environ.get("CAP_MAXLINES", "2"))
WSYNC = os.environ.get("CAP_WORDSYNC", "0") == "1"
k = 0
for i, l in enumerate(lines):
    probe = ImageDraw.Draw(Image.new("RGBA", (8, 8)))
    xl = SIDE.get(i)
    lo, hi = (24, -xl) if xl is not None and xl < 0 else (xl, W - 24)   # negative: left area [24, -x]
    cx = W / 2 if xl is None else (lo + hi) / 2
    if xl is None:
        rows = wrap(probe, l["text"], MAXW)
        if MAXL == 1:                                             # one line per page: fewest rows, widths balanced
            ws = l["text"].split(); tl = lambda a, b: probe.textlength(" ".join(ws[a:b]), font=FONT)
            for n in range(len(rows), len(ws) + 1):
                best = {0: (0, [])}                               # best[j]: (max width, cuts) covering ws[:j]
                for r in range(n):
                    nb = {}
                    for j, (mw, cuts) in best.items():
                        for e in range(j + 1, len(ws) + 1):
                            w_ = max(mw, tl(j, e))
                            if w_ <= MAXW and (e not in nb or w_ < nb[e][0]): nb[e] = (w_, cuts + [e])
                    best = nb
                if len(ws) in best:
                    cuts = [0] + best[len(ws)][1]; rows = [" ".join(ws[a:b]) for a, b in zip(cuts, cuts[1:])]; break
        pages = [rows[j:j + MAXL] for j in range(0, len(rows), MAXL)]   # never more than two lines on screen (reference)
        if len(pages) > 1 and MAXL > 1:                           # too long for one page: page at sentence ends instead,
            sp = []                                               # so no page breaks mid-sentence ("...with the / campaign goals.")
            for sent in re.split(r"(?<=[!?.])\s+", l["text"].strip()):
                sr = wrap(probe, sent, MAXW); sp += [sr[j:j + MAXL] for j in range(0, len(sr), MAXL)]
            pages = sp
    else:                                                         # narrow side caption: page at sentence ends
        pages = []
        for sent in re.split(r"(?<=[!?.])\s+", l["text"].strip()):
            rows = wrap(probe, sent, min(MAXW, hi - lo - 64))
            pages += [rows[j:j + 2] for j in range(0, len(rows), 2)]
    start = l["t"] - 0.05
    end = l["t"] + l["d"] + 0.2
    if i + 1 < len(lines):                                   # one caption at a time: never overlaps the next line's
        end = min(end, lines[i + 1]["t"] - 0.07)
    total_chars = sum(len(" ".join(pg)) for pg in pages)
    t0 = start
    wt = [l["t"] + w["s"] for w in l.get("words", [])] if WSYNC else []
    pstart, wi = [], 0
    for pg in pages:
        pstart.append(wt[min(wi, len(wt) - 1)] - 0.08 if wt else None); wi += len(" ".join(pg).split())
    for pi, pg in enumerate(pages):
        img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        tw = max(d.textlength(r, font=FONT) for r in pg)
        pw, ph = tw + 64, LH * len(pg) + 28
        # Instagram-safe: below the Reels header, above the set (board / characters start lower)
        x0, y0 = cx - pw / 2, YS.get(i, CAP_Y)
        if os.environ.get("CAP_SHADOW", "0") == "1":             # reference style: white bold text, soft shadow, no box
            from PIL import ImageFilter
            sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(sh)
            for r_i, r in enumerate(pg):
                sd.text((cx, y0 + 16 + LH * r_i + LH / 2), r, font=FONT, fill=(0, 0, 0, 210), anchor="mm",
                        stroke_width=3, stroke_fill=(0, 0, 0, 210))
            img = Image.alpha_composite(img, sh.filter(ImageFilter.GaussianBlur(6))); d = ImageDraw.Draw(img)
        else:
            d.rounded_rectangle((x0, y0, x0 + pw, y0 + ph), radius=CAP_R, fill=CAP_FILL)
        for r_i, r in enumerate(pg):
            d.text((cx, y0 + 14 + LH * r_i + LH / 2), r, font=FONT, fill="white", anchor="mm")
        path = os.path.join(cap_dir, f"{k:02d}.png"); k += 1
        img.save(path)
        t1 = end if pi == len(pages) - 1 else t0 + (end - start) * len(" ".join(pg)) / total_chars
        if WSYNC and pi < len(pages) - 1:
            t1 = pstart[pi + 1]
        caps.append((path, t0, t1 if pi == len(pages) - 1 else t1 - 0.04))
        t0 = t1

seq = tempfile.mkdtemp()
frames = sorted(glob.glob(os.path.join(FRAMES, "f*.jpg")))
for i, f in enumerate(frames):
    os.symlink(os.path.abspath(f), f"{seq}/{i:05d}.jpg")

nums = [int(os.path.basename(f)[1:6]) for f in frames]
step = (nums[1] - nums[0]) if len(nums) > 1 else 2          # rendered on ones (1) or twos (2)
cmd = ["ffmpeg", "-v", "error", "-y", "-framerate", str(24 // step), "-i", f"{seq}/%05d.jpg"]
total = max(b for _, _, b in caps) + 2
for p, _, _ in caps:
    cmd += ["-loop", "1", "-framerate", "24", "-t", f"{total:.2f}", "-i", p]
cmd += ["-i", os.path.join(EP_DIR, "mix.wav")]
chain = [f"[0:v]fps=24,scale={W}:{H}:flags=lanczos[v0]"]
last = "[v0]"
FADE = 0.16                                                  # captions ease in and out (reference)
for k, (_, a, b) in enumerate(caps):
    chain.append(f"[{k + 1}:v]format=rgba,fade=t=in:st={a:.2f}:d={FADE}:alpha=1,"
                 f"fade=t=out:st={b - FADE:.2f}:d={FADE}:alpha=1[c{k + 1}]")
    chain.append(f"{last}[c{k + 1}]overlay=0:0:enable='between(t,{a:.2f},{b:.2f})'[v{k + 1}]")
    last = f"[v{k + 1}]"
cmd += ["-filter_complex", ";".join(chain), "-map", last, "-map", f"{len(caps) + 1}:a",
        "-c:v", "libx264", "-profile:v", "high", "-crf", "19", "-preset", "medium", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-movflags", "+faststart", "-shortest", OUT]
subprocess.run(cmd, check=True)
print(f"wrote {OUT} from {len(frames)} frames")
