# Extra hypothesis tests: pair cipher (non-overlapping bigrams), Korean 2-set keyboard reading, line-initial acrostic
import sys, os, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from variants import variant
from load import load
for pairs in (['kk', 'bb', 'ss', 'e'], []):
    seq = variant(pairs=pairs)
    for ph in (0, 1):
        bg = [tuple(seq[i:i + 2]) for i in range(ph, len(seq) - 1, 2)]
        c = collections.Counter(bg)
        print(f"grouping {pairs or 'atomic'} phase {ph}: {len(bg)} bigram units, {len(c)} distinct, top-5 share {sum(v for _,v in c.most_common(5))/len(bg):.3f}")
# Korean 2-set (Dubeolsik) keyboard: jamo -> QWERTY key
KB = {'ㅂ':'q','ㅈ':'w','ㄷ':'e','ㄱ':'r','ㅅ':'t','ㅛ':'y','ㅕ':'u','ㅑ':'i','ㅐ':'o','ㅔ':'p','ㅁ':'a','ㄴ':'s','ㅇ':'d','ㄹ':'f','ㅎ':'g','ㅗ':'h','ㅓ':'j','ㅏ':'k','ㅣ':'l','ㅋ':'z','ㅌ':'x','ㅊ':'c','ㅍ':'v','ㅠ':'b','ㅜ':'n','ㅡ':'m','ㅃ':'Q','ㅉ':'W','ㄸ':'E','ㄲ':'R','ㅆ':'T','ㅒ':'O','ㅖ':'P'}
seq = variant(pairs=['kk', 'bb', 'ss', 'e'], canon=True)
keys = ''.join(KB.get(g, '?') for g in seq).lower()
c = collections.Counter(keys)
print('2-set keyboard reading: letter counts', ''.join(f"{k}{v} " for k, v in sorted(c.items(), key=lambda kv: -kv[1])))
print("  'e' count:", c.get('e', 0), " 's':", c.get('s', 0), " (English would have ~90 e and ~45 s)")
L = load()
print('line-initial glyphs:', ''.join(L[k][0] for k in sorted(L)), ' line-final:', ''.join(L[k][-1] for k in sorted(L)))
