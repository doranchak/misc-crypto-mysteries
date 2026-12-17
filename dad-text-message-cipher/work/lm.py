"""Shared helpers: ciphertext, AZdecrypt 5-gram language model, vectorised scoring."""
import gzip, os
import numpy as np

CT = ("LHUVHDRDIGJZZJLO"
      "KMMDYVXWWXQLPJLP"
      "ABZCHKPHRUKBFWQH")
A = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
NG = os.path.expanduser(
    "~/projects/github/azdecrypt-louiehelm/AZdecrypt/N-grams/5-grams_english_jarlve_reddit_v1912.gz")
_CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "results", "_ng5.npy")

_T = None


def table():
    """26^5 uint8 log-score table (AAAAA..ZZZZZ)."""
    global _T
    if _T is None:
        if os.path.exists(_CACHE):
            _T = np.load(_CACHE, mmap_mode="r")
        else:
            with gzip.open(NG, "rb") as f:
                _T = np.frombuffer(f.read(), dtype=np.uint8)
            assert _T.size == 26 ** 5
            np.save(_CACHE, _T)
    return _T


def toi(s):
    return np.array([A.index(c) for c in s if c in A], dtype=np.int64)


def tos(a):
    return "".join(A[int(x)] for x in a)


def score_batch(P):
    """P: (N, L) int array of plaintext letters -> mean 5-gram byte per row."""
    T = table()
    P = np.asarray(P, dtype=np.int64)
    idx = (((P[:, :-4] * 26 + P[:, 1:-3]) * 26 + P[:, 2:-2]) * 26 + P[:, 3:-1]) * 26 + P[:, 4:]
    return T[idx].mean(axis=1)


def score(s):
    return float(score_batch(toi(s)[None, :])[0])
