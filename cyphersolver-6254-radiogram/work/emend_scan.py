"""For every payload digit, try the nine other values and report the LM gain.
Starts from the typed transcription with masked digits; masked digits are tried too.
Prints address, old->new, pair index, gain and the changed pair only."""
import parse590, swet, grid, lm
L = lm.LM()


def text_of(body):
    return "".join(p[1] for p in swet.decode(body, grid.O090B, 3))


def total(body):
    s, n = L.score(text_of(body))
    return s * n, n


if __name__ == "__main__":
    import sys
    _, body = parse590.body()
    fixes = {}
    if len(sys.argv) > 1:
        for f in sys.argv[1:]:
            a, v = f.split("=")
            g, d = map(int, a.split("."))
            s = list(body[g - 1]); s[d - 1] = v; body[g - 1] = "".join(s)
    base, n = total(body)
    pairs = swet.decode(body, grid.O090B, 3)
    where = {}
    for k, (p, t, x, y) in enumerate(pairs, 1):
        where[x] = (k, 0); where[y] = (k, 1)
    res = []
    for addr, (k, side) in where.items():
        g, d = map(int, addr.split("."))
        old = body[g - 1][d - 1]
        for v in "0123456789":
            if v == old:
                continue
            b2 = body[:]
            s = list(b2[g - 1]); s[d - 1] = v; b2[g - 1] = "".join(s)
            t, _ = total(b2)
            res.append((t - base, addr, old, v, k))
    res.sort(reverse=True)
    print(f"base total {base:.1f} over {n} letters")
    for gain, addr, old, v, k in res[:40]:
        p_old = pairs[k - 1][0]
        p_new = p_old[:0] + (v + p_old[1] if where[addr][1] == 0 else p_old[0] + v)
        print(f"{gain:7.2f} {addr:6s} {old}->{v} pair {k:3d} {p_old}->{p_new} {swet.KEY.get(p_new,'?')}")
