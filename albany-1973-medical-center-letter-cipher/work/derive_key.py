"""Derive the substitution key implied by the FBI plaintext for each transcription, check consistency,
and show what it forces in the 12 redacted (name) positions.  Writes results/key_tables.txt."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from transcription import JARL, KLAUS, MINE, FBI, DESC
from collections import defaultdict

out = []
def p(*a): out.append(" ".join(str(x) for x in a))

USER = "CONNIEHENLY"  # the user's 11-letter name

for name, T in (("MINE", MINE), ("JARL", JARL), ("KLAUS", KLAUS)):
    p("=" * 78); p("Transcription", name, ":", T[:19], T[19:40], T[40:])
    s2l = defaultdict(list); l2s = defaultdict(set)
    for i, (c, x) in enumerate(zip(T, FBI)):
        if x != "?" and c != ".":
            s2l[c].append((i + 1, x)); l2s[x].add(c)
    p("-- symbol -> letter(s) from the 39 FBI-decrypted positions (glyph numbers in brackets)")
    conflicts = 0
    for c in sorted(set(T) - {"."}, key=lambda c: T.index(c)):
        letters = sorted(set(x for _, x in s2l[c]))
        namepos = [i + 1 for i in range(12) if T[i] == c]
        tag = ""
        if len(letters) > 1: tag = "  <-- CONFLICT"; conflicts += 1
        if not letters: tag = "  (occurs only in the name)"
        p(f"  {c!r:5} -> {'/'.join(letters) or '?':6} known at {[g for g, _ in s2l[c]]}  name pos {namepos}{tag}")
    p(f"  symbols: {len(set(T) - {'.'})}, conflicts: {conflicts}")
    p("-- letter -> symbol(s) (homophones)")
    for x in sorted(l2s):
        p(f"  {x}: {' '.join(sorted(l2s[x]))}")
    p("-- name positions 1..12 under this key:")
    row = []
    for i in range(12):
        c = T[i]; letters = sorted(set(x for _, x in s2l[c]))
        row.append("/".join(letters) if letters else "?")
    p("  " + " ".join(f"{i+1}:{r}" for i, r in enumerate(row)))
    p("  reading: " + "".join(r if len(r) == 1 else "[" + r + "]" for r in row))
    # user's name: 11 letters vs 12 symbols; best alignment = drop one symbol
    p("-- user's 'CONNIE HENLY' (11 letters) against the 12 name symbols, dropping each symbol in turn:")
    for drop in range(12):
        syms = [T[i] for i in range(12) if i != drop]
        bad = []
        for k, (c, x) in enumerate(zip(syms, USER)):
            letters = set(y for _, y in s2l[c])
            if letters and x not in letters: bad.append(f"{c}={'/'.join(sorted(letters))}!={x}")
        if len(bad) <= 2:
            p(f"   drop symbol {drop+1} ({DESC[drop+1]}): {len(bad)} contradictions {bad}")

open(os.path.join(os.path.dirname(__file__), "..", "results", "key_tables.txt"), "w").write("\n".join(out) + "\n")
print("\n".join(out))
