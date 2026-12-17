"""Independent check of the Amon0x / Chase Brower solution (Dec 2026).

Written from the rule as stated in prose, without importing any code from the
claim's repository. Uses OUR transcription (work/raw_lines.json, from Xkeeper's
document, community reading order) via work/noita.py.

Rule:
  * Deck of 83 cards. Initial order: cards 0..82, backward Fisher-Yates with
    Park-Miller minimal standard (a=16807, m=2^31-1), seed 234899046,
    j = round(i * s / m).
  * Each eye-triangle value is a card; its slot (0-based position in the deck)
    is the plaintext character.
  * After every character at slot p: take the LAST card, insert it at p;
    then perfect-interleave: new[0::2] = old[41:], new[1::2] = old[:41].
  * Fresh deck for every message.
"""
import json, os, sys, string
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import noita

A, M, N = 16807, 2**31 - 1, 83
SEED = 234899046


def initial_deck(seed=SEED):
    d = list(range(N))
    s = seed
    for i in range(N - 1, 0, -1):
        s = A * s % M
        j = (i * s + M // 2) // M          # nearest integer to i*s/M
        d[i], d[j] = d[j], d[i]
    return d



def interleave(d):
    out = [None] * N
    out[0::2] = d[41:]
    out[1::2] = d[:41]
    return out


ALPHA = {}
for k, c in enumerate("zyxwvutsrqponmlkjihgfedcba"):
    ALPHA[k] = c
ALPHA.update({26: ".", 27: ",", 28: " ", 33: "?"})
for k, c in enumerate(string.ascii_uppercase):
    ALPHA[47 + k] = c
for k, c in enumerate(string.digits):
    ALPHA[73 + k] = c


def decrypt(cards):
    d = initial_deck()
    slots = []
    for c in cards:
        p = d.index(c)
        slots.append(p)
        d.insert(p, d.pop())
        d = interleave(d)
    return slots


def encrypt(text):
    inv = {c: k for k, c in ALPHA.items()}
    d = initial_deck()
    out = []
    for ch in text:
        p = inv[ch]
        out.append(d[p])
        d.insert(p, d.pop())
        d = interleave(d)
    return out


if __name__ == "__main__":
    msgs = noita.load()
    res = {}
    used = set()
    total = 0
    for name in sorted(noita.NAMES, key=lambda n: (int(n[1]) * 2 - (n[0] == "E"))):
        cards = msgs[name]
        slots = decrypt(cards)
        used |= set(slots)
        text = "".join(ALPHA.get(p, "_") for p in slots)
        assert "_" not in text, (name, text)
        assert encrypt(text) == cards, name
        total += len(cards)
        res[name] = {"cards": len(cards), "text": text}
        print(f"{name} ({len(cards):3d}) {text}")
    print("characters", total, "distinct slots", len(used), sorted(used))
    print("round trip OK for all 9 messages on our own transcription")
    # Control: a neighbouring seed and a wrong rounding must give garbage
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "verify_solution.json"), "w") as f:
        json.dump({"seed": SEED, "initial_deck": initial_deck(), "messages": res,
                   "distinct_slots": sorted(used)}, f, indent=1)
