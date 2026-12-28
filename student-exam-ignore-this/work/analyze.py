"""Statistics of the transliterated exam page vs. real-language baselines.
Usage: python3.11 -I work/analyze.py results/transcription.txt <corpus_dir> results/stats.json"""
import sys, re, json, math, random, collections, unicodedata
trans, cdir, out = sys.argv[1:4]
lines = [l.split() for l in open(trans, encoding='utf-8') if l.strip() and not l.startswith('#')]
toks = [re.sub(r'[.,\-]', '', t) for l in lines for t in l]
toks = [t for t in toks if t and t != '[X]']
glyphs = ''.join(toks)

def runs(s):
    """lengths of maximal runs of one repeated symbol inside words"""
    r = []
    for w in s:
        i = 0
        while i < len(w):
            j = i
            while j < len(w) and w[j] == w[i]: j += 1
            r.append(j - i); i = j
    return r

def metrics(words):
    s = ''.join(words)
    c = collections.Counter(s); n = len(s)
    ic = sum(v*(v-1) for v in c.values()) / (n*(n-1))
    rr = runs(words)
    wc = collections.Counter(words)
    top = wc.most_common(1)[0]
    return {
        'tokens': len(words), 'types': len(wc), 'hapax': sum(1 for v in wc.values() if v == 1),
        'letters': n, 'distinct_symbols': len(c),
        'top_symbol': c.most_common(1)[0][0], 'top_symbol_share': c.most_common(1)[0][1] / n,
        'IC': ic,
        'runs_ge3_per_1000': 1000 * sum(1 for x in rr if x >= 3) / n,
        'max_run': max(rr),
        'top_word_share': top[1] / len(words),
        'top5_word_share': sum(v for _, v in wc.most_common(5)) / len(words),
        'mean_word_len': n / len(words),
        'top_final_symbol_share': collections.Counter(w[-1] for w in words).most_common(1)[0][1] / len(words),
        'one_symbol_words_share': sum(1 for w in words if len(w) == 1) / len(words),
        'adjacent_identical_words': sum(1 for a, b in zip(words, words[1:]) if a == b),
        'words_with_run_ge3': sum(1 for w in words if any(w[i] == w[i+1] == w[i+2] for i in range(len(w)-2))),
        'rank_profile': [v / n for _, v in c.most_common(8)],
    }

me = metrics(toks)
me['symbol_freq'] = collections.Counter(glyphs).most_common()
me['word_freq'] = collections.Counter(toks).most_common(40)
me['run_hist'] = sorted(collections.Counter(runs(toks)).items())
me['words_with_run_ge3_list'] = sorted({t for t in toks if re.search(r'(.)\1\1', t)})
me['word_len_hist'] = sorted(collections.Counter(len(t) for t in toks).items())
# word repeats immediately adjacent ("2Nz 2Nz")
flat = [re.sub(r'[.,\-]', '', t) for l in lines for t in l]
me['adjacent_repeats'] = [(flat[i], i) for i in range(len(flat)-1) if flat[i] == flat[i+1] and flat[i] != '[X]']

def clean_words(path):
    t = open(path, encoding='utf-8', errors='replace').read()
    a = t.find('*** START'); b = t.find('*** END')
    t = t[a:b] if a >= 0 and b > a else t
    t = t.split('\n', 1)[1] if '\n' in t else t
    t = unicodedata.normalize('NFC', t.lower())
    return re.findall(r"[^\W\d_]+", t)

langs = {'English': ['pg1342.txt', 'pg2701.txt', 'pg1661.txt', 'pg84.txt', 'pg98.txt', 'pg345.txt'],
         'German': ['pg22367.txt', 'pg2229.txt', 'pg5323.txt'],
         'Polish': ['pg31536.txt', 'pg27081.txt']}
random.seed(1)
base = {}
N = len(toks)
for lang, files in langs.items():
    words = []
    for f in files: words += clean_words(f'{cdir}/{f}')
    samples = []
    for _ in range(300):
        i = random.randrange(0, len(words) - N)
        samples.append(metrics(words[i:i+N]))
    keys = [k for k in samples[0] if isinstance(samples[0][k], (int, float))]
    base_rank = [sum(sm['rank_profile'][r] for sm in samples) / len(samples) for r in range(8)]
    base[lang] = {k: {'mean': sum(s[k] for s in samples)/len(samples),
                      'min': min(s[k] for s in samples), 'max': max(s[k] for s in samples)} for k in keys}
    base[lang]['corpus_words'] = len(words)
    base[lang]['rank_profile'] = base_rank
json.dump({'page': me, 'baselines': base, 'n_tokens': N}, open(out, 'w'), indent=1, ensure_ascii=False)
show = ['tokens','types','hapax','letters','distinct_symbols','top_symbol_share','IC','runs_ge3_per_1000','max_run','top_word_share','top5_word_share','mean_word_len','top_final_symbol_share','one_symbol_words_share','adjacent_identical_words','words_with_run_ge3']
print(f"{'metric':20s} {'page':>8s} " + ' '.join(f'{l:>22s}' for l in base))
for k in show:
    row = f"{k:20s} {me[k]:8.3f} " if isinstance(me[k], float) else f"{k:20s} {me[k]:8d} "
    for l in base:
        b = base[l][k]; row += f"  {b['mean']:7.3f} [{b['min']:.3f}-{b['max']:.3f}]"
    print(row)
print('top symbol', me['top_symbol'], 'symbol freq', me['symbol_freq'][:12])
print('word freq', me['word_freq'][:15])
print('run hist', me['run_hist'])
print('adjacent repeats', me['adjacent_repeats'])
