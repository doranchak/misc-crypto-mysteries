#!/usr/bin/env python3
"""Parse the transcription, decode it, and re-derive the key from the ciphertext alone.

Usage: python3 analyze.py            (writes ../results.json)
Quadgram file: english_quadgrams.txt next to this script, or QUADGRAMS env var.
"""
import json, math, os, random, re, sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
ALPHA = "ABCDEFGHIKLMNOPQRSTUWXYZ"          # 24 letters: I=J, U=V (as in the letter)
KEY = {2 * (i + 1): c for i, c in enumerate(ALPHA)}
KEY[50] = "&"

TOK = re.compile(r"\{[^}]*\}|\[\.\.\.\]|\S+")


def parse(path):
    pages, cur = [], None
    for raw in open(path, encoding="utf-8"):
        line = raw.rstrip("\n")
        if not line.strip() or line.startswith("#"):
            continue
        if line.startswith("page "):
            num, label = line[5:].split("|", 1)
            cur = {"page": num.strip(), "label": label.strip(), "head": [], "lines": []}
            pages.append(cur)
        elif line.startswith("@ "):
            cur["head"].append(line[2:])
        else:
            n, body = line.split("|", 1)
            cur["lines"].append({"n": int(n), "tokens": TOK.findall(body.strip())})
    return pages


def group_items(tok):
    """A number group like 30.34.28.36'. -> list of (value|None, flags)."""
    out = []
    for part in tok.split("."):
        if part == "":
            continue
        apo = part.endswith("'") or "'" in part
        part = part.replace("'", "")
        doubt = part.endswith("?")
        part = part.rstrip("?")
        if part == "" or part == "?":
            out.append({"v": None, "apo": apo, "doubt": True})
        elif part == "[...]":
            out.append({"v": None, "lost": True})
        else:
            out.append({"v": int(part), "apo": apo, "doubt": doubt})
    return out


def decode_line(tokens):
    """Return list of items: ('num', v, letter, flags) / ('clear', text) / ('dash',) / ('punct', p) / ('lost',)."""
    items = []
    for t in tokens:
        if t == "-":
            items.append({"k": "dash"})
        elif t in {",", ";", "."}:
            items.append({"k": "punct", "t": t})
        elif t.startswith("{"):
            items.append({"k": "clear", "t": t[1:-1]})
        elif t == "[...]":
            items.append({"k": "lost"})
        else:
            # groups can embed [...] e.g. 14.28.[...]
            for part in re.split(r"(\[\.\.\.\])", t):
                if part == "[...]":
                    items.append({"k": "lost"})
                    continue
                for g in group_items(part):
                    if g.get("lost"):
                        items.append({"k": "lost"})
                        continue
                    v = g["v"]
                    if v is None:
                        items.append({"k": "num", "v": None, "p": "?", "doubt": True})
                        continue
                    p = KEY.get(v, "") if v % 2 == 0 else ""
                    items.append({"k": "num", "v": v, "p": p, "null": v % 2 == 1,
                                  "doubt": g["doubt"], "apo": g["apo"]})
    return items


def render(items):
    """Plain reading text of one line: cipher letters upper case, clear words in lower/original."""
    s = []
    for it in items:
        k = it["k"]
        if k == "num":
            if it["v"] is None:
                s.append("?")
            elif not it["null"]:
                s.append(" & " if it["p"] == "&" else it["p"])
            if it.get("apo"):
                s.append("'")
        elif k == "dash":
            s.append(" ")
        elif k == "punct":
            s.append(it["t"] + " ")
        elif k == "clear":
            s.append(" " + it["t"] + " ")
        elif k == "lost":
            s.append(" [...] ")
    return re.sub(r"\s+", " ", "".join(s)).strip()


def word_groups(pages):
    """Cipher words = maximal runs of numbers between dashes / clear words / damage, joined across line ends."""
    words, cur = [], []
    for pg in pages:
        for ln in pg["lines"]:
            for it in ln["items"]:
                if it["k"] == "num" and it["v"] is not None:
                    cur.append(it["v"])
                elif it["k"] == "num":
                    cur.append(None)
                else:
                    if it["k"] in ("dash", "clear", "lost") and cur:
                        words.append(cur)
                        cur = []
        # page break: keep running (words do run over pages, e.g. MET / FOR)
    if cur:
        words.append(cur)
    return words


def load_quadgrams():
    path = os.environ.get("QUADGRAMS") or os.path.join(HERE, "english_quadgrams.txt")
    if not os.path.exists(path):
        alt = os.path.expanduser("~/Backups/english_quadgrams.txt")
        path = alt if os.path.exists(alt) else path
    counts = {}
    for line in open(path):
        q, c = line.split()
        q = q.replace("J", "I").replace("V", "U")
        counts[q] = counts.get(q, 0) + int(c)
    tot = sum(counts.values())
    floor = math.log10(0.01 / tot)
    return {q: math.log10(c / tot) for q, c in counts.items()}, floor


def score(text, qg, floor):
    return sum(qg.get(text[i:i + 4], floor) for i in range(len(text) - 3))


def hillclimb(symbols, qg, floor, restarts=12, iters=8000, seed=1):
    """Monoalphabetic hill climber over the even-number stream (word breaks dropped).

    The key is a permutation (24 symbols -> 24 letters); moves swap two symbols' letters.
    Nothing about the number order is assumed: the first restart starts from a frequency guess,
    the others from random permutations."""
    rng = random.Random(seed)
    syms = sorted(set(symbols))
    freq = Counter(symbols)
    english = "ETAOINSRHLDCUMFPGWYBKXQZ"
    best_overall = (-1e18, None)
    for r in range(restarts):
        if r == 0:
            order = sorted(syms, key=lambda s: -freq[s])
            key = {s: english[i] for i, s in enumerate(order)}
        else:
            perm = list(ALPHA)
            rng.shuffle(perm)
            key = dict(zip(syms, perm))
        sc = score("".join(key[x] for x in symbols), qg, floor)
        stale = 0
        for _ in range(iters):
            a, b = rng.sample(syms, 2)
            key[a], key[b] = key[b], key[a]
            s2 = score("".join(key[x] for x in symbols), qg, floor)
            if s2 > sc:
                sc, stale = s2, 0
            else:
                key[a], key[b] = key[b], key[a]
                stale += 1
            if stale > 1500:
                break
        if sc > best_overall[0]:
            best_overall = (sc, dict(key))
    return best_overall


def main():
    pages = parse(os.path.join(HERE, "transcription.txt"))
    for pg in pages:
        for ln in pg["lines"]:
            ln["items"] = decode_line(ln["tokens"])
            ln["plain"] = render(ln["items"])

    nums = [it["v"] for pg in pages for ln in pg["lines"] for it in ln["items"]
            if it["k"] == "num" and it["v"] is not None]
    cnt = Counter(nums)
    evens = [v for v in nums if v % 2 == 0]
    odds = [v for v in nums if v % 2 == 1]

    # Parity vs position inside cipher words (word = run between dashes / clear words)
    words = [w for w in word_groups(pages) if all(v is not None for v in w)]
    pos = {"first": [0, 0], "middle": [0, 0], "last": [0, 0], "only": [0, 0]}   # [odd, even]
    for w in words:
        for i, v in enumerate(w):
            k = "only" if len(w) == 1 else "first" if i == 0 else "last" if i == len(w) - 1 else "middle"
            pos[k][v % 2 == 0] += 1
    # Odd numbers adjacent: how often does an odd follow an odd?
    odd_after_odd = sum(1 for w in words for a, b in zip(w, w[1:]) if a % 2 and b % 2)
    pairs = sum(1 for w in words for a, b in zip(w, w[1:]))

    def ioc(seq):
        c = Counter(seq)
        n = len(seq)
        return sum(x * (x - 1) for x in c.values()) / (n * (n - 1)) if n > 1 else 0

    # Even stream (cipher-only, for the solver); "&" (50) kept as its own symbol
    stream = [v for v in nums if v % 2 == 0]
    qg, floor = load_quadgrams()
    solver_syms = [v for v in stream if v != 50]
    sc, key = hillclimb(solver_syms, qg, floor)
    true_sc = score("".join(KEY[v] for v in solver_syms), qg, floor)
    agree = sum(1 for s, c in key.items() if KEY[s] == c)
    solved_key = {str(s): key[s] for s in sorted(key)}
    solved_text_ok = sum(1 for v in solver_syms if key[v] == KEY[v]) / len(solver_syms)

    # Letter frequencies of the decoded even stream
    letters = Counter(KEY[v] for v in stream)

    res = {
        "pages": [{"page": pg["page"], "label": pg["label"], "head": pg["head"],
                   "lines": [{"n": ln["n"], "tokens": ln["tokens"], "plain": ln["plain"]} for ln in pg["lines"]]}
                  for pg in pages],
        "stats": {
            "numbers": len(nums), "distinct": len(cnt), "evens": len(evens), "odds": len(odds),
            "odd_share": round(len(odds) / len(nums), 4),
            "distinct_even": len(set(evens)), "distinct_odd": len(set(odds)),
            "counts": {str(k): cnt[k] for k in sorted(cnt)},
            "ioc_all": round(ioc(nums), 4), "ioc_even": round(ioc(evens), 4),
            "position_parity": {k: {"odd": v[0], "even": v[1]} for k, v in pos.items()},
            "odd_after_odd": odd_after_odd, "adjacent_pairs": pairs,
            "cipher_words": len(words),
            "letter_counts": dict(letters.most_common()),
        },
        "solver": {"score": round(sc, 1), "true_score": round(true_sc, 1), "symbols": len(set(solver_syms)), "agree": agree,
                   "stream_len": len(solver_syms), "text_agreement": round(solved_text_ok, 4),
                   "key": solved_key},
        "key": {str(k): v for k, v in sorted(KEY.items())},
    }
    out = os.path.join(HERE, "..", "results.json")
    json.dump(res, open(out, "w"), indent=1)
    s = res["stats"]
    print("numbers", s["numbers"], "distinct", s["distinct"], "odd share", s["odd_share"],
          "distinct even/odd", s["distinct_even"], s["distinct_odd"])
    print("IoC all", s["ioc_all"], "even-only", s["ioc_even"])
    print("position parity", s["position_parity"], "odd-after-odd", odd_after_odd, "/", pairs)
    print("solver: score", res["solver"]["score"], "true-key score", res["solver"]["true_score"], "symbols", res["solver"]["symbols"],
          "agree with sequential key", agree, "text agreement", res["solver"]["text_agreement"])
    for pg in pages:
        print("== page", pg["page"])
        for ln in pg["lines"]:
            print(f'{ln["n"]:2d} {ln["plain"]}')


if __name__ == "__main__":
    main()
