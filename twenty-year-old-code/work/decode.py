"""Reproduce the decipherment of the 'Help me break this 20-year-old code' sheet.
Step 1 (u/codewarrior0): the 10 letters ACEIMPRSTY stand for the digits 0-9 in alphabetical order.
Step 2 (u/codewarrior0 + deleted user): read the numbers in threes = page-line-word in The Golden Compass.
Step 3 (u/JamesTKirk1701, OP): looked the 42 triples up in his copy of The Golden Compass.
Usage: python3 -I work/decode.py  (run from the report folder)"""
import json, re, collections, os
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
ct = open(os.path.join(ROOT, 'results', 'transcription.txt')).read()
pt_op = open(os.path.join(ROOT, 'results', 'plaintext_op.txt')).read().split()

letters = sorted(set(re.sub(r'[^A-Z]', '', ct)))
print('distinct letters:', ''.join(letters), len(letters))
key = {c: str(i) for i, c in enumerate(letters)}
tokens = re.findall(r'[A-Z]+|[,.]', ct)
nums, punct_after = [], {}
for t in tokens:
    if t in ',.':
        punct_after[len(nums) - 1] = t
    else:
        nums.append(int(''.join(key[c] for c in t)))
print('groups:', len(nums))
print('numbers:', ' '.join(str(n) for n in nums))
# leading-letter statistics
first = collections.Counter(re.findall(r'\b([A-Z])', ct))
print('first letters of groups:', dict(first))
# triples
assert len(nums) % 3 == 0
triples = []
for i in range(0, len(nums), 3):
    p = ''.join(punct_after.get(j, '') for j in range(i, i + 3))
    # punctuation must only follow the 3rd number of a triple
    assert all(j == i + 2 for j in range(i, i + 3) if j in punct_after), i
    triples.append((nums[i], nums[i + 1], nums[i + 2], p))
print('triples:', len(triples))
# align with OP's plaintext
words = [w for w in pt_op]
assert len(words) == len(triples), (len(words), len(triples))
rows = []
for k, ((pg, ln, wd, p), w) in enumerate(zip(triples, words), 1):
    core = re.sub(r'[^A-Za-z]', '', w)
    wp = re.sub(r'[A-Za-z]', '', w)
    rows.append(dict(n=k, page=pg, line=ln, word=wd, code_punct=p, plain=core, plain_punct=wp))
    print(f'{k:2d} {pg:3d}-{ln:2d}-{wd:2d}{p:1s}  {w}')
json.dump(rows, open(os.path.join(ROOT, 'results', 'triples.json'), 'w'), indent=1)
# consistency checks
by_triple = collections.defaultdict(set)
for r in rows:
    by_triple[(r['page'], r['line'], r['word'])].add(r['plain'].lower())
clash = {k: v for k, v in by_triple.items() if len(v) > 1}
print('triples used more than once:', {f'{k[0]}-{k[1]}-{k[2]}': sorted(v) for k, v in by_triple.items() if sum(1 for r in rows if (r['page'], r['line'], r['word']) == k) > 1})
print('same triple -> different words (should be empty):', clash)
by_word = collections.defaultdict(list)
for r in rows:
    by_word[r['plain'].lower()].append(f"{r['page']}-{r['line']}-{r['word']}")
print('words with several triples:', {w: t for w, t in by_word.items() if len(t) > 1})
print('max page/line/word:', max(r['page'] for r in rows), max(r['line'] for r in rows), max(r['word'] for r in rows))
print('punctuation agreement (code punct vs OP plaintext punct):')
for r in rows:
    if r['code_punct'] or r['plain_punct']:
        print(f"  word {r['n']:2d} {r['plain']:10s} code '{r['code_punct']}' OP '{r['plain_punct']}'")
