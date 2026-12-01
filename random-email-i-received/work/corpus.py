"""Load en_corpus.txt (Wikipedia prose) without junk tokens.

The file contains a few runs such as AAAAAAAA... and long glued tokens (tables, lists), which
inflate the English IC tail. Drop tokens with a letter repeated 4+ times in a row or longer than 20 letters.
"""
import os, re

def load_clean(path=None):
    path = path or os.path.join(os.path.dirname(os.path.abspath(__file__)), "en_corpus.txt")
    words = re.findall(r"[A-Z]+", open(path).read().upper())
    return [w for w in words if len(w) <= 20 and not re.search(r"(.)\1{3,}", w)]
