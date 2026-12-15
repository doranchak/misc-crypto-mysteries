"""Shared helpers: tokenisation, the code and its transcription variants."""
import re

A = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
WORD = re.compile(r"[A-Za-zÀ-ɏ]+(?:'[A-Za-zÀ-ɏ]+)*")

def words(text):
    return [w for w in WORD.findall(text)]

def initials(text):
    out = []
    for w in WORD.findall(text):
        c = w[0].upper()
        if c in A:
            out.append(c)
        else:  # accented initial -> base letter
            import unicodedata
            b = unicodedata.normalize('NFD', c)[0].upper()
            if b in A:
                out.append(b)
    return ''.join(out)

# The four live lines and the struck line, by reading.  Keys are short ids used everywhere.
VARIANTS = {
    'police':    ['MRGOABABD', 'MTBIMPANETP', 'MLIABOAIAQC', 'ITTMTSAMSTGAB'],   # 1949 police/News, Abbott wiki, Pelling, Schmeh
    'wikipedia': ['WRGOABABD', 'WTBIMPANETP', 'MLIABOAIAQC', 'ITTMTSAMSTGAB'],   # Wikipedia, Rehling 2014
    'abbott09':  ['WRGOABABD', 'WTBIMPANETP', 'MLIABOAIAQC', 'ITTMTSAMSTCAB'],   # Bihari & Turnbull "most likely initialism"
    'traish':    ['MRGOABABD', 'NTBIMPANETP', 'MLIABOAIAQC', 'ITTMTSAMSTGAB'],   # reading behind Barry Traish's poem
    'noXdO':     ['MRGOABABD', 'MTBIMPANETP', 'MLIABAIAQC', 'ITTMTSAMSTGAB'],    # x'd O treated as deleted
    'V_R':       ['MRGOABABD', 'MTBIMPANETP', 'MLIABOAIAQC', 'VTTMTSAMSTGAR'],   # line-5 alternatives I->V, B->R
}
STRUCK = 'MLIAOI'
DEFAULT = 'police'

def code(variant=DEFAULT, struck=False):
    L = VARIANTS[variant]
    return (L[0] + STRUCK + ''.join(L[1:])) if struck else ''.join(L)

def counts(s):
    c = [0] * 26
    for ch in s:
        if ch in A:
            c[A.index(ch)] += 1
    return c
