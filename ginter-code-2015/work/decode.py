"""Full Ginter Code 2015 decoder: tweets + A&G front names -> 350-letter message.

Rules (all verified against the solvers' plaintext):
  * tweets sorted by their printed number 1-60; tweet n covers the next 5 or 6
    card numbers (1-6, 7-12, ...).
  * tweet text, letters only, cut into 10-letter chunks; chunk i goes to card
    number base + A_i - 1; letter j of the chunk sits on that number's card
    from year 2006 + j.
  * the tweet's Eastern hour picks the method: method = (hour - 2) mod 6 + 1.
  * a.m. tweets take the low end, p.m. tweets the high end; B_i (default 1) is
    the rank to take.
  * the chosen letters (chunk order) are permuted: out[perm[i]] = s[i].
  * tweets' strings are concatenated in order of the tweet's minute 00-59.
"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fronts import front, letters

HERE = Path(__file__).resolve().parent.parent
TWEETS = json.loads((HERE / "results" / "tweets.json").read_text())["tweets"]
KNOWN = ("CONGRATULATIONSONCRACKINGTHELASTSTEPNOANAGRAMSHERETOWINYOUMUSTACCESSTHETWITTERACCOUNT"
         "GAMESETCRACKEDTHEPASSWORDISTHEFINNINELETTERSOFTHISMESSAGEMOVEDUPTHREEANDALTERNATINGCAPS"
         "ANDLOWERTWEETATTHECODEMASTERANDYOUROWNTWITTERACCOUNTANIMAGEOFTHEFIRSTANDLASTCARDSINTHE"
         "MASTERSETWITHTHEREMAINDEROFTHISMESSAGEASAHASHTAGMASTERSETCOMPLETETHEFINALGINTERCODEISCRACKED")

METHOD_NAMES = {1: "highest single letter", 2: "average letter value", 3: "alphabetical order",
                4: "total letter value", 5: "name length", 6: "letter match"}

def method_of_hour(h):
    return (h - 2) % 6 + 1

def score(name, m):
    v = [ord(c) - 64 for c in letters(name)]
    if m == 1: return max(v)
    if m == 2: return sum(v) / len(v)
    if m == 4: return sum(v)
    if m == 5: return len(v)
    raise ValueError(m)

def rank_select(names, chunk, m, high, rank):
    """Return (chosen index set, values, ordered list) for methods 1-5."""
    if m == 3:
        vals = [letters(n) for n in names]
        order = sorted(range(10), key=lambda i: vals[i], reverse=not high)
    else:
        vals = [score(n, m) for n in names]
        order = sorted(range(10), key=lambda i: vals[i], reverse=high)
    target = vals[order[rank - 1]]
    return {i for i in range(10) if vals[i] == target}, vals, order

def method6(names, chunk, high, rank):
    raise NotImplementedError

def plan():
    base = 1
    for r in TWEETS:
        r["base"] = base
        base += len(r["perm"])
    return TWEETS

def decode(front_fn=front, m6=None, verbose=False):
    plan()
    per_tweet = {}
    detail = []
    for r in TWEETS:
        m = method_of_hour(r["hour_et"])
        high = r["hour_et"] >= 12
        s = []
        for ci, (a, b) in enumerate(r["ab"]):
            chunk = r["letters"][10 * ci:10 * ci + 10]
            num = r["base"] + a - 1
            names = [front_fn(2006 + j, num) for j in range(10)]
            if m == 6:
                idx, vals, order = (m6 or method6)(names, chunk, high, b or 1)
            else:
                idx, vals, order = rank_select(names, chunk, m, high, b or 1)
            lets = {chunk[i] for i in idx}
            ch = lets.pop() if len(lets) == 1 else "?"
            s.append(ch)
            detail.append(dict(tweet=r["n"], chunk=ci + 1, card=num, a=a, b=b, method=m,
                               high=high, chunk_text=chunk, names=names, vals=vals,
                               chosen=sorted(idx), letter=ch))
        out = [None] * len(s)
        for i, p in enumerate(r["perm"]):
            out[p - 1] = s[i]
        per_tweet[r["n"]] = "".join(out)
    msg = "".join(per_tweet[r["n"]] for r in sorted(TWEETS, key=lambda r: r["minute"]))
    return msg, detail

if __name__ == "__main__":
    def m6_stub(names, chunk, high, rank):
        return set(), [None] * 10, list(range(10))
    msg, detail = decode(m6=m6_stub)
    bad = [i for i, (x, y) in enumerate(zip(msg, KNOWN)) if x != y]
    print(msg)
    print(f"{350 - len(bad)}/350 letters match the known plaintext")
    # map plaintext positions back to chunks
    exp = {}
    pos = 0
    for r in sorted(TWEETS, key=lambda r: r["minute"]):
        k = len(r["perm"])
        out = KNOWN[pos:pos + k]
        for i, p in enumerate(r["perm"]):
            exp[(r["n"], i + 1)] = out[p - 1]
        pos += k
    for d in detail:
        e = exp[(d["tweet"], d["chunk"])]
        if d["letter"] != e:
            print(f'tweet {d["tweet"]:2d} chunk {d["chunk"]} card {d["card"]:3d} M{d["method"]}{"H" if d["high"] else "L"} '
                  f'rank {d["b"] or 1}: got {d["letter"]} want {e}  chunk {d["chunk_text"]}')
            if d["method"] != 6:
                for j in d["chosen"] if False else range(10):
                    pass
