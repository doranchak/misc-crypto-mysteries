"""Parse the working transcription into tokens and plain letter streams."""
import os, re, unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))


def lines():
    out = []
    for ln in open(os.path.join(HERE, 'transcription.txt'), encoding='utf-8'):
        ln = ln.rstrip('\n')
        if not ln or ln.startswith('#'):
            continue
        lab, txt = ln.split(' ', 1)
        out.append((lab, txt))
    return out


def words(include_dotted=True):
    """Words as written, marks kept (apostrophes, underline marks, dots)."""
    ws = []
    for lab, txt in lines():
        for w in txt.split():
            if set(w) <= set('.'):
                continue
            ws.append((lab, w))
    return ws


def base(ch):
    """Letter without diacritic: ö->o, ü->u, ê->e (keeps case-folded)."""
    d = unicodedata.normalize('NFD', ch)[0]
    return d.lower()


def letters_of(w, fold=True):
    s = []
    for ch in w:
        if ch.isalpha():
            s.append(base(ch) if fold else ch.lower())
    return ''.join(s)


def symbols_of(w):
    """Symbol tokens: letter + trailing apostrophe(s) as one symbol (n' != n)."""
    toks = []
    for ch in w:
        if ch.isalpha():
            toks.append(ch.lower())
        elif ch in "'\"" and toks:
            toks[-1] += ch
    return toks


def word_letters(fold=True, skip_abbrev=False):
    out = []
    for lab, w in words():
        if skip_abbrev and re.fullmatch(r"([a-zäöüê]'?\.)+'?", w):
            continue
        s = letters_of(w, fold)
        if s:
            out.append(s)
    return out


def stream(fold=True):
    return ''.join(word_letters(fold))


if __name__ == '__main__':
    ws = word_letters()
    print(len(ws), 'words', len(stream()), 'letters')
    print(' '.join(ws))
