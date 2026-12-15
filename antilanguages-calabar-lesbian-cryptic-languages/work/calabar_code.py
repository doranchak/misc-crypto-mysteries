#!/usr/bin/env python3
"""Calabar 'spoken cryptic language' (Waliya 2017, Table IV) + 'secret numeric language' (Table III).

Run from this folder:  python3 calabar_code.py  > ../results/calabar_verification.txt

Rules from the paper (p. 122):
  * vowels A E I O U -> 1 2 3 4 5   (French variant adds Y -> 6)
  * every consonant letter gets the vowel 'a' suffixed: B -> ba, C -> ca, ... Y -> ya, Z -> za
  * spoken form: digits are read as English numerals (one, two, three, four, five),
    each 'Ca' as C + long [a:] (Table IV gives the IPA).
Decoding is unique: drop every 'a', map digits back to vowels.
"""
import re

VOW = {"a": "1", "e": "2", "i": "3", "o": "4", "u": "5"}
INV = {v: k for k, v in VOW.items()}

# IPA per Table IV of the paper (consonant syllables and numerals)
IPA = {"1": "wʌn", "2": "tuː", "3": "θɹiː", "4": "fɔː", "5": "faiv", "6": "siks"}
CONS_IPA = {"b": "bɑː", "c": "kɑː", "d": "dɑː", "f": "fɑː", "g": "gɑː", "h": "hɑː",
            "j": "dʒɑː", "k": "kɑː", "l": "lɑː", "m": "mɑː", "n": "nɑː", "p": "pɑː",
            "q": "kɑː", "r": "ɹɑː", "s": "sɑː", "t": "tɑː", "v": "vɑː", "w": "wɒ",
            "x": "zæ", "y": "jɑː", "z": "zɑː"}


def encode(plain, french=False):
    vow = dict(VOW)
    if french:
        vow["y"] = "6"
    out = []
    for ch in plain:
        lo = ch.lower()
        if lo in vow:
            out.append(vow[lo])
        elif "a" <= lo <= "z":
            out.append((ch + "a") if ch.isupper() else (lo + "a"))
        else:
            out.append(ch)
    return "".join(out)


def decode(cipher, french=False):
    inv = dict(INV)
    if french:
        inv["6"] = "y"
    out, errors = [], []
    i = 0
    while i < len(cipher):
        ch = cipher[i]
        lo = ch.lower()
        if ch in inv:
            out.append(inv[ch])
            i += 1
        elif "a" <= lo <= "z" and lo not in "aeiou":
            if i + 1 < len(cipher) and cipher[i + 1].lower() == "a":
                out.append(ch)
                i += 2
            else:
                errors.append((i, ch, "consonant without following 'a'"))
                out.append(ch)
                i += 1
        elif lo in "eiou" or lo == "a":
            errors.append((i, ch, "bare vowel letter (should be a digit)"))
            out.append("?")
            i += 1
        else:
            out.append(ch)
            i += 1
    return "".join(out), errors


def tokens(word):
    """Split one cipher word into units: digit | consonant+'a'."""
    return re.findall(r"[1-6]|[b-df-hj-np-tv-z]a", word.lower())


def spoken(word):
    return [IPA[t] if t.isdigit() else CONS_IPA[t[0]] for t in tokens(word)]


# ---------------------------------------------------------------------------
LETTER = ("Ba1baya ga3rala, 3 la4va2 5. 5 1ra2 sa4 ba215ta3fa5la. 3 na22da 5 3na maya la3fa2.\n"
          "Wa3lala 5 la4va2 ta4 ba2 maya fara32nada? 3 para4ma3sa2 ta4 la4va2 5 1nada 5 1la4na2.\n"
          "Ra2palaya !")
PAPER_EN = ("Baby girl, I love you. You are so beautiful. I need you in my life. Will you love to be my "
            "friend? I promise to love you and you alone. Reply!")

# Table V of the paper: word -> (IPA syllables as printed, syllable count as printed)
TABLE_V = [
    ("Ba1baya", "bɑː/wʌn/bɑː/jɑː", 4), ("Ga3rala", "gɑː/θɹiː/ɹɑː/lɑː", 4), ("3", "θɹiː", 1),
    ("La4va2", "lɑː/fɔː/vɑː/tuː", 4), ("5", "faiv", 2), ("1ra2", "wʌn/ɹɑː/tuː", 3),
    ("Sa4", "sɑː/fɔː", 2), ("Ba215ta3fa5la", "bɑ/tuː/wʌn/fa/iv/tɑː/fɑː/fa/iv/lɑː", 10),
    ("Na22da", "nɑː/tuː/tuː/dɑː", 4), ("3na", "θɹiː/nɑː", 2), ("Maya", "mɑː/jɑː", 2),
    ("La3fa2", "lɑː/θɹiː/fɑː/tuː", 4), ("Ta4", "tɑː/fɔː", 2), ("Ba2", "bɑː/tuː", 2),
    ("Fara32nada", "fɑː/ɹɑː/θɹiː/tuː/nɑː/dɑː", 6), ("para4ma3sa2", "pɑː/ɹɑː/fɔː/mɑː/θɹiː/sɑː", 6),
    ("1nada", "wʌn/nɑː/dɑː", 3), ("1la4na2", "wʌn/lɑː/fɔː/nɑː/fa/iv", 6),
    ("Ra2palaya", "ɹɑː/tuː/pɑː/lɑː/jɑː", 5),
]

# Table III (secret numeric language)
TABLE_III = [("1", "I"), ("69", "Sex"), ("143", "I love you"),
             ("145", "I love pussy/penis/butts/boobs/boots"), ("146", "I love penfig"),
             ("147", "I love someone"), ("1434", "I love you more"), ("1437", "I love you scatter"),
             ("14697", "I love sex scatter"), ("142469", "I love to have sex")]


def numeric_encode(phrase):
    out = []
    for w in re.findall(r"[A-Za-z]+", phrase):
        out.append("69" if w.lower() == "sex" else str(len(w)))
    return "".join(out)


def main():
    print("=== 1. Dopy's letter (Waliya 2017 p. 123) ===")
    print(LETTER)
    plain, errs = decode(LETTER)
    print("\nDecoded (no key besides the paper's rule):")
    print(plain)
    print("rule violations:", errs if errs else "none")
    # normalise text-speak U -> you for comparison with the paper's translation
    norm = re.sub(r"\bu\b", "you", plain, flags=re.I)
    a = re.sub(r"[^a-z]", "", norm.lower())
    b = re.sub(r"[^a-z]", "", PAPER_EN.lower())
    print("matches paper's English translation (after U->you):", a == b)
    re_enc = encode(plain)
    print("re-encoding reproduces the ciphertext exactly:", re_enc == LETTER)

    words = re.findall(r"[0-9A-Za-z]+", LETTER)
    print("\ncipher words:", len(words), " distinct:", len(set(w.lower() for w in words)))
    letters = [c for c in LETTER.lower() if c.isalnum()]
    na = letters.count("a")
    print("cipher symbols:", len(letters), " 'a' count:", na, f"({100*na/len(letters):.1f}%)",
          " digits:", sum(c.isdigit() for c in letters))
    pl = [c for c in plain.lower() if c.isalpha()]
    print("plaintext letters:", len(pl), " expansion factor:", round(len(letters) / len(pl), 3))

    print("\n=== 2. Spoken form vs the paper's Table V ===")
    for w, printed, n in TABLE_V:
        mine = spoken(w)
        p = printed.split("/")
        # the paper splits 'five' as fa/iv and counts it as 2 syllables
        p_norm = "/".join(printed.replace("fa/iv", "faiv").replace("bɑ/", "bɑː/").split("/"))
        m_norm = "/".join(mine)
        flag = "OK" if p_norm == m_norm else "DIFF"
        print(f"{w:14s} paper: {printed:40s} ({n:2d})   rule: {m_norm:40s} {flag}")

    print("\n=== 3. Secret numeric language (Table III) = word-length code ===")
    for code, conn in TABLE_III:
        reading = conn.split("/")[0]
        enc = numeric_encode(reading)
        print(f"{code:8s} {conn:42s} word-length encoding of '{reading}': {enc:8s} {'OK' if enc == code else 'DIFF'}")

    print("\n=== 4. French variant check (Y = 6) ===")
    for w in ["bonjour", "lycée", "Calabar"]:
        e = encode(w, french=True)
        print(w, "->", e, "->", decode(e, french=True)[0])


if __name__ == "__main__":
    main()
