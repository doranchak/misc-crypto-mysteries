"""Core data for the Noita eye messages.

Raw eye digits (0-4, one line per in-game row, trailing 5 = newline) come from
Xkeeper's "Noita Eye Glyph Messages" document (work/raw_lines.json).
Trigrams follow the community's orthodox reading order: rows are paired, and
inside each pair the triangles alternate
    down:  top[i], top[i+1], bottom[i]
    up:    bottom[i+2], bottom[i+1], top[i+2]
Each triangle is a base-5 number (0-124); every value in the messages is 0-82.
"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
NAMES = ["E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5"]


def load_lines():
    with open(os.path.join(HERE, "raw_lines.json")) as f:
        raw = json.load(f)
    return {m["name"]: [l[:-1] for l in m["lines"]] for m in raw}


def pair_to_triangles(top, bot):
    """Return list of (digits, [(row,col),...]) triangles for one row pair."""
    out = []
    m = 0
    while True:
        if m % 2 == 0:
            i = 3 * m // 2
            cells = [(0, i), (0, i + 1), (1, i)]
        else:
            i = 3 * (m - 1) // 2
            cells = [(1, i + 2), (1, i + 1), (0, i + 2)]
        rows = (top, bot)
        if any(c >= len(rows[r]) for r, c in cells):
            break
        out.append(([int(rows[r][c]) for r, c in cells], cells))
        m += 1
    used = sum(len(o[1]) for o in out)
    assert used == len(top) + len(bot), (len(top), len(bot), used)
    return out


def trigrams(lines):
    vals = []
    for p in range(0, len(lines), 2):
        for d, _ in pair_to_triangles(lines[p], lines[p + 1]):
            vals.append(d[0] * 25 + d[1] * 5 + d[2])
    return vals


def load():
    lines = load_lines()
    return {n: trigrams(lines[n]) for n in NAMES}


def ascii32(seq):
    return "".join(chr(v + 32) for v in seq)


if __name__ == "__main__":
    msgs = load()
    for n in NAMES:
        s = msgs[n]
        print(n, len(s), len(set(s)), s[0], max(s), ascii32(s))
