"""Is there any structure behind the three per-line alphabets?

Tests the solved plain->cipher pairs of each line against:
  - one key for all three lines
  - Caesar and affine (c = a*p + b mod 26)
  - QWERTY-based maps (alphabet <-> keyboard order, with any offset)
  - keyword alphabets built from the top-50k English words, Quagmire I, II and
    III style, tail starting at A or after the last keyword letter, every
    offset 0..25 (about 15.6 million keys per line)
  - all three lines being offsets of ONE mixed alphabet (checked directly)
Prints match counts only.  A real key family would give every pair.

Run:  /opt/homebrew/bin/python3.11 -I work/key_families.py   (from the report folder)
"""
import json, os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
A = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
Q = "QWERTYUIOPASDFGHJKLZXCVBNM"

PAIRS = {  # plain -> cipher, from the readings
    1: dict(zip("IHOPEVDNTRG", "DJBOMFLWENQ")),
    2: dict(zip("IFHAVENTSROUG", "CTHZDGBSWYAXM")),
    3: dict(zip("HOPEYUNJDTCIR", "TQWCJYVAUOSLK")),
}


def idx(s):
    return np.array([A.index(c) for c in s])


def keyed(word, tail_after_last):
    seen = []
    for c in word.upper():
        if c in A and c not in seen:
            seen.append(c)
    if not seen:
        return None
    start = (A.index(seen[-1]) + 1) if tail_after_last else 0
    for k in range(26):
        c = A[(start + k) % 26]
        if c not in seen:
            seen.append(c)
    return "".join(seen)


def main():
    out = {}
    # --- one key for all lines?
    conflicts = []
    for p in A:
        cs = {n: PAIRS[n][p] for n in PAIRS if p in PAIRS[n]}
        if len(set(cs.values())) > 1:
            conflicts.append(f"{p}: " + ", ".join(f"line{n}->{c}" for n, c in cs.items()))
    print("plain letters enciphered differently on different lines:", len(conflicts))
    for c in conflicts:
        print("  ", c)
    out["cross_line_conflicts"] = conflicts

    for n, pairs in PAIRS.items():
        P = idx("".join(pairs)); C = idx("".join(pairs.values()))
        res = {"pairs": len(pairs)}
        # Caesar / affine
        best = 0
        for a in range(1, 26, 2):
            if a == 13:
                continue
            for b in range(26):
                best = max(best, int(((a * P + b) % 26 == C).sum()))
        res["affine_best"] = best
        shifts = sorted(set(((C - P) % 26).tolist()))
        res["caesar_shifts_seen"] = shifts
        # QWERTY families: c = F2[(pos_F1(p) + s)] for F1, F2 in {ABC, QWERTY}
        qb = 0
        for f1 in (A, Q):
            for f2 in (A, Q):
                if f1 == f2 == A:
                    continue
                for s in range(26):
                    m = sum(f2[(f1.index(p) + s) % 26] == c for p, c in pairs.items())
                    qb = max(qb, m)
        res["qwerty_best"] = qb
        out[f"line{n}"] = res
        print(f"line {n}: {len(pairs)} pairs; affine best {best}; "
              f"distinct Caesar shifts {len(shifts)}; QWERTY-family best {qb}")

    # --- keyword alphabets
    words = []
    with open(os.path.join(HERE, "count_1w_top50k.txt")) as f:
        for line in f:
            words.append(line.split()[0])
    keys = set()
    for w in words:
        for t in (False, True):
            k = keyed(w, t)
            if k:
                keys.add(k)
    keys = sorted(keys)
    K = np.array([[A.index(c) for c in k] for k in keys])          # K[j, i] = letter at slot i
    Kpos = np.argsort(K, axis=1)                                     # Kpos[j, letter] = slot
    print(f"keyword alphabets: {len(keys)} distinct (from {len(words)} words, 2 tail rules)")
    for n, pairs in PAIRS.items():
        P = idx("".join(pairs)); C = idx("".join(pairs.values()))
        best = {}
        for s in range(26):
            # Quagmire II: plain straight, cipher keyed:  c = K[(p + s)]
            m2 = (K[:, (P + s) % 26] == C).sum(1)
            # Quagmire I: plain keyed, cipher straight:   c = (posK(p) + s)
            m1 = (((Kpos[:, P] + s) % 26) == C).sum(1)
            # Quagmire III: both keyed with same alphabet: c = K[posK(p) + s]
            m3 = (np.take_along_axis(K, (Kpos[:, P] + s) % 26, 1) == C).sum(1)
            for name, m in (("QII", m2), ("QI", m1), ("QIII", m3)):
                j = int(m.argmax())
                if int(m[j]) > best.get(name, (0,))[0]:
                    best[name] = (int(m[j]), keys[j], s)
        out[f"line{n}"]["keyword_best"] = {k: list(v) for k, v in best.items()}
        print(f"line {n}: keyword best " +
              "; ".join(f"{k} {v[0]}/{len(pairs)}" for k, v in best.items()))

    # null control: random partial substitutions of the same sizes
    rng = np.random.default_rng(1)
    nulls = {}
    for size in (11, 13):
        maxes = []
        for t in range(30):
            P = rng.choice(26, size, replace=False); C = rng.choice(26, size, replace=False)
            m = 0
            for s in range(26):
                m = max(m, int((K[:, (P + s) % 26] == C).sum(1).max()),
                        int((((Kpos[:, P] + s) % 26) == C).sum(1).max()),
                        int((np.take_along_axis(K, (Kpos[:, P] + s) % 26, 1) == C).sum(1).max()))
            maxes.append(m)
        nulls[size] = maxes
        print(f"null control, {size} random pairs x30: best keyword match "
              f"min {min(maxes)} median {sorted(maxes)[15]} max {max(maxes)}")
    out["keyword_null"] = {str(k): v for k, v in nulls.items()}

    # --- offsets of one mixed alphabet?  c = M[pos_M(p) + s_line]  ->  the map
    # p -> c is a power of one 26-cycle: no fixed points unless s = 0.
    fixed = {n: [p for p, c in PAIRS[n].items() if p == c] for n in PAIRS}
    print("fixed points (plain = cipher):", fixed)
    out["fixed_points"] = fixed
    # Unknown mixed alphabet M, line keys differ only by an offset:
    #   Quagmire II  c = M[p + s]       ->  L_b(x) = L_a(x + d)
    #   Quagmire I   c = pos_M(p) + s   ->  L_b(x) = L_a(x) + d
    rel = {}
    for a in PAIRS:
        for b in PAIRS:
            if a >= b:
                continue
            best2 = best1 = (0, 0, None)
            for d in range(26):
                tot = agree = 0
                for p, c in PAIRS[b].items():
                    q = A[(A.index(p) + d) % 26]
                    if q in PAIRS[a]:
                        tot += 1; agree += PAIRS[a][q] == c
                if agree > best2[0] or (agree == best2[0] and tot > best2[1]):
                    best2 = (agree, tot, d)
                tot = agree = 0
                for p, c in PAIRS[b].items():
                    if p in PAIRS[a]:
                        tot += 1; agree += A[(A.index(PAIRS[a][p]) + d) % 26] == c
                if agree > best1[0] or (agree == best1[0] and tot > best1[1]):
                    best1 = (agree, tot, d)
            rel[f"{a}-{b}"] = {"QII_shift_plain": best2, "QI_shift_cipher": best1}
            print(f"lines {a},{b}: best plain-offset agreement {best2[0]}/{best2[1]} (d={best2[2]}), "
                  f"best cipher-offset agreement {best1[0]}/{best1[1]} (d={best1[2]})")
    out["offset_relations"] = rel
    with open(os.path.join(ROOT, "results", "key_families.json"), "w") as f:
        json.dump(out, f, indent=1)


if __name__ == "__main__":
    main()
