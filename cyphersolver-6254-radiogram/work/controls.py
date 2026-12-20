"""Controls for the 590 reading.
1. Order bank: every distinct SWET order (pool.tsv, wires.json, swet1921_latin orders.tsv)
   and its 3/7-style adjacent exchanges are applied to the typed 590 stream (fill 3).
2. Shuffles: the body groups 11-116 (no indicator digits) are permuted at random; the
   stream is decoded with 090b, and the best of 090 plus all 231 pair exchanges is taken
   (the same freedom that selected 090b). Prints scores only."""
import csv, itertools, json, random
import parse590, swet, grid, lm

L = lm.LM()
_, BODY = parse590.body()


def score(body, order):
    t = "".join(p[1] for p in swet.decode(body, order, 3))
    return L.score(t)[0]


def bank():
    orders = {}
    for r in csv.DictReader(open(swet.SRC / "pool.tsv"), delimiter="\t"):
        orders["pool " + r["code"]] = [int(x) for x in r["order"].split()]
    for k, w in json.load(open(swet.SRC / "wires.json")).items():
        for pre in ("", "B_"):
            if pre + "order" in w:
                orders[f"wire {k}{pre and ' B'} ({w.get('code')})"] = w[pre + "order"]
    for r in csv.DictReader(open(swet.SRC.parent / "swet1921_latin" / "orders.tsv"), delimiter="\t"):
        orders["latin " + r["indicator"]] = [int(x) for x in r["columns"].split()]
    uniq = {}
    for k, o in orders.items():
        uniq.setdefault(tuple(o), []).append(k)
    return uniq


if __name__ == "__main__":
    out = []
    uniq = bank()
    res = sorted(((score(BODY, list(o)), names) for o, names in uniq.items()), reverse=True)
    out.append(f"order bank: {len(uniq)} distinct orders (widths {sorted(set(len(o) for o in uniq))})")
    for s, names in res[:6]:
        out.append(f"  {s:.4f}  {', '.join(names[:4])}")
    out.append(f"  090b (090 with columns 3/7 exchanged): {score(BODY, grid.O090B):.4f}")
    random.seed(590)
    mids = list(range(10, 116))  # 0-based body indices 10..115 = groups 11..116
    maxima, plain = [], []
    for trial in range(200):
        b = BODY[:]
        vals = [b[i] for i in mids]
        random.shuffle(vals)
        for i, v in zip(mids, vals):
            b[i] = v
        plain.append(score(b, grid.O090B))
        best = score(b, grid.O090)
        for i, j in itertools.combinations(range(22), 2):
            o = grid.O090[:]; o[i], o[j] = o[j], o[i]
            best = max(best, score(b, o))
        maxima.append(best)
    out.append(f"shuffled groups 11-116, 200 trials: 090b score mean {sum(plain)/len(plain):.4f} max {max(plain):.4f}")
    out.append(f"  best of 090 + 231 exchanges per trial: mean {sum(maxima)/len(maxima):.4f} max {max(maxima):.4f}")
    out.append(f"real 590: 090 {score(BODY, grid.O090):.4f}, 090b {score(BODY, grid.O090B):.4f}")
    print("\n".join(out))
