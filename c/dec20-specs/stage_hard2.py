"""Hype friend v3 stage (Dec 20): a crowded board (Day 1's move-100 board, reshaped) where one
medium piece has a hidden spot that clears two lines; the rest of its spots are poor. Builder
pieces (real drops before recording) make the board. Writes candidates for the GDScript check."""
import json, random, sys
day = json.load(open('/home/claude/daily-blocks/challenges/day_001.json'))
SH = {k: [(x, y) for y, row in enumerate(v) for x, c in enumerate(row) if c == '#'] for k, v in day['pieces'].items()}
BUILD = [k for k in SH if k not in ('o3', 'ring', 'r32', 'r23', 'x5', 'gap3h', 'gap3v', 'd2a', 'd2b', 'd3a', 'd3b')]
FINALS = ['l4a', 'l4b', 'l4c', 'l4d', 'j4a', 'j4b', 'j4c', 'j4d', 't4a', 't4b', 't4c', 't4d', 'i3h', 'i3v', 'i4h', 'i4v', 'c3a', 'c3b', 'c3c', 'c3d', 's4h', 's4v', 'z4h', 'z4v']
FINALS = [f for f in FINALS if f in SH]
base = ["#......#", "##.#.##.", "#######.", "#####.##", "##.####.", "##...#..", "#.....#.", "...#.###"]
filled0 = {(x, y) for y, r in enumerate(base) for x, c in enumerate(r) if c == '#'}

def place_cells(s, ox, oy):
    return {(ox + x, oy + y) for x, y in SH[s]}

def inb(c):
    return all(0 <= a < 8 and 0 <= b < 8 for a, b in c)

def lines(f):
    return [y for y in range(8) if all((x, y) in f for x in range(8))], [x for x in range(8) if all((x, y) in f for y in range(8))]

def spots(f, s):
    n = 0
    for oy in range(8):
        for ox in range(8):
            pc = place_cells(s, ox, oy)
            if inb(pc) and not pc & f:
                n += 1
    return n

def tile(region, rng, depth=0):
    if not region:
        return []
    target = min(region, key=lambda c: (c[1], c[0]))
    opts = []
    for s in BUILD:
        for (cx, cy) in SH[s]:
            ox, oy = target[0] - cx, target[1] - cy
            pc = place_cells(s, ox, oy)
            if inb(pc) and pc <= region and target in pc:
                opts.append((s, ox, oy, pc))
    rng.shuffle(opts)
    for s, ox, oy, pc in opts[:6]:
        rest = tile(region - pc, rng, depth + 1)
        if rest is not None:
            return [(s, ox, oy, pc)] + rest
    return None

rng = random.Random(21)
cands = []
for trial in range(4000):
    s = rng.choice(FINALS)
    ox, oy = rng.randrange(8), rng.randrange(8)
    pc = place_cells(s, ox, oy)
    if not inb(pc):
        continue
    ys = sorted({y for _, y in pc})
    if len(ys) < 2:
        continue
    r1, r2 = rng.sample(ys, 2)
    f = set(filled0) - pc
    extra = [c for c in f if c[1] not in (r1, r2)]
    rng.shuffle(extra)
    for c in extra[:rng.randrange(3, 9)]:
        f.discard(c)
    for x in range(8):
        for y in (r1, r2):
            if (x, y) not in pc:
                f.add((x, y))
    # never a full line before the drop
    if any(lines(f)):
        continue
    if not (32 <= len(f) <= 44):
        continue
    nf = f | pc
    rows, cols = lines(nf)
    if len(rows) + len(cols) < 2:
        continue
    if spots(f, s) < 10:
        continue
    t = None
    for k in range(30):
        t = tile(f, random.Random(trial * 31 + k))
        if t is not None and len(t) % 3 == 0:
            break
        t = None
    if t is None:
        continue
    # the other two hand pieces: big awkward ones that fit nowhere now, and only once the two lines clear
    after = set(nf)
    for y in rows:
        for x in range(8):
            after.discard((x, y))
    for x in cols:
        for y in range(8):
            after.discard((x, y))
    hard = [k for k in ('x5', 'o3', 'i5h', 'i5v', 'u5d', 'u5u', 'u5l', 'u5r', 'v5a', 'v5b', 'v5c', 'v5d', 'r23', 'r32', 'w5a', 'w5b', 'l4a', 'j4a', 't5a', 'i4h', 'i4v') if k in SH]
    fill_ok = [k for k in hard if spots(f, k) == 0 and spots(after, k) > 0]
    if len(fill_ok) < 2:
        continue
    rng.shuffle(fill_ok)
    cands.append({'others': fill_ok[:2], 'shape': s, 'anchor': [ox, oy], 'fill': len(f), 'clears': len(rows) + len(cols), 'spots': spots(f, s),
                  'rows': [''.join('#' if (x, y) in f else '.' for x in range(8)) for y in range(8)],
                  'builder': [[p[0], p[1], p[2]] for p in t]})
    if len(cands) >= 40:
        break
json.dump(cands, open('/tmp/gd/hard_cands2.json', 'w'))
print(len(cands))
