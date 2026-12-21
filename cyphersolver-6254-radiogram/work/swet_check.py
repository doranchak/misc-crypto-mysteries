"""Quick structural check of a SWET transcription (no decoding, no language model).

usage: python3 work/swet_check.py swet_open/transcripts/<id>.txt [...]

Prints: opener, body groups (counters removed), counters found, the early indicator
(digit 3 of body groups 1-10) and the late indicator (the two groups before the last),
read through the decimal table as order/length, the length's expected body size and
the difference. A clean SWET transcription normally has early order == late order,
early length == late length, and delta 0 (or a known lost group). Disagreement points
to a misread digit in the indicator positions or a missed/extra group.
"""
import sys

import swet
import swet_batch as sb


def check(path):
    p = sb.parse(path)
    if p is None:
        return f"{path}: no groups"
    body = p["body"]
    out = [f"{path}", f"  opener {p['opener']}  body groups {len(body)}  counters {[c for _, c in p['counters']]}"]
    if len(body) < 14:
        out.append("  too short for indicators")
        return "\n".join(out)
    ind = swet.indicators(body)
    out.append(f"  early digits {ind['early']} -> order {ind['a']} length {ind['c']}")
    out.append(f"  late groups {body[-3]} {body[-2]} -> length {ind['e']} order {ind['b']}   last group {body[-1]}")
    for lab in ("c", "e"):
        L = ind[lab]
        if L.isdigit() and 40 <= int(L) <= 998:
            exp, fill = sb.expected_groups(int(L))
            ok = fill == 0 or body[-1].endswith("0" * fill)
            out.append(f"  length {L} ({lab}): expects {exp} body groups, fill {fill} "
                       f"({'last group ends ok' if ok else 'last group does not end in the fill zeros'}); delta {len(body) - exp:+d}")
    agree_o = ind["a"] == ind["b"]
    agree_l = ind["c"] == ind["e"]
    out.append(f"  orders agree: {agree_o}   lengths agree: {agree_l}   code in bank: {ind['a'] in sb.BANK or ind['b'] in sb.BANK}")
    unk = sum(f.count('?') for f in body)
    out.append(f"  unknown digits: {unk}")
    return "\n".join(out)


if __name__ == "__main__":
    for a in sys.argv[1:]:
        print(check(a))
