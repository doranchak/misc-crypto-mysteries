"""How often do ordinary passages satisfy the criteria behind the Reddit claim?

E4 criterion (Mead): a sentence that, with spaces removed and punctuation kept,
  (a) has word breaks after characters 5, 9 and 20 (the points where the shared
      openings W2/W3 | E3 | E4 split from each other), and
  (b) has a punctuation mark at character 118 (E4 length minus the first trigram).
E1 criterion (Waite): a place where an 11-character string recurs exactly 28
  characters later (isomorph pair A1/A2 at E1 40 and 68), and
  (c) the text 58 characters after the first copy is a punctuation mark
      (so the passage ends exactly at E1's last trigram, index 98).
"""
import re, glob, os, json, sys
HERE = os.path.dirname(os.path.abspath(__file__))
PUNCT = set('.,;:!?')

def clean(raw):
    t = raw.replace('\r', '')
    t = re.sub(r'-\n\s*', '', t)            # join hyphenated line breaks
    t = re.sub(r'\[[^\]]{0,40}\]', '', t)    # editorial brackets
    t = re.sub(r'[0-9]+', ' ', t)            # footnote marks, page numbers
    t = re.sub(r'\s+', ' ', t)
    t = t.replace('—', ' ').replace('"', '').replace('“', '').replace('”', '')
    t = re.sub(r' ([.,;:!?])', r'\1', t)
    return t

def sentences(t):
    # sentence starts: after . ! ? followed by space and capital
    starts = [0] + [m.end() for m in re.finditer(r'[.!?] (?=[A-Z])', t)]
    for a, b in zip(starts, starts[1:] + [len(t)]):
        yield t[a:a+400]

def spaceless(s):
    out, breaks = [], set()
    for ch in s:
        if ch == ' ':
            breaks.add(len(out))
        else:
            out.append(ch)
    return ''.join(out), breaks

def word_breaks(s, brk):
    # a word break "after k chars": a space follows char k, or char k+1 is punctuation-free start of new word
    return brk

res = {}
for path in sorted(glob.glob(os.path.join(HERE, 'corpus', '*.txt'))):
    name = os.path.basename(path)
    t = clean(open(path, encoding='utf-8', errors='ignore').read())
    nsent = hitA = hitAB = 0; examples = []
    for s in sentences(t):
        sl, brk = spaceless(s)
        if len(sl) < 120: continue
        nsent += 1
        if {5, 9, 20} <= brk:
            hitA += 1
            if sl[117] in PUNCT:
                hitAB += 1
                if len(examples) < 4: examples.append(sl[:118])
    # E1 criterion
    sl, _ = spaceless(t)
    nwin = hitR = hitRC = 0; ex2 = []
    for p in range(len(sl) - 60):
        nwin += 1
        if sl[p:p+11] == sl[p+28:p+39] and sl[p].isalpha():
            hitR += 1
            if sl[p+58] in PUNCT:
                hitRC += 1
                if len(ex2) < 4: ex2.append(sl[p-8:p+59])
    res[name] = dict(chars=len(sl), sentences=nsent, breaks_5_9_20=hitA, plus_punct_118=hitAB,
                     windows=nwin, repeat11_at_28=hitR, plus_punct_end=hitRC, ex_E4=examples, ex_E1=ex2)
    print(name, json.dumps({k: v for k, v in res[name].items() if not k.startswith('ex')}))
    for e in examples: print('   E4-type:', e)
    for e in ex2: print('   E1-type:', e)
json.dump(res, open(os.path.join(HERE, 'claim_corpus_results.json'), 'w'), indent=1)
tot = {k: sum(r[k] for r in res.values()) for k in ['chars','sentences','breaks_5_9_20','plus_punct_118','windows','repeat11_at_28','plus_punct_end']}
print('TOTAL', tot)
