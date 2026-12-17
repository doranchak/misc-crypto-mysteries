import numpy as np, os
# en_quad.npy / es_quad.npy are not stored in the repo: build them with build_ngrams.py from Project
# Gutenberg #1342, #11, #84, #98, #1661 (English) and #2000 (Spanish, Don Quijote).
HERE = os.path.dirname(os.path.abspath(__file__))
CT = "IDGTK UMLOO ARWOE RTHIS UTETL HUTIA TSLLO UIMNI TELNJ 7TFYV OIUAU SNOCO 5JI4M EODZZ".replace(" ", "")
LP = {k: np.load(os.path.join(HERE, f"{k}_quad.npy")) for k in ("en", "es")}
def score(s, lang="en"):
    """Sum of quadgram log-probs over windows made only of letters (digits skipped)."""
    lp = LP[lang]; t = 0.0; n = 0
    for i in range(len(s) - 3):
        w = s[i:i+4]
        if w.isalpha():
            t += lp[ord(w[0])-65, ord(w[1])-65, ord(w[2])-65, ord(w[3])-65]; n += 1
    return t / max(n, 1)
