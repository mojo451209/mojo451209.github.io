"""Frame sequences for the free-time ads' one added graphic, in final-canvas coordinates.
Usage: python3 overlays.py skip|timer|receipt <out_dir> <fmt 916|45> [json args]"""
import json, os, sys
from PIL import Image, ImageDraw, ImageFont

kind, out, fmt = sys.argv[1], sys.argv[2], sys.argv[3]
args = json.loads(sys.argv[4]) if len(sys.argv) > 4 else {}
os.makedirs(out, exist_ok=True)
W, H = (1080, 1920) if fmt == "916" else (1080, 1350)
# game box per layout (must match chatad.py LAYOUTS)
GX, GY, GW = (126, 440, 828) if fmt == "916" else (230, 300, 620)
S = GW / 1080.0
FB = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
FSB = "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
FPS = 30


def f(p, s):
    return ImageFont.truetype(p, max(8, int(s)))


def chip(d, x, y, w, h, small, big, alpha=255, scale=1.0):
    cx, cy = x + w / 2, y + h / 2
    w2, h2 = w * scale / 2, h * scale / 2
    d.rounded_rectangle((cx - w2, cy - h2, cx + w2, cy + h2), radius=int(h * scale * 0.28), fill=(40, 40, 44, int(200 * alpha / 255)))
    fs = f(FSB, h * 0.26 * scale)
    fbg = f(FB, h * 0.46 * scale)
    ws = d.textlength(small, font=fs)
    wb = d.textlength(big, font=fbg)
    d.text((cx - ws / 2, cy - h2 + h * 0.10 * scale), small, font=fs, fill=(220, 220, 225, alpha))
    d.text((cx - wb / 2, cy - h2 + h * 0.40 * scale), big, font=fbg, fill=(255, 255, 255, alpha))


# chips sit beside the crest: left (timer) or right (skip) of the game's top area
CW, CH = 240 * S / 0.767, 112 * S / 0.767
LX = GX + 20 * S / 0.767
RX = GX + GW - CW - 20 * S / 0.767
CY = GY + 95 * S / 0.767

if kind == "skip":
    # "Ad · skip in N" counts 5..1 from `start`, then at 0 pops away (scale up + fade) over 0.3 s.
    start, n = args["start"], int(args["frames"])
    for i in range(n):
        t = i / FPS
        im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        if t >= start:
            left = 5 - (t - start)
            if left > 0:
                chip(d, RX, CY, CW, CH, "Ad", f"skip in {int(left) + 1 if left % 1 else int(left)}")
            elif left > -0.3:
                p = -left / 0.3
                chip(d, RX, CY, CW, CH, "Ad", "skip in 0", alpha=int(255 * (1 - p)), scale=1 + 0.4 * p)
        im.save(f"{out}/f{i:04d}.png")

elif kind == "timer":
    # "your break 15:00" ticking down in real seconds from `start`.
    start, n = args["start"], int(args["frames"])
    for i in range(n):
        t = i / FPS
        im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        if t >= start:
            left = 15 * 60 - int(t - start)
            a = min(255, int(255 * (t - start) / 0.25))
            chip(d, LX, CY, CW, CH, "your break", f"{left // 60}:{left % 60:02d}", alpha=a)
        im.save(f"{out}/f{i:04d}.png")

elif kind == "receipt":
    # A receipt that prints line by line from `start`, over the board, numbers from the run on screen.
    start, n = args["start"], int(args["frames"])
    rows = [("LUNCH BREAK", "")] + [(k, v) for k, v in args["rows"]]
    rw = 560 * (1.0 if fmt == "916" else 0.8)
    fs = 34 * (1.0 if fmt == "916" else 0.8)
    fm = f(MONO, fs)
    fh = f(MONO, fs * 1.25)
    lh = fs * 1.65
    rx = W / 2 - rw / 2
    ry = GY + 300 * S / 0.767
    for i in range(n):
        t = i / FPS
        im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        if t >= start:
            k = min(len(rows), int((t - start) / 0.45) + 1)
            paper = Image.new("RGBA", (int(rw), int(lh * (k + 1.4))), (250, 248, 240, 245))
            d = ImageDraw.Draw(paper)
            y = lh * 0.6
            for j, (a, b) in enumerate(rows[:k]):
                if j == 0:
                    w = d.textlength(a, font=fh)
                    d.text(((rw - w) / 2, y - fs * 0.15), a, font=fh, fill=(20, 20, 20, 255))
                    y += lh * 0.4
                    d.line([(fs, y + lh * 0.55), (rw - fs, y + lh * 0.55)], fill=(60, 60, 60, 255), width=2)
                else:
                    d.text((fs, y), a, font=fm, fill=(30, 30, 30, 255))
                    wb = d.textlength(b, font=fm)
                    d.text((rw - fs - wb, y), b, font=fm, fill=(30, 30, 30, 255))
                y += lh
            # zigzag bottom edge
            zz = Image.new("RGBA", (paper.width, paper.height + 14), (0, 0, 0, 0))
            zz.paste(paper, (0, 0))
            dz = ImageDraw.Draw(zz)
            step = 18
            pts = [(x, paper.height + (12 if (x // step) % 2 else 0)) for x in range(0, paper.width + step, step)]
            dz.polygon([(0, paper.height - 1)] + pts + [(paper.width, paper.height - 1)], fill=(250, 248, 240, 245))
            sh = Image.new("RGBA", zz.size, (0, 0, 0, 0))
            im.alpha_composite(zz.rotate(-2.5, expand=True, resample=Image.BICUBIC), (int(rx), int(ry)))
        im.save(f"{out}/f{i:04d}.png")
print(kind, fmt, "ok")
