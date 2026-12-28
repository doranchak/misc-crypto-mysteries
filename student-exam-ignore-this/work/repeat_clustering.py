"""Do repeated 'words' cluster near each other (u/GabenIsReal's observation)?  Mean gap (in words)
between successive copies of the same word, page vs 20,000 random shuffles of the same words; same
test on 300 English 237-word passages for comparison.  Usage: analyze-style args."""
import sys, re, random, json
trans, cdir, out = sys.argv[1:4]
lines = [l.split() for l in open(trans, encoding='utf-8') if l.strip() and not l.startswith('#')]
toks = [re.sub(r'[.,\-]', '', t) for l in lines for t in l]
toks = [t for t in toks if t and t != '[X]']
def mean_gap(ws):
    last, gaps = {}, []
    for i, w in enumerate(ws):
        if w in last: gaps.append(i - last[w])
        last[w] = i
    return sum(gaps) / len(gaps) if gaps else float('nan')
def z_score(ws, n=2000, rnd=random.Random(3)):
    g = mean_gap(ws); sh = []
    w2 = ws[:]
    for _ in range(n):
        rnd.shuffle(w2); sh.append(mean_gap(w2))
    m = sum(sh)/n; sd = (sum((x-m)**2 for x in sh)/n) ** .5
    p = sum(1 for x in sh if x <= g) / n
    return g, m, sd, p
g, m, sd, p = z_score(toks, 20000)
print(f'page: mean gap {g:.1f} words, shuffled {m:.1f} +- {sd:.1f}, p(shuffle <= page) = {p:.4f}')
words = []
t = open(f'{cdir}/pg1342.txt', encoding='utf-8', errors='replace').read().lower()
words = re.findall(r"[a-z]+", t)
rnd = random.Random(5); ps = []; ratios = []
for _ in range(300):
    i = rnd.randrange(0, len(words) - len(toks)); ws = words[i:i+len(toks)]
    gg, mm, ss, pp = z_score(ws, 300, rnd); ps.append(pp); ratios.append(gg/mm)
ps.sort(); ratios.sort()
print(f'English (Pride and Prejudice) 237-word passages: median gap ratio {ratios[150]:.2f}, median p {ps[150]:.3f}, share with p<0.01: {sum(1 for x in ps if x < 0.01)/300:.2f}')
json.dump({'page_mean_gap': g, 'shuffled_mean': m, 'shuffled_sd': sd, 'p': p, 'page_ratio': g/m,
           'english_median_ratio': ratios[150], 'english_median_p': ps[150], 'english_share_p_lt_0.01': sum(1 for x in ps if x < 0.01)/300},
          open(out, 'w'), indent=1)
