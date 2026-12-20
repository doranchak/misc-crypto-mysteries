# Build index.html from work/template.html: injects the three ciphertexts, short first-sentence data for the
# visualizers, letter counts, verification results and the 20k word list for the in-page cipher-2 decoder.
# The full plaintext (copyrighted) is read from private/ only to compute counts; it is NOT written to the page.
import os, re, json
from collections import Counter
base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = lambda p, **kw: open(os.path.join(base, p), **kw).read()
c1 = R('results/c1_ciphertext.txt')
c2 = R('results/c2_ciphertext.txt').strip()
c3 = R('results/c3_ciphertext.txt', encoding='utf-8')
letters = re.sub(r'[^A-Z]', '', R('private/plaintext_yefim.txt').upper())
first = 'The escape of the Brazilian boa constrictor earned Harry his longest-ever punishment.'
assert letters.startswith(re.sub(r'[^A-Z]', '', first.upper()))
nfirst = len(re.sub(r'[^A-Z]', '', first.upper()))
data = {
  'c1': c1, 'c2': c2, 'c3': c3, 'c3hex': c3.encode('latin-1').hex(),
  'first': first,
  'next20': letters[nfirst:nfirst + 20],          # 20 letters after the first sentence (cipher-1 visualizer needs them)
  'counts': dict(Counter(letters)), 'nletters': len(letters),
  'check1': json.loads(R('results/c1_check.json')),
  'check2': json.loads(R('results/c2_check.json')),
  'check3': json.loads(R('results/c3_check.json')),
}
for k in ('check2',):
    data[k].pop('blind_decode_first_words', None)
data['check1'].pop('first_sentence', None)
words = R('work/words20k.txt').split()
js = json.dumps(data, ensure_ascii=True).replace('</', '<\\/')
html = R('work/template.html')
html = html.replace('__DATA__', js).replace('__WORDS__', ' '.join(words))
open(os.path.join(base, 'index.html'), 'w').write(html)
print('index.html', len(html), 'bytes')
