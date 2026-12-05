#!/usr/bin/env python3
"""Side experiment: no crib, only the word breaks.  Backtracking over dictionary words
for the 10 word slots; each word adds plugboard equations P(c_i) = S_i(P(p_i)) and is kept
only if bombe-style propagation finds no contradiction.
usage: python3 word_slots.py WORDLIST [topN]"""
import os, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from solve import A, CIPHERTEXT, SETTINGS, scrambler_sequence, pairs_of

words_file = sys.argv[1]
topn = int(sys.argv[2]) if len(sys.argv) > 2 else 3000
words = []
for line in open(words_file):
    w = line.split()[0].upper() if line.split() else ""
    if w.isalpha() and (len(w) > 1 or w in ("A", "I")):
        words.append(w)
    if len(words) >= topn:
        break
ct = [A.index(x) for x in CIPHERTEXT if x in A]
S = [s for _, s in scrambler_sequence(len(ct), **SETTINGS)]
slots, k = [], 0
for w in CIPHERTEXT.split():
    slots.append((k, w)); k += len(w)
cands = {}
for st, w in slots:
    # Enigma never maps a letter to itself: drop words with a letter equal to its ciphertext letter
    cands[st] = [x for x in words if len(x) == len(w) and all(a != b for a, b in zip(x, w))]


def add(P, i, p):
    """Add equation for position i with plaintext p; propagate.  Returns new P or None."""
    P = P[:]
    eqs = [(i, p)]
    # constraints: P(c) = S(P(p)) both directions; we keep a list of all equations to re-check
    return P, eqs


def consistent(eqlist):
    """Full propagation over the given (i, p, c) equations by trying all 26 values for one
    letter of each connected component (bombe test).  Returns True if some board fits."""
    edges = {}
    for i, p, c in eqlist:
        edges.setdefault(p, []).append((c, i)); edges.setdefault(c, []).append((p, i))
    seen = set()
    for root in edges:
        if root in seen:
            continue
        ok_any = False
        for v in range(26):
            P = [None] * 26
            P[root] = v
            if P[v] is not None and P[v] != root:
                continue
            P[v] = root
            stack, bad = [root, v], False
            comp = {root}
            while stack and not bad:
                x = stack.pop()
                for b, i in edges.get(x, []):
                    want = S[i][P[x]]
                    for y, z in ((b, want), (want, b)):
                        if P[y] is None:
                            if P[z] is not None and P[z] != y:
                                bad = True; break
                            P[y], P[z] = z, y
                            stack += [y, z]
                        elif P[y] != z:
                            bad = True; break
                    if bad:
                        break
                    comp.add(b)
            if not bad:
                ok_any = True
                seen |= comp
                break
        if not ok_any:
            return False
    return True


order = sorted(range(len(slots)), key=lambda j: -len(slots[j][1]))
found = []
t0 = time.time()
nodes = 0


def search(depth, eqs, chosen):
    global nodes
    if depth == len(order):
        found.append(dict(chosen)); print(" ".join(chosen[j] for j in range(len(slots))), flush=True)
        return
    j = order[depth]
    st, w = slots[j]
    for word in cands[st]:
        nodes += 1
        new = eqs + [(st + t, A.index(word[t]), ct[st + t]) for t in range(len(w))]
        if consistent(new):
            chosen[j] = word
            search(depth + 1, new, chosen)
            del chosen[j]


search(0, [], {})
print(f"top {topn} words: {len(found)} full sentences consistent, {nodes} nodes, {time.time()-t0:.0f}s")
