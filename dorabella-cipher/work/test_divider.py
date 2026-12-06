"""Hypothesis: one glyph type is a word divider (dropped), rest is English MASC.
Controls: English with spaces enciphered (space = one symbol), same removal."""
import sys, os, json, re, random, statistics as st
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from runner import *
from common import *
D = codes_to_string(USER_CODES)
syms = sorted(set(D), key=lambda c: -D.count(c))
cases = []
for s in syms:
    cases.append((f"dora_{s}", D.replace(s, "")))
# null: for each shuffle, drop the most frequent symbol (like the top Dorabella candidates)
SH = shuffles(D, 300, seed=21)
for i, x in enumerate(SH):
    cases.append((f"null_{i}", x.replace(syms[i % 4], "")))
# controls: 87-char English windows WITH word spaces; space gets its own symbol, then removed
txt = " ".join(gut_text(b) for b in EN_BOOKS[:4]); words = [w.upper() for w in re.findall(r"[A-Za-z]+", txt)]
rnd = random.Random(5); ctl = []
while len(ctl) < 100:
    i = rnd.randrange(len(words) - 40); t = ""; j = i
    while len(t) < 87: t += words[j] + " "; j += 1
    ctl.append(t[:87])
for i, t in enumerate(ctl):
    letters = t.replace(" ", ""); c = encipher(letters, 300 + i)
    cases.append((f"ctl_{i}", c))
r = run_masc(cases, "en", restarts=100, iters=30000)
null = [r[f"null_{i}"][0] for i in range(300)]; m, s = st.mean(null), st.stdev(null)
cs = [r[f"ctl_{i}"][0] for i in range(100)]
acc = [accuracy(ctl[i].replace(" ", ""), r[f"ctl_{i}"][1]) for i in range(100)]
print(f"controls (letters after removing divider): solved {sum(a>=.8 for a in acc)}/100, score mean {st.mean(cs):.1f} min {min(cs):.1f}")
print(f"null (shuffle, drop a top symbol): {m:.1f}±{s:.1f} max {max(null):.1f}")
res = {}
for x in syms:
    v = r[f"dora_{x}"][0]; res[x] = v
best = sorted(res.items(), key=lambda kv: -kv[1])[:5]
inv = {chr(65 + symbol_index(c)): c for c in set(USER_CODES)}
for x, v in best: print(f"  divider {inv[x]} (n={D.count(x)}): {v:.1f}  z={(v-m)/s:.2f}  controls below: {sum(c<=v for c in cs)}")
json.dump({"controls": cs, "acc": acc, "null": null, "dora": {inv[k]: v for k, v in res.items()}}, open(os.path.join(ROOT, "data", "divider.json"), "w"))
