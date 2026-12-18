"""Build composer-pun variants of the Bach to back ad (Dec 18).

Same gameplay and end card as Ad 4 - Bach to back. The old caption band is
blacked out, John's frame-0 tagline goes big in the middle, then the new hook
captions in the same off-white box style, then the original end card.
Usage: python3 build.py <music_dir> <out_dir>
"""
import json, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

MUSIC, OUT = sys.argv[1], sys.argv[2]
SRC = {"9x16": "src/video4-bach-onlyblocks.mp4", "4x5": "src/video4-bach-feed-onlyblocks.mp4"}
FONT = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
FONT_BIG = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
if not os.path.exists(FONT_BIG):
    FONT_BIG = FONT

# Layout per format: caption band to black out, caption box top, line height, font size,
# and the centre of the board for the big tagline.
LAY = {
    "9x16": dict(W=1080, H=1920, band=(0, 200, 1080, 500), top=255, lh=92, fs=62, mid=1010, big=128),
    "4x5":  dict(W=1080, H=1350, band=(0, 20, 1080, 230), top=40, lh=82, fs=56, mid=720, big=112),
}
GAME_END = 11.55   # last clean gameplay frame before the original crossfade
CARD_START = 12.05 # end card fully in
XF = 0.4
TAG_END = 1.6

ADS = {
    "bach-in-my-day": dict(
        music="bach_wtc1_prelude_01", offset=0.0,
        caps=[(1.6, 5.4, ["bach in my day,", "puzzle games didn't have ads."]),
              (5.4, 99, ["oh wait.", "this one doesn't."])],
        steps={0: [(1.6, 1), (2.6, 2)], 1: [(5.4, 1), (6.4, 2)]}),
    "beethovent": dict(
        music="beethoven_moonlight_1", offset=0.0,
        caps=[(1.6, 99, ["beethoven't you tried it yet?", "no ads. only blocks."])],
        steps={0: [(1.6, 1), (3.4, 2)]}),
    "mozart": dict(
        music="mozart_sonata_k545_1", offset=0.0,
        caps=[(1.6, 6.0, ["mozart?", "more like more clears."]),
              (6.0, 99, ["no ads. only blocks.", "free."])],
        steps={0: [(1.6, 1), (2.5, 2)], 1: [(6.0, 1), (6.9, 2)]}),
}


def caption_png(lines, L, path):
    im = Image.new("RGBA", (L["W"], L["H"]), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype(FONT, L["fs"])
    y = L["top"]
    for t in lines:
        x0, y0, x1, y1 = d.textbbox((0, 0), t, font=f)
        w = x1 - x0
        padx, h = int(L["fs"] * 0.42), L["lh"] - 6
        bx = (L["W"] - w) // 2 - padx
        d.rounded_rectangle((bx, y, bx + w + 2 * padx, y + h), radius=int(L["fs"] * 0.28), fill=(246, 246, 240, 255))
        d.text(((L["W"] - w) // 2 - x0, y + (h - (y1 - y0)) // 2 - y0), t, font=f, fill=(12, 12, 12, 255))
        y += L["lh"]
    im.save(path)


def tagline_png(L, path):
    im = Image.new("RGBA", (L["W"], L["H"]), (0, 0, 0, 150))
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype(FONT_BIG, L["big"])
    lines = ["NO ADS.", "ONLY BLOCKS.", "FREE."]
    lh = int(L["big"] * 1.15)
    y = L["mid"] - lh * len(lines) // 2
    for t in lines:
        x0, y0, x1, y1 = d.textbbox((0, 0), t, font=f)
        x = (L["W"] - (x1 - x0)) // 2 - x0
        d.text((x + 5, y + 6), t, font=f, fill=(0, 0, 0, 200))
        d.text((x, y), t, font=f, fill=(255, 255, 255, 255))
        y += lh
    im.save(path)


def build(name, ad, fmt):
    L = LAY[fmt]
    work = f"{OUT}/work-{name}-{fmt}"
    os.makedirs(work, exist_ok=True)
    tagline_png(L, f"{work}/tag.png")
    inputs, overlays = [SRC[fmt], f"{work}/tag.png"], []
    for ci, (t0, t1, lines) in enumerate(ad["caps"]):
        for t_on, n in ad["steps"][ci]:
            p = f"{work}/cap{ci}_{n}.png"
            caption_png(lines[:n], L, p)
            nxt = [s for s, k in ad["steps"][ci] if s > t_on]
            end = min(nxt[0] if nxt else t1, GAME_END)
            inputs.append(p)
            overlays.append((len(inputs) - 1, t_on, end))
    bx0, by0, bx1, by1 = L["band"]
    fc = [f"[0:v]trim=0:{GAME_END},setpts=PTS-STARTPTS,drawbox=x={bx0}:y={by0}:w={bx1-bx0}:h={by1-by0}:color=black:t=fill[g0]",
          f"[1:v]format=rgba,fade=t=out:st={TAG_END-0.15}:d=0.15:alpha=1[tg]",
          f"[g0][tg]overlay=0:0:enable='lt(t,{TAG_END})'[g1]"]
    last = "g1"
    for k, (idx, a, b) in enumerate(overlays):
        fc.append(f"[{last}][{idx}:v]overlay=0:0:enable='between(t,{a},{b})'[o{k}]")
        last = f"o{k}"
    fc.append(f"[0:v]trim=start={CARD_START},setpts=PTS-STARTPTS[card]")
    fc.append(f"[{last}]fps=30,format=yuv420p[ga];[card]fps=30,format=yuv420p[cb]")
    fc.append(f"[ga][cb]xfade=transition=fade:duration={XF}:offset={GAME_END-XF}[v]")
    total = GAME_END + (14.333 - CARD_START) - XF
    music = f"{MUSIC}/ogg/{ad['music']}.ogg"
    inputs.append(music)
    mi = len(inputs) - 1
    fc.append(f"[{mi}:a]atrim=start={ad['offset']}:duration={total},asetpts=PTS-STARTPTS,"
              f"loudnorm=I=-14:TP=-1.5:LRA=11,afade=t=in:d=0.05,afade=t=out:st={total-1.5}:d=1.5,aresample=44100[a]")
    cmd = ["ffmpeg", "-v", "error", "-y"]
    for i in inputs:
        cmd += ["-i", i]
    out = f"{OUT}/Daily Blocks ad - {name} - {fmt}.mp4"
    cmd += ["-filter_complex", ";".join(fc), "-map", "[v]", "-map", "[a]",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", "-t", f"{total:.3f}", out]
    subprocess.run(cmd, check=True)
    return out


if __name__ == "__main__":
    only = sys.argv[3:] or list(ADS)
    for n in only:
        for fmt in ("9x16", "4x5"):
            print(build(n, ADS[n], fmt))
