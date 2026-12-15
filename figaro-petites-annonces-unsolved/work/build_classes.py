"""build_classes.py: one line per unsolved notice (936) with category and family -> results/classes.tsv.
Categories: solved / partial (results/readings.tsv), plain (no cipher: abbreviated or foreign-language text),
code (codebook, dictionary, book or numbered-word code: needs the key document), cipher (unbroken cipher)."""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from screen import load_trans
R = load_trans()
N = json.load(open('data/notices.json')); U = [n for n in N if n['unsolved']]
read = {}
for l in open('results/readings.tsv'):
    if l[0].isdigit():
        f = l.rstrip('\n').split('\t'); read[int(f[0])] = f
cls = {}
for l in open('results/classify.tsv'):
    if l[0] != '#':
        f = l.rstrip('\n').split('\t'); cls[int(f[0])] = f
def fam(i):
    r = R[i]; s = r['sig']; y = int(r['date'][:4]); t = r['text']
    if s in ('MIG', '-MIG', 'BMA'): return 'code', 'MIG / BMA: French text with digit runs made of 1, 5, 9 (private code, 1887-1890)'
    if s in ('B4', 'M9') or t.startswith('B 4') or t.startswith('M 9'): return 'code', 'B4 / M9: codebook groups g2, n8, c9 … signed M1 (1888-1892)'
    if s in ('V', 'A') and y == 1896: return 'code', 'V 1896: artificial code words (abo, larpo, frada …), first word a counter'
    if s == 'P' and y == 1896: return 'code', 'P … C. 1896: artificial code words (acaro, ibis, guro …)'
    if s == '13': return 'code', '13 (1894-1900): telegraphic abbreviations with recurring two-letter code words'
    if s in ('JN22', 'IN22'): return 'code', 'J. N. 22: short French + number sets drawn from 13 25 40 50 75 90 100'
    if s == 'LC15': return 'cipher', 'L. C. 15 (1879-1882): letters mixed with digits, unbroken'
    if s == 'AVRIL': return 'code', 'AVRIL: numbers 1-22 standing for words'
    if s in ('90', '77', '5225', '444'): return 'code', '5-digit dictionary code (page × 100 + entry), 1879 and 1886'
    if s == 'Psee': return 'code', 'Psée: two- and three-letter code groups (AD EC EP TLB)'
    if s == '17': return 'code', '17: book references page.line'
    if s == '38': return 'code', '38 (1881): 4- and 5-digit code groups'
    if s in ('516', '117'): return 'code', '516 / 117: letter and number code (abc, z, 600, ul, mp)'
    if s in ('W2',): return 'code', 'W 2: abbreviated French + digit lists'
    if s in ('Jaj', 'GA', 'AVZ'): return 'code', 'book code with page / line or position letters (gh, gb, db …)'
    if s in ('R', 'R1', 'MAY') and y == 1893: return 'code', 'R 1893: 4-digit code groups'
    if s == '' and 1892 <= y <= 1893 and len(re.findall(r'\d+,\d+', t)) >= 2: return 'code', 'page,line word code (Nov. 1892 - May 1893), unsigned'
    if s == 'MI': return 'code', 'MI 1893: jargon words (Bar, Bean, Cari …) + digit-letter groups'
    if s in ('SigneR',) or (s == 'R' and y == 1879): return 'cipher', 'R 1879: digit groups rich in 0 and 9 with town names'
    if s in ('2S', '24J', 'MA'): return 'cipher', '2S / 24 J / MA (1876-1878): digits for vowels inside letter groups'
    if s in ('P', 'R') and y == 1876: return 'cipher', 'R / P 1876 ("5p5 1f6o3 …"): letters and digits, unbroken'
    if s == '2' and y == 1898 or s == '' and i in (901, 908): return 'cipher', 'colon series 1898-1899 (number pairs)'
    if s in ('Marie', '52', 'Nic'): return 'plain', 'abbreviated French / letters for sounds, no cipher'
    return None, ''
rows = []
for i in sorted(R):
    r = R[i]; c, fm = fam(i)
    if i in read: cat = read[i][1]; fm = read[i][2] if not fm or cat in ('solved', 'partial') else fm
    elif c: cat = c
    else:
        f = cls[i]; ntok, nw, na, nf, nd, fp = int(f[3]), int(f[4]), int(f[5]), int(f[6]), int(f[7]), float(f[8])
        if fp >= 0.85 and nd <= 1 and ntok >= 4: cat, fm = 'plain', 'abbreviated French, no cipher detected'
        elif nd >= 3 and nd >= nf: cat, fm = 'code', 'number groups (code or book references)'
        else: cat, fm = 'cipher', 'letter cipher, unbroken'
    rows.append((i, r['date'], r['sig'], U[i]['img'], cat, fm))
with open('results/classes.tsv', 'w') as f:
    f.write('#idx\tdate\tsig\timg\tcategory\tfamily\n')
    for x in rows: f.write('\t'.join(map(str, x)) + '\n')
from collections import Counter
print(Counter(x[4] for x in rows))
