"""Greedy hill-climb over pair exchanges and single moves of the order, starting from
090 (369) and from 090 with columns 3/7 exchanged. Prints scores and orders only."""
import itertools
from swapsearch import BASE, sc


def neighbours(o):
    for i, j in itertools.combinations(range(len(o)), 2):
        p = o[:]; p[i], p[j] = p[j], p[i]
        yield p
    for i in range(len(o)):
        for j in range(len(o)):
            if i != j:
                p = o[:]; x = p.pop(i); p.insert(j, x)
                yield p


def climb(o):
    cur = sc(o)
    while True:
        best = max(((sc(p), p) for p in neighbours(o)), key=lambda t: t[0])
        if best[0] <= cur + 1e-9:
            return cur, o
        cur, o = best
        print(f"  step {cur:.4f} {' '.join(map(str, o))}")


if __name__ == "__main__":
    for name, start in [("090", BASE), ("090 with 3/7 exchanged", BASE[:19] + [BASE[20], BASE[19]] + BASE[21:])]:
        print(name, f"{sc(start):.4f}")
        s, o = climb(start)
        print("local optimum", f"{s:.4f}", " ".join(map(str, o)))
