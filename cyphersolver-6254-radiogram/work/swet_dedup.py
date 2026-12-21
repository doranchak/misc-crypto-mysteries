"""Make de-duplicated working copies of transcripts whose sheet repeats a run of groups
(an operator or copyist writing the same k groups twice in a row, k = 1..15).

The transcripts in swet_open/transcripts/ stay as written on the sheet; the copies go to
swet_open/variants/<id>.txt with a comment naming every run removed. Only copies that move
the body-group count towards the indicated length are kept.

usage: python3 swet_dedup.py [ids...]     (default: every transcript)
"""
import re
import sys
from pathlib import Path

import swet
import swet_batch as sb

HERE = Path(__file__).resolve().parent
OPEN = HERE.parent / "swet_open"
TR, VAR = OPEN / "transcripts", OPEN / "variants"


def tokens(text):
    out = []
    for line in text.splitlines():
        m = re.match(r"L\d+:(.*)", line)
        if m:
            out += m.group(1).split("#")[0].split()
    return out


def dedup(toks, kmax=15):
    removed = []
    changed = True
    while changed:
        changed = False
        for k in range(kmax, 0, -1):
            for i in range(len(toks) - 2 * k + 1):
                a, b = toks[i:i + k], toks[i + k:i + 2 * k]
                if a == b and all(re.fullmatch(r"\d{5}", t) and not t.startswith("000") for t in a):
                    removed.append((i + k, " ".join(b)))
                    toks = toks[:i + k] + toks[i + 2 * k:]
                    changed = True
                    break
            if changed:
                break
    return toks, removed


def gap(body):
    """Distance between body-group count and the nearest indicated length."""
    if len(body) < 14:
        return 99
    ind = swet.indicators(body)
    best = 99
    for c in (ind["c"], ind["e"], ind["b"]):
        if "?" in c or not 100 <= int(c) <= 998:
            continue
        best = min(best, abs(len(body) - sb.expected_groups(int(c))[0]))
    return best


def main(ids):
    VAR.mkdir(exist_ok=True)
    paths = [TR / f"{i}.txt" for i in ids] if ids else sorted(TR.glob("*.txt"))
    for p in paths:
        text = p.read_text(encoding="utf-8")
        toks = tokens(text)
        new, removed = dedup(toks)
        if not removed:
            continue
        meta = [l for l in text.splitlines() if l.startswith("meta:")]
        body = "\n".join(f"L{k // 6 + 1:02d}: " + " ".join(new[k:k + 6]) for k in range(0, len(new), 6))
        note = "\n".join(f"# removed repeat at token {i}: {r}" for i, r in removed)
        out = VAR / p.name
        out.write_text("\n".join(meta) + f"\n# working copy of transcripts/{p.name}, repeats removed (swet_dedup.py)\n"
                       + note + "\n" + body + "\n", encoding="utf-8")
        g0, g1 = gap(sb.parse(p)["body"]), gap(sb.parse(out)["body"])
        if g1 >= g0:
            out.unlink()
            print(f"{p.stem}: {len(removed)} repeat(s) removed, no better fit ({g0} -> {g1}); dropped")
        else:
            print(f"{p.stem}: {len(removed)} repeat(s) removed, fit {g0} -> {g1}: {[r for _, r in removed]}")


if __name__ == "__main__":
    main(sys.argv[1:])
