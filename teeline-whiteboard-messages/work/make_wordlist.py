#!/usr/bin/env python3
"""Write data/words.txt: the 12,000 most frequent English words (wordfreq, by Robyn Speer;
data CC BY-SA 4.0), letters only, most frequent first. Used by the report's skeleton decoder.
Needs: pip install wordfreq"""
import os, re
from wordfreq import top_n_list
HERE = os.path.dirname(os.path.abspath(__file__))
out, seen = [], set()
for w in top_n_list('en', 16000):
    w = w.replace("'", "")
    if re.fullmatch(r'[a-z]+', w) and w not in seen:
        seen.add(w); out.append(w)
    if len(out) == 12000: break
with open(os.path.join(HERE, '..', 'data', 'words.txt'), 'w') as f:
    f.write('\n'.join(out) + '\n')
print(len(out))
