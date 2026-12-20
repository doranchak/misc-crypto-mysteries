# Jamo statistics of real Korean (ko.wikipedia "한글" article) vs the note, after decomposing syllables
import os, collections, json, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from variants import variant
CHO = 'ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ'
JUNG = 'ㅏㅐㅑㅒㅓㅔㅕㅖㅗㅘㅙㅚㅛㅜㅝㅞㅟㅠㅡㅢㅣ'
JONG = ['', 'ㄱ', 'ㄲ', 'ㄳ', 'ㄴ', 'ㄵ', 'ㄶ', 'ㄷ', 'ㄹ', 'ㄺ', 'ㄻ', 'ㄼ', 'ㄽ', 'ㄾ', 'ㄿ', 'ㅀ', 'ㅁ', 'ㅂ', 'ㅄ', 'ㅅ', 'ㅆ', 'ㅇ', 'ㅈ', 'ㅊ', 'ㅋ', 'ㅌ', 'ㅍ', 'ㅎ']
def decompose(text):
    out = []
    for ch in text:
        o = ord(ch)
        if 0xAC00 <= o <= 0xD7A3:
            i = o - 0xAC00; out.append(CHO[i // 588]); out.append(JUNG[(i % 588) // 28])
            if i % 28: out.append(JONG[i % 28])
    return out
t = open(os.path.join(HERE, '..', 'src', 'ko_reference', 'kowiki_hangul.txt'), encoding='utf-8').read()
ko = decompose(t)
c = collections.Counter(ko); n = len(ko)
VOW = set(JUNG)
same = sum(1 for a, b in zip(ko, ko[1:]) if (a in VOW) == (b in VOW)) / (n - 1)
from variants import canonical; note = canonical(solver_merge=False)
cn = collections.Counter(note); nn = len(note)
NV = set('ㅏㅐㅑㅒㅓㅔㅕㅖㅗㅛㅜㅠㅡㅣ')
same_note = sum(1 for a, b in zip(note, note[1:]) if (a in NV) == (b in NV)) / (nn - 1)
rows = []
for j in sorted(set(c) | set(cn), key=lambda g: -c.get(g, 0)):
    rows.append((j, round(100 * c.get(j, 0) / n, 2), round(100 * cn.get(j, 0) / nn, 2)))
print('korean jamo', n, 'same-class adjacent pairs %.3f' % same, '| note same-class %.3f' % same_note)
print('top Korean jamo % vs note %:', [(j, a, b) for j, a, b in rows[:16]])
json.dump(dict(korean_n=n, korean_same_class=same, note_same_class=same_note, rows=rows), open(os.path.join(HERE, '..', 'results', 'korean_reference.json'), 'w'), ensure_ascii=False, indent=1)
