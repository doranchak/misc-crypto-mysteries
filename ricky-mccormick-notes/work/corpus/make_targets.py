"""Target strings for the corpus phrase search.

Each transcription line is cut into segments at brackets, digits, dots and
slashes; spaces, hyphens and apostrophes are dropped inside a segment (the
writer's spacing is unreliable and several lines run on).  Two variants:
  W = letters as written (E kept)
  N = the same with every E removed (E read as a spacer)
Null target sets of the same segment lengths (no message in them):
  markovA, markovB = order-2 Markov chains trained on McCormick's own letters
  shuffle          = McCormick's letters shuffled across the whole text
  unitA, unitB     = McCormick's E-terminated units shuffled (unit shapes kept, order lost)
  lineA/B/C        = units shuffled within each segment only (line make-up kept, order lost)
For the nulls, the N variant is made by deleting E from the null W string, so
the E structure is treated identically.

Output: targets.tsv  (id, set, variant, segment_no, letters)
        targets_map.json  (segment_no -> page, line, and resolved-line char index of each W letter)
"""
import json, os, random, re, sys, collections
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
from transcription import LINES, resolve

rng = random.Random(1999)
segs = []          # (page, line, letters_W, positions in resolved line)
for p, l, mine, *_ in LINES:
    res = resolve(mine)
    cur, pos = "", []
    for i, ch in enumerate(res + "|"):
        if ch.isalpha():
            cur += ch.upper(); pos.append(i)
        elif ch in " -'":
            continue
        else:
            if len(cur) >= 3:
                segs.append((p, l, cur, pos))
            cur, pos = "", []

allW = "".join(s[2] for s in segs)
nxt = collections.defaultdict(list)
for s in segs:
    t = "^^" + s[2]
    for i in range(len(t) - 2):
        nxt[t[i:i + 2]].append(t[i + 2])

def markov(n):
    out = "^^"
    while len(out) - 2 < n:
        opts = nxt.get(out[-2:])
        out += rng.choice(opts) if opts else rng.choice(allW)
    return out[2:]

sets = {"real": [s[2] for s in segs],
        "markovA": [markov(len(s[2])) for s in segs],
        "markovB": [markov(len(s[2])) for s in segs]}
sh = list(allW); rng.shuffle(sh); k = 0; cut = []
for s in segs:
    cut.append("".join(sh[k:k + len(s[2])])); k += len(s[2])
sets["shuffle"] = cut

# unit shuffles: McCormick's own E-terminated units in random order, re-packed into
# segments of the same lengths (keeps every unit's shape, destroys their order)
units = []
for s in segs:
    units += re.findall(r"[^E]*E|[^E]+$", s[2])
for name in ("unitA", "unitB"):
    u = units[:]; rng.shuffle(u); stream = "".join(u); k = 0; cut = []
    for s in segs:
        cut.append(stream[k:k + len(s[2])]); k += len(s[2])
    sets[name] = cut

# within-line unit shuffles: each segment keeps its own units, in random order
for name in ("lineA", "lineB", "lineC"):
    cut = []
    for s in segs:
        u = re.findall(r"[^E]*E|[^E]+$", s[2]); rng.shuffle(u); cut.append("".join(u))
    sets[name] = cut

tid = 0
with open(os.path.join(HERE, "targets.tsv"), "w") as f:
    for name, lst in sets.items():
        for si, w in enumerate(lst):
            n = w.replace("E", "")
            f.write(f"{tid}\t{name}\tW\t{si}\t{w}\n"); tid += 1
            if len(n) >= 3:
                f.write(f"{tid}\t{name}\tN\t{si}\t{n}\n")
            tid += 1
json.dump([{"page": p, "line": l, "W": w, "pos": pos} for p, l, w, pos in segs],
          open(os.path.join(HERE, "targets_map.json"), "w"))
print(len(segs), "segments,", len(allW), "letters;", tid, "target ids")
