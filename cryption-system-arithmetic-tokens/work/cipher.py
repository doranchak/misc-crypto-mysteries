"""Parser / evaluator / encoder for u/MorgannArthur's token-arithmetic cipher.

Tokens: si=1, pt=5, hx=6, dq=8.  Operators: ':' add, '|' multiply, '~' subtract.
'+' separates letters inside a word; each top-level '( ... )' is one word.
Letter = value as A=1 ... Z=26.  '|' binds tighter than ':' and '~' (the post
always parenthesises mixed cases, so precedence never matters for it).
"""
import re

TOKENS = {"si": 1, "pt": 5, "hx": 6, "dq": 8}

def split_words(text):
    """Yield (word_text, trailing_punct) for each top-level parenthesised group."""
    out, depth, start = [], 0, None
    i = 0
    while i < len(text):
        c = text[i]
        if c == "(":
            if depth == 0:
                start = i
            depth += 1
        elif c == ")":
            depth -= 1
            if depth == 0:
                j = i + 1
                punct = ""
                while j < len(text) and text[j] in ".,;:!?":
                    punct += text[j]; j += 1
                out.append((text[start + 1:i], punct))
                i = j - 1
        i += 1
    return out

def split_letters(word):
    parts, depth, cur = [], 0, ""
    for c in word:
        if c == "(":
            depth += 1
        elif c == ")":
            depth -= 1
        if c == "+" and depth == 0:
            parts.append(cur); cur = ""
        else:
            cur += c
    parts.append(cur)
    return parts

def tokenize(expr):
    return re.findall(r"[a-z]{2}|[():|~]", expr)

def evaluate(expr, values=TOKENS, add=lambda a, b: a + b,
             mul=lambda a, b: a * b, sub=lambda a, b: a - b):
    toks = tokenize(expr); pos = 0
    def atom():
        nonlocal pos
        t = toks[pos]; pos += 1
        if t == "(":
            v = sum_(); assert toks[pos] == ")"; pos += 1; return v
        return values[t]
    def prod():
        nonlocal pos
        v = atom()
        while pos < len(toks) and toks[pos] == "|":
            pos += 1; v = mul(v, atom())
        return v
    def sum_():
        nonlocal pos
        v = prod()
        while pos < len(toks) and toks[pos] in ":~":
            op = toks[pos]; pos += 1
            v = add(v, prod()) if op == ":" else sub(v, prod())
        return v
    v = sum_(); assert pos == len(toks), expr
    return v

def decode(text):
    words = []
    for w, punct in split_words(text):
        letters = [chr(64 + evaluate(e)) for e in split_letters(w)]
        words.append("".join(letters) + punct)
    return " ".join(words)

# Expressions exactly as u/MorgannArthur wrote them (20 letters seen in the post)
SEEN = {
    "A": "si", "B": "si:si", "C": "si:si:si", "D": "pt~si", "E": "pt", "F": "hx",
    "G": "hx:si", "H": "dq", "I": "dq:si", "K": "pt:pt:si", "L": "hx|(si:si)",
    "N": "dq:hx", "O": "pt|(si:si:si)", "P": "dq|(si:si)", "R": "(dq|(si:si)):(si:si)",
    "S": "(dq|(si:si)):(si:si:si)", "T": "pt|(si:si:si:si)", "U": "(dq|(si:si)):pt",
    "V": "(dq|(si:si)):hx", "Y": "pt|pt",
}
# Fill-ins in the same style for the six letters the post never uses (mine, not OP's)
FILL = {
    "J": "pt|(si:si)", "M": "dq:pt", "Q": "(dq|(si:si)):si",
    "W": "(dq|(si:si)):hx:si", "X": "dq|(si:si:si)", "Z": "(dq|(si:si:si)):(si:si)",
}
KEY = {**SEEN, **FILL}

def encode(plain):
    out = []
    for word in re.findall(r"[A-Za-z]+[.,;:!?]*", plain):
        letters = re.match(r"[A-Za-z]+", word).group(0).upper()
        punct = word[len(letters):]
        out.append("(" + "+".join(KEY[c] for c in letters) + ")" + punct)
    return " ".join(out)

if __name__ == "__main__":
    for L, e in KEY.items():
        assert evaluate(e) == ord(L) - 64, (L, e)
    import sys, pathlib
    ct = pathlib.Path(sys.argv[1]).read_text().strip()
    pt = decode(ct)
    print(pt)
    print("round trip:", encode(pt) == ct)
