"""SWET (Berlin-Moscow 1921) decoder, reimplemented from the published description
in dbourdeau/cyphersolver targets/swet1921 (NOTES.md, replay.py; key recovered by
Craig Vander Galien with OpenAI Codex, MIT licence).

Pipeline (NOTES.md "How to read the files"):
  1. set aside the opening group;
  2. (field edits, if any, are applied by the caller);
  3. remove digit 3 of each of the first ten body groups (early indicator) and the two
     groups before the last (late indicator); keep the last group; strip the fill;
  4. write the digits down the columns in the recorded order, read across, pair;
  5. substitute with the frozen 98-cell table (00 and 61 open).
"""
import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE.parent / "src" / "swet1921"


def load_key(path=SRC / "key.tsv"):
    rows = csv.DictReader(path.read_text(encoding="utf-8").splitlines(), delimiter="\t",
                          quoting=csv.QUOTE_NONE)
    return {r["pair"]: r["text"] for r in rows}


def load_pool(path=SRC / "pool.tsv"):
    out = {}
    for r in csv.DictReader(path.read_text(encoding="utf-8").splitlines(), delimiter="\t"):
        out[r["code"]] = [int(x) for x in r["order"].split()]
    return out


def load_decimal(path=SRC / "decimal.txt"):
    table = {}
    for digit, line in enumerate(path.read_text().split("\n")):
        for pair in line.split():
            table[pair] = str(digit)
    return table


KEY = load_key()
POOL = load_pool()
DEC = load_decimal()


def read_groups(path):
    toks = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        line = line.split("#", 1)[0]
        toks += line.split()
    return toks


def quintet(q):
    """Two decimal pairs then a literal digit -> 3-digit number (or ? if unknown)."""
    a = DEC.get(q[0:2], "?") if "?" not in q[0:2] else "?"
    b = DEC.get(q[2:4], "?") if "?" not in q[2:4] else "?"
    return a + b + q[4]


def indicators(body):
    early = "".join(g[2] for g in body[:10])
    late = body[-3] + body[-2]
    return dict(early=early, late=late,
                a=quintet(early[:5]), c=quintet(early[5:]),
                e=quintet(late[:5]), b=quintet(late[5:]))


def stream(body):
    """Payload digit stream (list of (digit, address))."""
    seq = []
    n = len(body)
    for i, g in enumerate(body):
        if i in (n - 3, n - 2):
            continue
        for d, c in enumerate(g, 1):
            if i < 10 and d == 3:
                continue
            seq.append((c, f"{i+1}.{d}"))
    return seq


def invert(seq, order, fill):
    width = len(order)
    seq = seq[: len(seq) - fill] if fill else list(seq)
    size = len(seq)
    row = [None] * size
    positions = [i for col in order for i in range(col, size, width)]
    assert len(positions) == size
    for pos, item in zip(positions, seq):
        row[pos] = item
    return row


def pairs_of(row):
    out = []
    for i in range(0, len(row) - 1, 2):
        (a, x), (b, y) = row[i], row[i + 1]
        p = a + b
        out.append((p, KEY.get(p, "?") if "?" not in p else "?", x, y))
    return out


def decode(body, order, fill):
    row = invert(stream(body), order, fill)
    return pairs_of(row)


if __name__ == "__main__":
    toks = read_groups(sys.argv[1])
    opener, body = toks[0], toks[1:]
    ind = indicators(body)
    print("opener", opener, "body groups", len(body))
    print("indicators", ind)
    code = ind["a"]
    st = stream(body)
    print("payload digits", len(st))
