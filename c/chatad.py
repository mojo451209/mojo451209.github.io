"""Two-person chat ad from a recorded game clip (tools/ad_clips.gd frames).

Layout (9:16, 1080x1920): the real game screen scaled into the lower part over a blurred copy of
itself; above it a chat band where the two people talk in bubbles (left = friend, grey; right =
me, blue; small name tag on each). Frame 0: NO ADS. / ONLY BLOCKS. / FREE. Then the chat, the game's
own sounds from events.json, classical music under all of it, and the end card
("No ads. Only blocks." / "Free on iPhone + Web"). A 4:5 feed cut is laid out the same way.

Usage: python3 chatad.py spec.json
spec: name, title, frames, game_start (s into the clip), game_end, music, music_offset, music_gain,
      lines: [{t, who: "friend"|"me", text}], extra_sfx: [{t, file, gain}], overlays: [{kind,...}],
      names: {friend, me}
"""
import json, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

spec = json.load(open(sys.argv[1]))
OUT = spec.get("out", "/home/claude/ads/out")
WORK = f"{OUT}/work-{spec['name']}"
os.makedirs(WORK, exist_ok=True)
FONT_B = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
FONT_SB = "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"
FONT_XB = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
SFX = "/home/claude/daily-blocks/assets/audio/sfx/"
FPS = 30
names = spec.get("names", {"friend": "friend", "me": "me"})

LAYOUTS = {
    # canvas, game box (x, y, w) for the full 1080x1920 game frame, chat band (top, bottom), font size
    "916": dict(W=1080, H=1920, gx=126, gy=440, gw=828, band=(140, 430), fs=52, maxw=700),
    "45": dict(W=1080, H=1350, gx=230, gy=300, gw=620, band=(20, 290), fs=42, maxw=640),
}


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(d, text, f, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= maxw:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def bubble(line, L, alpha=255):
    """One bubble as an RGBA image (tag + bubble), and its height."""
    fs = L["fs"]
    f = font(FONT_SB, fs)
    ft = font(FONT_B, int(fs * 0.55))
    tmp = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    lines = wrap(tmp, line["text"], f, L["maxw"] - 2 * int(fs * 0.6))
    lh = int(fs * 1.22)
    tw = max(tmp.textlength(s, font=f) for s in lines)
    padx, pady = int(fs * 0.6), int(fs * 0.38)
    bw, bh = int(tw + 2 * padx), lh * len(lines) + 2 * pady
    tag_h = int(fs * 0.75)
    im = Image.new("RGBA", (bw + 8, bh + tag_h + 8), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    me = line["who"] == "me"
    fill = (58, 123, 255, alpha) if me else (236, 236, 240, alpha)
    ink = (255, 255, 255, alpha) if me else (20, 20, 24, alpha)
    tag = names[line["who"]]
    tag_w = d.textlength(tag, font=ft)
    d.text((bw - tag_w - 10 if me else 10, 0), tag, font=ft, fill=(255, 255, 255, int(alpha * 0.85)))
    d.rounded_rectangle((0, tag_h, bw, tag_h + bh), radius=int(fs * 0.75), fill=fill)
    for i, s in enumerate(lines):
        d.text((padx, tag_h + pady + i * lh), s, font=f, fill=ink)
    return im, tag_h + bh


def chat_state(k, lines, L):  # noqa
    """Canvas overlay with the newest bubble (k) at the bottom of the band and up to one older above."""
    W, H = L["W"], L["H"]
    top, bottom = L["band"]
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    y = bottom
    shown = []
    for j in range(k, max(-1, k - 3), -1):
        b, h = bubble(lines[j], L, 255 if j == k else 150)
        if y - h < top and j != k:
            break
        y -= h
        shown.append((lines[j], b, y))
        y -= 14
    for line, b, by in shown:
        x = W - 40 - b.width if line["who"] == "me" else 40
        im.alpha_composite(b, (x, by))
    if spec.get("header"):
        d = ImageDraw.Draw(im)
        fh = font(FONT_XB, L["fs"] * 1.05)
        t = spec["header"]
        w = d.textlength(t, font=fh)
        hy = L["band"][0] - int(L["fs"] * 1.6)
        d.text(((W - w) / 2 + 3, hy + 4), t, font=fh, fill=(0, 0, 0, 200))
        d.text(((W - w) / 2, hy), t, font=fh, fill=(255, 255, 255, 255))
    return im


def tagline(L):
    W, H = L["W"], L["H"]
    im = Image.new("RGBA", (W, H), (0, 0, 0, 160))
    d = ImageDraw.Draw(im)
    fs = 128 if H > 1500 else 112
    f = font(FONT_XB, fs)
    lh = int(fs * 1.15)
    y = H // 2 - lh * 3 // 2
    for t in ["NO ADS.", "ONLY BLOCKS.", "FREE."]:
        x0, y0, x1, y1 = d.textbbox((0, 0), t, font=f)
        x = (W - (x1 - x0)) // 2 - x0
        d.text((x + 5, y + 6), t, font=f, fill=(0, 0, 0, 200))
        d.text((x, y), t, font=f, fill=(255, 255, 255, 255))
        y += lh
    return im


def end_card(L):
    """The standard card: icon and wordmark from the Bach to back master, lines redrawn with + Web."""
    src = Image.open("/home/claude/ads/card_src.png").convert("RGB")
    card = src.copy()
    px = src.load()
    d = ImageDraw.Draw(card)
    for y in range(1180, 1920):
        d.line([(0, y), (1079, y)], fill=px[40, y])
    fa = font(FONT_B, 54)
    fb = font(FONT_SB, 42)
    for t, f, y, c in [("No ads. Only blocks.", fa, 1262, (255, 255, 255)), ("Free on iPhone + Web", fb, 1360, (196, 190, 235))]:
        w = d.textlength(t, font=f)
        d.text(((1080 - w) / 2, y), t, font=f, fill=c)
    if spec.get("card_head"):  # Dec 20: an ad's own sign-off under the standard lines ("\n" = second line)
        heads = spec["card_head"].split("\n")
        sz = 84
        fh = font(FONT_XB, sz)
        while max(d.textlength(t, font=fh) for t in heads) > 960 and sz > 40:  # long sign-offs shrink to fit
            sz -= 2
            fh = font(FONT_XB, sz)
        for j, t in enumerate(heads):
            w = d.textlength(t, font=fh)
            y = 1474 + j * int(sz * 1.15)
            d.text(((1080 - w) / 2 + 3, y + 4), t, font=fh, fill=(0, 0, 0))
            d.text(((1080 - w) / 2, y), t, font=fh, fill=(255, 205, 90))
    W, H = L["W"], L["H"]
    if (W, H) == (1080, 1920):
        return card
    # 4:5: keep the middle (icon, wordmark, lines).
    return card.crop((0, 330, 1080, 330 + 1350))


def build(fmt):
    L = dict(LAYOUTS[fmt])
    L.update({k: tuple(v) if isinstance(v, list) else v for k, v in spec.get("layout_" + fmt, {}).items()})
    W, H = L["W"], L["H"]
    wk = f"{WORK}/{fmt}"
    os.makedirs(wk, exist_ok=True)
    lines = spec["lines"]
    tagline(L).save(f"{wk}/tag.png")
    for k in range(len(lines)):
        chat_state(k, lines, L).save(f"{wk}/chat{k}.png")
    end_card(L).save(f"{wk}/card.png")
    g0, g1 = spec.get("game_start", 0.0), spec["game_end"]
    hold = spec.get("hold", 0.0)
    dur_game = g1 - g0 + hold
    card_len, xf = 2.4, 0.4
    total = dur_game + card_len - xf
    gh = int(round(L["gw"] * 1920 / 1080 / 2) * 2)
    inputs = ["-framerate", str(FPS), "-i", spec["frames"] + "/f%04d.png",
              "-loop", "1", "-framerate", str(FPS), "-i", f"{wk}/tag.png"]
    fc = [f"[0:v]trim=start={g0}:end={g1},setpts=PTS-STARTPTS,tpad=stop_mode=clone:stop_duration={hold}" + ("," + spec["grade"] if spec.get("grade") else "") + ",split[ga][gb]",
          f"[ga]scale={W // 4}:{H // 4}:force_original_aspect_ratio=increase,crop={W // 4}:{H // 4},boxblur=10:2,scale={W}:{H},eq=brightness=-0.22:saturation=0.8[bg]",
          f"[gb]scale={L['gw']}:{gh}[fg]",
          f"[bg][fg]overlay={L['gx']}:{L['gy']},format=rgba[g0]"]
    last, n = "g0", 2
    for ov in spec.get("overlays", []):
        # pre-rendered RGBA frame sequences (Skip in 5 chip, receipt, timer), in 1080x1920 game space
        seq = ov[fmt] if fmt in ov else ov["916"]
        inputs += ["-framerate", str(FPS), "-start_number", "0", "-i", seq]
        fc.append(f"[{n}:v]setpts=PTS-STARTPTS+{ov.get('at', 0)}/TB,format=rgba[ov{n}]")
        fc.append(f"[{last}][ov{n}]overlay=0:0:eof_action=pass[o{n}]")
        last, n = f"o{n}", n + 1
    for k, line in enumerate(lines):
        t0 = line["t"]
        t1 = lines[k + 1]["t"] if k + 1 < len(lines) else dur_game
        inputs += ["-loop", "1", "-framerate", str(FPS), "-t", f"{t1 - t0 + 0.05:.3f}", "-i", f"{wk}/chat{k}.png"]
        fc.append(f"[{n}:v]format=rgba,fade=t=in:st=0:d=0.12:alpha=1,setpts=PTS-STARTPTS+{t0}/TB[c{k}]")
        fc.append(f"[{last}][c{k}]overlay=0:0:eof_action=pass[l{k}]")
        last, n = f"l{k}", n + 1
    tag_end = spec.get("tag_end", 1.6)
    fc.append(f"[1:v]trim=0:{tag_end},setpts=PTS-STARTPTS,fade=t=out:st={tag_end - 0.15}:d=0.15:alpha=1[tg]")
    fc.append(f"[{last}][tg]overlay=0:0:eof_action=pass,fps={FPS},format=yuv420p[gv]")
    inputs += ["-loop", "1", "-framerate", str(FPS), "-t", f"{card_len:.3f}", "-i", f"{wk}/card.png"]
    fc.append(f"[{n}:v]format=yuv420p,setpts=PTS-STARTPTS[cv]")
    n += 1
    fc.append(f"[gv][cv]xfade=transition=fade:duration={xf}:offset={dur_game - xf}[v]")
    # audio: music + game sounds at the recorded events (+ extras)
    amix = []
    inputs += ["-i", spec["music"]]
    fc.append(f"[{n}:a]aformat=channel_layouts=stereo,atrim=start={spec.get('music_offset', 0)}:duration={total},asetpts=PTS-STARTPTS,"
              f"loudnorm=I=-16:TP=-2:LRA=11,volume={spec.get('music_gain', 0.6)},afade=t=in:d=0.3,"
              f"afade=t=out:st={total - 1.5}:d=1.5" + (f",afade=t=out:st={spec['music_stop']}:d=0.06" if spec.get("music_stop") else "") + ",aresample=44100[mus]")
    amix.append("[mus]")
    n += 1
    ev = json.load(open(spec["frames"] + "/events.json"))["events"]
    tier = spec.get("crumble", "silver")
    sfx = []
    pk = 0
    for e in (ev if spec.get("game_sfx", True) else []):  # Dec 20, John: no piece or clear sounds
        t = e["frame"] / FPS - g0
        if t < 0 or t > dur_game:
            continue
        if e["kind"] == "drop":
            sfx.append({"t": t, "file": f"place_{pk % 4 + 1}.wav", "gain": 0.8})
            pk += 1
        elif e["kind"] == "clear":
            sfx.append({"t": t, "file": f"crumble_{tier}_{pk % 3 + 1}.wav", "gain": 0.8})
        elif e["kind"] == "brilliant":
            sfx.append({"t": t, "file": "crown_ding.wav", "gain": 1.0})
    sfx += spec.get("extra_sfx", [])
    for k, s in enumerate(sfx):
        inputs += ["-i", SFX + s["file"]]
        fc.append(f"[{n}:a]aresample=44100,aformat=channel_layouts=stereo,volume={s.get('gain', 1.0)},adelay={int(s['t'] * 1000)}:all=1[s{k}]")
        amix.append(f"[s{k}]")
        n += 1
    fc.append("".join(amix) + f"amix=inputs={len(amix)}:normalize=0,atrim=0:{total:.3f},alimiter=limit=0.89,aresample=44100[a]")
    label = "9x16" if fmt == "916" else "4x5"
    out = f"{OUT}/{spec['file']}-{label}.mp4"
    open(f"{wk}/fc.txt", "w").write(";\n".join(fc))
    subprocess.run(["ffmpeg", "-v", "error", "-y"] + inputs + ["-filter_complex_script", f"{wk}/fc.txt", "-map", "[v]", "-map", "[a]",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", "-r", str(FPS),
                    "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", "-t", f"{total:.3f}", out], check=True)
    print(out, f"{total:.2f}s")


for fmt in spec.get("formats", ["916", "45"]) if not os.environ.get("ONLY_916") else ["916"]:
    build(fmt)
