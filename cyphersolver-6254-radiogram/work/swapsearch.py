"""Try every exchange of two entries of the 090 order (and every single moved entry)
on the 590 stream and score the literal Russian. Prints scores and orders only."""
import json, itertools, sys
import parse590, swet, lm

L = lm.LM()
W = json.load(open(swet.SRC / "wires.json"))
BASE = W["369"]["order"]
_, BODY = parse590.body()
STREAM = swet.stream(BODY)


def lit(order, stream=STREAM, fill=3):
    return "".join(p[1] for p in swet.pairs_of(swet.invert(stream, order, fill)))


def sc(order, stream=STREAM):
    return L.score(lit(order, stream))[0]


if __name__ == "__main__":
    base = sc(BASE)
    print(f"base 090 score {base:.4f}")
    res = []
    for i, j in itertools.combinations(range(22), 2):
        o = BASE[:]
        o[i], o[j] = o[j], o[i]
        res.append((sc(o), f"swap order positions {i},{j} (columns {BASE[i]},{BASE[j]})"))
    res.sort(reverse=True)
    for s, d in res[:8]:
        print(f"{s:.4f} {d}")
    # also: swap of grid columns (labels), which is the same set; report also moves
    mv = []
    for i in range(22):
        for j in range(22):
            if i == j: continue
            o = BASE[:]
            x = o.pop(i); o.insert(j, x)
            mv.append((sc(o), f"move order entry {i}->{j}"))
    mv.sort(reverse=True)
    for s, d in mv[:5]:
        print(f"{s:.4f} {d}")
