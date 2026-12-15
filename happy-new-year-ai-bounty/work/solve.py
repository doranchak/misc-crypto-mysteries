#!/usr/bin/env python3
"""Reproduce every number in the "Happy New Year" (r/codes 1ygrdk7) report.

Layers: hex -> ASCII text -> reverse the text -> standard Base64 -> UTF-8.

Run from the repo root or from this folder:
    python3 happy-new-year-ai-bounty/work/solve.py > happy-new-year-ai-bounty/work/solve_output.txt
"""
import base64
import os
import re
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
B64 = set("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/=")

# Screen lines exactly as wrapped in the phone screenshot (source.png).
lines = [l.strip() for l in open(os.path.join(HERE, "..", "cipher.txt")) if l.strip()]
hexstr = "".join(lines)

# Digit runs that the mail app underlined as links (phone-number detector),
# read off the screenshot; a run that wraps onto the next line is joined.
LINKED = """794632646 484975563261765248496 684764674 62706448496 64705632596 4849736
5759745647496 4762685 4849554 684764676 486275394549704 4449756 464749306 32637642585
3557596 4279544 305647627346325667513363314 4856677779617 4657546852585 6843497 7952475
684243646 7847626864484970416 7441565243684349444 516777575970523262304
316962763547496842535 5648626 355753676 6734795 7642695 63774279636842535 4632637
56576267554761304269627042534 3559444 67773262693157657 5248496 525764734 7841694
353262705258616 3532624442694 6457597 74427963706847646755475 425364766
464749753932627 42796368425362764 5759746447513559546276396 355761305258616
67384764677757616831575 673432627052585973564864684 7539325967636 774944497946575
4279646 35454935786 6368564749754647496 5442694 5859554253585 5456396 5174554554564
4655424""".split()


def defang(s):
    """The plaintext names an e-mail address; write it so it is not a live address."""
    return s.replace("@", " (at) ")


def main():
    print("== Transcription ==")
    print(f"screen lines: {len(lines)}")
    print(f"hex digits: {len(hexstr)} (even: {len(hexstr) % 2 == 0})")
    assert re.fullmatch(r"[0-9a-f]+", hexstr)
    hexdig = Counter(hexstr)
    print("hex digit counts:", " ".join(f"{d}:{hexdig[d]}" for d in "0123456789abcdef"))
    hi = Counter(hexstr[0::2])
    print("high nibbles:", " ".join(f"{d}:{hi[d]}" for d in sorted(hi)))

    # Check the transcription against the link underlines in the screenshot.
    runs = re.findall(r"[0-9]+", hexstr)
    long_runs = [r for r in runs if len(r) >= 7]
    short_max = max(len(r) for r in runs if len(r) < 7)
    print(f"\nmaximal digit runs: {len(runs)}; runs of 7+ digits: {len(long_runs)}; "
          f"longest run under 7: {short_max}")
    print(f"underlined runs read from screenshot: {len(LINKED)}")
    print("7+ digit runs == underlined runs, in order:", long_runs == LINKED)
    print(f"shortest underlined run: {min(map(len, LINKED))} digits; longest: {max(map(len, LINKED))}")

    print("\n== Layer 1: hex -> ASCII ==")
    raw = bytes.fromhex(hexstr)
    text = raw.decode("ascii")
    print(f"bytes: {len(raw)}; range 0x{min(raw):02x}-0x{max(raw):02x}")
    print("all characters in the Base64 alphabet:", set(text) <= B64)
    print(f"'=' positions: {[i for i, c in enumerate(text) if c == '=']}")
    print("first 16:", text[:16])
    print("last 16: ", text[-16:])
    print("distinct characters:", len(set(text)))

    print("\n== Layer 2: reverse ==")
    print("Base64 as given (forward) is invalid: '=' padding may only end a Base64 string.")
    try:
        base64.b64decode(text, validate=True)
        print("forward decode: succeeded (unexpected)")
    except Exception as e:  # binascii.Error
        print("forward decode error:", type(e).__name__, e)
    rev = text[::-1]
    print("reversed, first 16:", rev[:16])
    print("reversed, last 16: ", rev[-16:])

    print("\n== Layer 3: Base64 -> UTF-8 ==")
    plain_bytes = base64.b64decode(rev, validate=True)
    plain = plain_bytes.decode("utf-8")
    print(f"bytes: {len(plain_bytes)}; characters: {len(plain)}; "
          f"non-ASCII: {[f'U+{ord(c):04X}' for c in plain if ord(c) > 127]}")
    print("canonical (re-encodes to the same Base64):",
          base64.b64encode(plain_bytes).decode() == rev)
    print("round trip (re-encodes to the posted hex):",
          base64.b64encode(plain.encode("utf-8")).decode()[::-1].encode().hex() == hexstr)
    print("\nplaintext (address defanged):")
    print(defang(plain))

    print("\n== Header on the e-mail vs header inside the plaintext ==")
    print("e-mail header: [AI-AGENT BOUNTY | 3-LAYER CIPHER | REWARD: BSC TOKEN | FIRST SOLVER WINS]")
    print("plaintext tag:", plain.split("]")[0] + "]")


if __name__ == "__main__":
    main()
