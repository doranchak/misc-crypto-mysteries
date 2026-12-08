"""Blind solve + crib verification for the EFTA01609948 garbled SMS.

Run:  /opt/homebrew/bin/python3.11 work/solve.py      (writes work/results.json)

Steps
 1. transcription -> GSM 03.38 septets (48, incl. the ESC of the '{').
 2. try every bit realignment of the LSB-first septet stream (drop/add 0..6 bits)
    and score the re-split text with an English letter-trigram model.
 3. at the best shift, beam-search for septets that the phone did not draw.
    The only GSM septet that can vanish from the screen is ESC (0x1B): ESC followed
    by a code that is not in the extension table is shown as the plain character.
 4. also allow the one place where the picture is ambiguous (the last line is half
    hidden by the video caption, so its ':' could be ';').
 5. forward model: plaintext -> pack -> lose 2 bits -> unpack -> hide ESC == screen.
"""
import json, math, os, re, sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from gsm import BASIC, EXT, encode, decode, to_bits, from_bits

SCREEN = "88ñ<Θòæ:Y<Θ(zÆHäæ:ZäΘhÆ<y8:Σòñ{Ñ9YöÆ=XΘ(X:ü=8ÜØ"
LINES = ["88ñ<Θòæ:Y<", "Θ(zÆHäæ:Zä", "ΘhÆ<y8:Σòñ", "{Ñ9YöÆ=XΘ(", "X:ü=8ÜØ"]
assert "".join(LINES) == SCREEN
LAST_LINE_START = len(SCREEN) - len(LINES[-1])   # chars here are half hidden

# ---------------------------------------------------------------- scorer
CORPUS = os.path.join(HERE, "..", "..", "random-email-i-received", "work", "en_corpus.txt")
txt = re.sub(r"[^a-z ]+", " ", open(CORPUS).read().lower())
txt = re.sub(r" +", " ", txt)
tri = Counter(txt[i:i + 3] for i in range(len(txt) - 2))
bi = Counter(txt[i:i + 2] for i in range(len(txt) - 1))
V = 27

def score(s):
    """mean log-prob per char; anything outside a-z/space counts as a rare symbol."""
    s = re.sub(r"[^a-z ]", "#", s.lower())
    lp = 0.0
    for i in range(len(s) - 2):
        g = s[i:i + 3]
        if "#" in g:
            lp += math.log(1e-4)
        else:
            lp += math.log((tri[g] + 0.1) / (bi[g[:2]] + 0.1 * V))
    return lp / max(1, len(s) - 2)

def shifted(septets, k):
    """k>0: the stream lost k bits at the front (prepend k zero bits); k<0: drop -k bits."""
    b = to_bits(septets)
    return from_bits("0" * k + b) if k >= 0 else from_bits(b[-k:])

def render(septets):
    return decode(septets)

obs = encode(SCREEN)
res = {"screen": SCREEN, "screen_lines": LINES,
       "septets_hex": " ".join("%02x" % v for v in obs), "n_septets": len(obs)}

# ---------------------------------------------------------------- 1. shifts
rows = []
for k in range(0, 7):          # k and k-7 are the same realignment
    t = render(shifted(obs, k))
    rows.append({"shift": k, "text": t, "score": round(score(t), 3)})
rows.sort(key=lambda r: -r["score"])
res["shifts"] = rows
best_k = rows[0]["shift"]
print("best shift", best_k, rows[0]["text"], rows[0]["score"], "| next", rows[1]["shift"], rows[1]["score"])
K = best_k

# ---------------------------------------------------------------- 2. hidden ESC search
# insertion point i = "an ESC septet sat just before screen septet i" (i = len -> at the end)
colon_idx = [i for i, v in enumerate(obs) if v == 0x3A and
             len(decode(obs[:i])) >= LAST_LINE_START]

def build(ins, semis):
    s = list(obs)
    for i in semis:
        s[i] = 0x3B
    for i in sorted(ins, reverse=True):
        s.insert(i, 0x1B)
    return s

def legal(ins):
    # an inserted ESC must still be invisible: the septet after it must not be an
    # extension code (else the screen would have shown e.g. '{', '[', '|' ...)
    # (and it cannot split an existing ESC pair or precede another ESC)
    for i in ins:
        if i < len(obs) and (obs[i] in EXT or obs[i] == 0x1B):
            return False
    return True

def total(ins, semis):
    return score(render(shifted(build(ins, semis), K)))

beam = [((), ())]
seen = {((), ()): total((), ())}
for step in range(7):
    cand = {}
    for ins, semis in beam:
        for i in range(len(obs) + 1):
            if i in ins:
                continue
            ni = tuple(sorted(ins + (i,)))
            if legal(ni) and (ni, semis) not in seen:
                cand[(ni, semis)] = total(ni, semis)
        for c in colon_idx:
            if c not in semis:
                ns = tuple(sorted(semis + (c,)))
                if (ins, ns) not in seen:
                    cand[(ins, ns)] = total(ins, ns)
    seen.update(cand)
    beam = sorted(cand, key=lambda x: -cand[x])[:40]
best = max(seen, key=lambda x: seen[x])
ins, semis = best
fixed = build(ins, semis)
text_blind = render(shifted(fixed, K))
print("blind repair: ESC before screen septets", ins, "':'->';' at", semis)
print("  ", repr(text_blind), round(seen[best], 3))
trace = []
for n in range(0, len(ins) + 1):
    sub = [x for x in seen if len(x[0]) == n and len(x[1]) <= len(semis)]
    if sub:
        b = max(sub, key=lambda x: seen[x])
        trace.append({"esc": list(b[0]), "semi": list(b[1]),
                      "text": render(shifted(build(*b), K)), "score": round(seen[b], 3)})
res["blind"] = {"shift": K, "esc_before_screen_septet": list(ins), "colon_to_semicolon": list(semis),
                "text": text_blind, "score": round(seen[best], 3), "trace": trace}

# ---------------------------------------------------------------- 3. first letter
# with 2 bits lost, the first screen septet holds bits 2..6 of letter 1 (+ bits 0,1 of letter 2)
first5 = to_bits(obs)[:5]
cands = []
for lo in ["00", "01", "10", "11"]:
    v = int((lo + first5)[::-1], 2)
    cands.append({"lost_bits_lsb_first": lo, "value": "%02X" % v, "char": BASIC[v]})
res["first_letter_candidates"] = cands
print("first letter candidates", [c["char"] for c in cands])

# ---------------------------------------------------------------- 4. forward model
PLAIN = "cause there is nothing special to understand anyway."
sept = encode(PLAIN)
bits = to_bits(sept)
pad = (-len(bits)) % 8
octets = [int(((bits + "0" * pad)[i:i + 8])[::-1], 2) for i in range(0, len(bits) + pad, 8)]
recv_bits = "".join(format(o, "08b")[::-1] for o in octets)[2:]          # 2 bits lost
recv = [int(recv_bits[i:i + 7][::-1], 2) for i in range(0, len(sept) * 7, 7)][:len(sept)]
screen_pred = render(recv)
hidden = [i for i, v in enumerate(recv) if v == 0x1B and not (i + 1 < len(recv) and recv[i + 1] in EXT)]
diff = [(i, a, b) for i, (a, b) in enumerate(zip(screen_pred, SCREEN)) if a != b]
print("forward model screen:", screen_pred)
print("matches transcription except", diff)
res["forward"] = {
    "plaintext": PLAIN, "n_septets": len(sept), "n_octets": len(octets),
    "octets_hex": " ".join("%02X" % o for o in octets),
    "received_septets_hex": " ".join("%02X" % v for v in recv),
    "hidden_esc_positions": hidden,
    "screen_predicted": screen_pred,
    "differences_vs_transcription": [{"pos": i, "predicted": a, "transcribed": b} for i, a, b in diff],
}

# ---------------------------------------------------------------- 5. hillac's decode, for comparison
res["hillac"] = render(shifted(obs, 2))

# where the screen's colons come from (Haki23 guessed word dividers):
# received septet i = bits 2..6 of plaintext letter i + bits 0..1 of letter i+1
col = []
for i, v in enumerate(recv):
    if v in (0x3A, 0x3B):
        col.append({"received_septet": i, "char": BASIC[v], "from_plain": PLAIN[i:i + 2]})
res["colon_sources"] = col
print("colon sources", col)

json.dump(res, open(os.path.join(HERE, "results.json"), "w"), ensure_ascii=False, indent=1)
print("wrote results.json")
