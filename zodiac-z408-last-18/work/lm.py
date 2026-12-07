"""Thin wrapper around the Z32 solver's scorer (z32sa score mode: 5-gram + word-bigram Viterbi)."""
import os, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
CACHE = os.path.join(ROOT, 'zodiac-z32-cipher', 'work', 'cache')
SCR = os.environ.get('Z18SCR', '/private/tmp/claude-501/-Users-doranchak-projects-github-misc-crypto-mysteries/931eab23-6ca5-4f71-a91b-4edb9b86c727/scratchpad')
BIN = os.path.join(SCR, 'z32sa')
NG5 = os.path.join(CACHE, 'ng5.bin'); DICT2 = os.path.join(CACHE, 'dict2.txt'); DICT = os.path.join(CACHE, 'dict.txt')
def build():
    if not os.path.exists(BIN):
        subprocess.check_call(['cc', '-O3', '-o', BIN, os.path.join(HERE, 'z32sa.c'), '-lm'])
def score(texts, W=10):
    """returns list of (total, ng, ws, seg) in input order"""
    build()
    out = subprocess.run([BIN, 'score', NG5, DICT2, str(W)], input='\n'.join(texts) + '\n', capture_output=True, text=True, check=True).stdout
    res = []
    for line in out.strip().split('\n'):
        p = line.split(' ', 4)
        res.append((float(p[0]), float(p[1]), float(p[2]), p[4] if len(p) > 4 else ''))
    assert len(res) == len(texts), (len(res), len(texts))
    return res
