"""Cut an ad from a recorded game clip (tools/ad_clips.gd frames): frame-0 tagline, one-line caption
boxes at the top between the game's buttons, the standard end card (from the Bach to back master),
music, then a 4:5 feed cut with blurred sides.
Usage: python3 build2.py <spec.json>"""
import json, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

spec = json.load(open(sys.argv[1]))
W, H = 1080, 1920
FONT = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
FONT_BIG = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
END_SRC = "/home/claude/ads/src/video4-bach-onlyblocks.mp4"
CARD_START, CARD_LEN, XF = 12.05, 14.333 - 12.05, 0.4
out_dir = spec["out"]
work = out_dir + "/work-" + spec["name"]
os.makedirs(work, exist_ok=True)


def cap_png(text, path, size):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    fs = size
    f = ImageFont.truetype(FONT, fs)
    while d.textlength(text, font=f) > 640 and fs > 30:
        fs -= 2
        f = ImageFont.truetype(FONT, fs)
    x0, y0, x1, y1 = d.textbbox((0, 0), text, font=f)
    w, h = x1 - x0, int(fs * 1.45)
    padx = int(fs * 0.45)
    top = spec.get("cap_y", 44)
    bx = (W - w) // 2 - padx
    d.rounded_rectangle((bx, top, bx + w + 2 * padx, top + h), radius=int(fs * 0.3), fill=(246, 246, 240, 255))
    d.text(((W - w) // 2 - x0, top + (h - (y1 - y0)) // 2 - y0), text, font=f, fill=(12, 12, 12, 255))
    im.save(path)


def tag_png(path):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 150))
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype(FONT_BIG, 128)
    lh = int(128 * 1.15)
    y = spec.get("tag_mid", 980) - lh * 3 // 2
    for t in ["NO ADS.", "ONLY BLOCKS.", "FREE."]:
        x0, y0, x1, y1 = d.textbbox((0, 0), t, font=f)
        x = (W - (x1 - x0)) // 2 - x0
        d.text((x + 5, y + 6), t, font=f, fill=(0, 0, 0, 200))
        d.text((x, y), t, font=f, fill=(255, 255, 255, 255))
        y += lh
    im.save(path)


game_end = spec["game_end"]
tag_end = spec.get("tag_end", 1.6)
tag_png(work + "/tag.png")
inputs = ["-framerate", "30", "-start_number", str(spec.get("start_frame", 0)), "-i", spec["frames"] + "/f%04d.png"]
inputs += ["-loop", "1", "-framerate", "30", "-i", work + "/tag.png"]
fc = [f"[0:v]trim=0:{game_end},setpts=PTS-STARTPTS,format=rgba[g0]",
      f"[1:v]trim=0:{tag_end},setpts=PTS-STARTPTS,fade=t=out:st={tag_end - 0.15}:d=0.15:alpha=1[tg]",
      "[g0][tg]overlay=0:0:eof_action=pass[g1]"]
last, n_in = "g1", 2
for k, c in enumerate(spec["captions"]):
    p = f"{work}/cap{k}.png"
    cap_png(c["text"], p, c.get("size", 54))
    inputs += ["-i", p]
    fc.append(f"[{last}][{n_in}:v]overlay=0:0:enable='between(t,{c['from']},{min(c['to'], game_end)})'[o{k}]")
    last, n_in = f"o{k}", n_in + 1
inputs += ["-ss", str(CARD_START), "-i", END_SRC]
card_i = n_in
n_in += 1
fc.append(f"[{card_i}:v]setpts=PTS-STARTPTS,fps=30,format=yuv420p[cb]")
fc.append(f"[{last}]fps=30,format=yuv420p[ga]")
fc.append(f"[ga][cb]xfade=transition=fade:duration={XF}:offset={game_end - XF}[v]")
total = game_end + CARD_LEN - XF
amix = []
if spec.get("music"):
    inputs += ["-i", spec["music"]]
    m_at = spec.get("music_at", 0.0)
    dur = total - m_at
    fc.append(f"[{n_in}:a]atrim=start={spec.get('music_offset', 0)}:duration={dur},asetpts=PTS-STARTPTS,"
              f"loudnorm=I=-16:TP=-2:LRA=11,volume={spec.get('music_gain', 1.0)},afade=t=in:d={spec.get('music_fade_in', 0.05)},"
              f"afade=t=out:st={dur - 1.5}:d=1.5,adelay={int(m_at * 1000)}:all=1,aresample=44100[mus]")
    amix.append("[mus]")
    n_in += 1
SFX = "/home/claude/daily-blocks/assets/audio/sfx/"
for k, s in enumerate(spec.get("sfx", [])):
    inputs += ["-i", SFX + s["file"]]
    rate = s.get("pitch", 1.0)
    pf = f"asetrate=44100*{rate},aresample=44100," if rate != 1.0 else ""
    fc.append(f"[{n_in}:a]aresample=44100,{pf}volume={s.get('gain', 1.0)},adelay={int(s['t'] * 1000)}:all=1[s{k}]")
    amix.append(f"[s{k}]")
    n_in += 1
fc.append("".join(amix) + f"amix=inputs={len(amix)}:normalize=0,atrim=0:{total},alimiter=limit=0.89,aresample=44100[a]")
out916 = f"{out_dir}/Daily Blocks ad - {spec['title']} - 9x16.mp4"
subprocess.run(["ffmpeg", "-v", "error", "-y"] + inputs + ["-filter_complex", ";".join(fc), "-map", "[v]", "-map", "[a]",
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k",
                "-movflags", "+faststart", "-t", f"{total:.3f}", out916], check=True)
# 4:5 feed: the 9:16 cut scaled into the middle over a blurred, darkened copy of itself.
out45 = f"{out_dir}/Daily Blocks ad - {spec['title']} - 4x5.mp4"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", out916, "-filter_complex",
                "[0:v]split[a][b];[a]scale=270:338,boxblur=12:2,scale=1080:1350,eq=brightness=-0.18[bg];"
                "[b]scale=-2:1350[fg];[bg][fg]overlay=(W-w)/2:0,format=yuv420p[v]",
                "-map", "[v]", "-map", "0:a", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-c:a", "copy",
                "-movflags", "+faststart", out45], check=True)
print(out916)
print(out45)
