"""Check every alternative reading in fronts.UNCERTAIN: does it change the
decoded message (methods 1-5)?  Prints one line per alternative."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import decode as D
import fronts as F

stub = lambda names, chunk, high, rank: (set(), [None] * 10, list(range(10)))

def matches():
    msg, _ = D.decode(m6=stub)
    return sum(a == b for a, b in zip(msg, D.KNOWN)), msg

base, bmsg = matches()
print(f"default readings: {base}/350")
for key, alts in F.UNCERTAIN.items():
    for i, alt in enumerate(alts[1:], 1):
        F.CHOICE[key] = i
        try:
            n, msg = matches()
            diff = [k for k, (a, b) in enumerate(zip(msg, bmsg)) if a != b]
            tag = "no change" if not diff else f"changes {len(diff)} letter(s) -> {n}/350"
        except ZeroDivisionError:
            tag = "no letters (cannot be ranked)"
        print(f"{key}: {alt!r:40} {tag}")
        F.CHOICE.pop(key)
