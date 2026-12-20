"""Ad 21 "Rage bait" stage (Dec 20): a mid-game board and two hands of three. For each of the first
five pieces there is an obvious spot that clears (he hovers it, the game's clear preview lights),
and he drops it somewhere that clears nothing. The last piece (the 3x3) would have fit after the
fifth piece's good drop, but has nowhere to go after the bad one: OUT OF MOVES.
Writes stage_rage.json in the recorder's AD_STAGE shape (challenge, builder, plan)."""
import json, random, sys

day = json.load(open('/home/claude/daily-blocks/challenges/day_001.json'))
SH = {k: [(x, y) for y, row in enumerate(v) for x, c in enumerate(row) if c == '#'] for k, v in day['pieces'].items()}
DIM = {k: (max(x for x, _ in c) + 1, max(y for _, y in c) + 1) for k, c in SH.items()}
BUILD = [k for k in SH if k not in ('o3', 'ring', 'r32', 'r23', 'x5', 'gap3h', 'gap3v', 'd2a', 'd2b', 'd3a', 'd3b', 'plus')]
HAND0 = ['l4a', 'l4b', 'l4c', 'l4d', 'j4a', 'j4b', 'j4c', 'j4d', 't4a', 't4b', 't4c', 't4d', 'i3h', 'i3v', 'i4h', 'i4v',
        's4h', 's4v', 'z4h', 'z4v', 'o2', 'c3a', 'c3b', 'c3c', 'c3d']
HAND = [h for h in HAND0 if h in SH]
LAST = 'o3'


def cells(s, ox, oy):
    return {(ox + x, oy + y) for x, y in SH[s]}


def spots(f, s):
    w, h = DIM[s]
    out = []
    for oy in range(9 - h):
        for ox in range(9 - w):
            if not cells(s, ox, oy) & f:
                out.append((ox, oy))
    return out


def drop(f, s, ox, oy):
    nf = f | cells(s, ox, oy)
    rows = [y for y in range(8) if all((x, y) in nf for x in range(8))]
    cols = [x for x in range(8) if all((x, y) in nf for y in range(8))]
    for y in rows:
        for x in range(8):
            nf.discard((x, y))
    for x in cols:
        for y in range(8):
            nf.discard((x, y))
    return nf, len(rows) + len(cols)


def holes(f):
    n = 0
    for y in range(8):
        for x in range(8):
            if (x, y) in f:
                continue
            if all((not (0 <= a < 8 and 0 <= b < 8)) or (a, b) in f for a, b in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1))):
                n += 1
    return n


def tile(region, rng):
    if not region:
        return []
    target = min(region, key=lambda c: (c[1], c[0]))
    opts = []
    for s in BUILD:
        for (cx, cy) in SH[s]:
            ox, oy = target[0] - cx, target[1] - cy
            pc = cells(s, ox, oy)
            if all(0 <= a < 8 and 0 <= b < 8 for a, b in pc) and pc <= region and target in pc:
                opts.append((s, ox, oy, pc))
    rng.shuffle(opts)
    for s, ox, oy, pc in opts[:5]:
        rest = tile(region - pc, rng)
        if rest is not None:
            return [(s, ox, oy)] + rest
    return None


LASTS = [k for k in ('o3', 'i5h', 'i5v', 'v5a', 'v5b', 'v5c', 'v5d', 'r23', 'r32') if k in SH]


def plan_run(f0, hand, rng, budget=None):
    """DFS: for pieces 0..4 pick (good spot that clears, bad spot that clears nothing); the last
    piece must fit after piece 4's good drop and nowhere after its bad drop."""
    budget = budget if budget is not None else [500]
    def rec(f, k, plan):
        budget[0] -= 1
        if budget[0] < 0:
            return None
        s = hand[k]
        sp = spots(f, s)
        goods = [(p, drop(f, s, *p)[1]) for p in sp]
        goods = [g for g in goods if g[1] >= 1]
        if not goods:
            return None
        goods.sort(key=lambda g: (-g[1], rng.random()))
        for good, gl in goods[:3]:
            bads = []
            for p in sp:
                nf, nl = drop(f, s, *p)
                if nl or abs(p[0] - good[0]) + abs(p[1] - good[1]) < 3:
                    continue
                rest = hand[k + 1:3] if k < 2 else hand[3:6] if k == 2 else hand[4:6]
                if k < 4 and not any(spots(nf, r) for r in rest):
                    continue
                if k == 4:
                    if spots(nf, hand[5]):
                        continue
                    gf, _ = drop(f, s, *good)
                    if not spots(gf, hand[5]):
                        continue
                bads.append((p, holes(nf) - holes(f) + rng.random() * 0.5, nf))
            bads.sort(key=lambda b: -b[1])
            for bad, dh, nf in bads[:4]:
                step = {'piece': s, 'good': list(good), 'good_lines': gl, 'bad': list(bad), 'new_holes': int(dh)}
                if k == 4:
                    return plan + [step], nf
                r = rec(nf, k + 1, plan + [step])
                if r is not None:
                    return r
        return None
    return rec(set(f0), 0, [])


rng = random.Random(int(sys.argv[1]) if len(sys.argv) > 1 else 2112)
best = []
for trial in range(int(sys.argv[2]) if len(sys.argv) > 2 else 20000):
    # a natural mid-run board: random real placements (with clears) from empty
    f0 = set()
    target = rng.randrange(26, 36)
    for _ in range(60):
        pc = rng.choice(BUILD + HAND)
        sp = spots(f0, pc)
        if not sp:
            continue
        # players stack low and to the sides; prefer lower spots
        sp.sort(key=lambda p: -(p[1] + rng.random() * 4))
        f0, _ = drop(f0, pc, *sp[0] if rng.random() < 0.7 else rng.choice(sp))
        if len(f0) >= target:
            break
    if not (24 <= len(f0) <= 38):
        continue
    a = rng.sample(HAND, 3)
    c = rng.sample([h for h in HAND if h not in a], 2)
    hand = a + c + [rng.choice(LASTS)]
    if not spots(f0, LAST):
        pass
    r = plan_run(f0, hand, rng)
    if r is None:
        continue
    plan, fend = r
    score = sum(p['good_lines'] for p in plan) * 2 + sum(p['new_holes'] for p in plan) + (4 if plan[4]['good_lines'] >= 2 else 0)
    best.append((score, f0, hand, plan))
    if len(best) >= 200:
        break
print('found', len(best))
best.sort(key=lambda b: -b[0])
out = []
for score, f0, hand, plan in best[:60]:
    t = None
    for k in range(40):
        t = tile(f0, random.Random(k * 7 + 3))
        if t is not None and len(t) % 3 == 0:
            break
        t = None
    if t is None:
        continue
    out.append({'score': score, 'rows': [''.join('#' if (x, y) in f0 else '.' for x in range(8)) for y in range(8)], 'hand': hand, 'plan': plan, 'builder': t})
json.dump(out, open('/home/claude/rage/cands_%s.json' % (sys.argv[1] if len(sys.argv) > 1 else 'x'), 'w'), indent=1)
print('kept', len(out))
for o in out[:3]:
    print(o['score'], o['hand'])
    print('\n'.join(o['rows']))
    for p in o['plan']:
        print(' ', p)
