"""Extract the InDesign placeholder (pseudo-Latin) words from the text layer of a Danish
design guide that is full of them: mim.dk/media/ybrnfkwy/mim_designguide_nov2023.pdf
(pdftotext output given as argv[1]). Lines with Danish letters, digits or Danish/design
words are dropped; what remains is almost entirely filler."""
import sys, re, collections, json
lines = open(sys.argv[1], encoding='utf-8', errors='replace').read().split('\n')
dan = set('og er der til med af den det en som kan ikke skal logo farver brug udarbejdet eller ved fra har vores hvor bruges altid typografi koncept billede kvadratisk fastlagt farve sort hvid mim tekst side design guide eks se format layout pdf www dk cmyk rgb pms font fonts regular bold light medium italic ministeriet miljø fødevareministeriet styrelse logoet brugen eksempel eksempler'.split())
fill = []
for l in lines:
    if re.search('[æøåÆØÅ0-9@/]', l):
        continue
    ws = re.findall(r"[A-Za-z]+", l)
    if not ws or any(w.lower() in dan for w in ws):
        continue
    if len(ws) <= 2 and all(w[0].isupper() for w in ws):   # short capitalised headings
        continue
    fill += [w.lower() for w in ws]
c = collections.Counter(fill)
json.dump(dict(c.most_common()), open('work/indesign_filler_vocab.json', 'w'), separators=(',', ':'))
open('work/indesign_filler_sample.txt', 'w').write(' '.join(fill) + '\n')
lc = collections.Counter(''.join(fill)); tot = sum(lc.values())
p = sum(v for k, v in lc.items() if k in 'rdbfgvxjyz') / tot
print(json.dumps({'tokens': len(fill), 'types': len(c), 'hapax': sum(v == 1 for v in c.values()),
                  'letter_pct': {k: round(100 * v / tot, 1) for k, v in lc.most_common()},
                  'share_rdbfgvxjyz': round(p, 4), 'P_none_in_42': (1 - p) ** 42}, indent=0))
for w in ['maios', 'qui', 'que', 'quunt', 'comnihil', 'comnihi', 'autat', 'autatem', 'doluptatium', 'cuptatium', 'omnihil', 'officiis', 'moluptatur', 'moluptatusam']:
    print(w, c[w])
