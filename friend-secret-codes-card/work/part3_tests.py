#!/usr/bin/env python3
"""Part 3: do the numbers 5 3 5 1 7 4 carry a hidden message?

The six phrases unscramble to PLEASE DO NOT CRUNCH THE CARD YOU ARE HOLDING
(six phrases, six blanks).  This script tests the obvious ways the numbers could
encode something more, and prints one line per test.  Output: results/part3_tests.txt
"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

LIST = [(5, "do not"), (3, "crunch"), (5, "the card"), (1, "you are"), (7, "holding"), (4, "please")]
ORDER = ["please", "do not", "crunch", "the card", "you are", "holding"]
num = {p: n for n, p in LIST}

# small dictionary of 3- and 6-letter words, if a word list is around
WORDS = set()
for cand in ("/usr/share/dict/words",):
    if os.path.exists(cand):
        with open(cand) as f:
            WORDS = {w.strip().upper() for w in f if w.strip().isalpha()}


def isword(s):
    return s.upper() in WORDS


out = []
def say(s=""):
    out.append(s)

say("Phrase list as written: " + ", ".join(f"{n} {p}" for n, p in LIST))
say("Sentence order:         " + " / ".join(ORDER))
say("Numbers in sentence order: " + " ".join(str(num[p]) for p in ORDER))
say()

# 1. is the number a letter count?
say("1. Number = letter count of the phrase?")
for n, p in LIST:
    say(f"   {p:9s} number {n}  letters(no spaces) {len(p.replace(' ', ''))}  chars(with space) {len(p)}"
        f"  words {len(p.split())}")
hits = sum(n == len(p.replace(' ', '')) for n, p in LIST)
say(f"   -> matches {hits}/6 (only 'do not' and 'holding'): not a letter count")
say()

# 2. is the number the phrase's position in the sentence (phrase index or word index)?
say("2. Number = position in the sentence?")
pos_phrase = {p: i + 1 for i, p in enumerate(ORDER)}
w = 1; pos_word = {}
for p in ORDER:
    pos_word[p] = w; w += len(p.split())
for n, p in LIST:
    say(f"   {p:9s} number {n}  phrase-slot {pos_phrase[p]}  word-index {pos_word[p]}")
say(f"   -> phrase-slot matches {sum(n == pos_phrase[p] for n, p in LIST)}/6, "
    f"word-index matches {sum(n == pos_word[p] for n, p in LIST)}/6; also 5 is used twice and 2, 6 never, "
    "so the numbers are not a permutation of slots")
say()

# 3. Nth letter of each phrase -> hidden word?
say("3. Take the Nth letter of each phrase (four counting rules, two orders):")
rules = {
    "from front, spaces skipped": lambda p, n: p.replace(" ", "")[n - 1] if n <= len(p.replace(" ", "")) else "_",
    "from front, spaces counted": lambda p, n: p[n - 1] if n <= len(p) else "_",
    "from back, spaces skipped":  lambda p, n: p.replace(" ", "")[-n] if n <= len(p.replace(" ", "")) else "_",
    "from back, spaces counted":  lambda p, n: p[-n] if n <= len(p) else "_",
}
for rname, f in rules.items():
    s_list = "".join(f(p, n) for n, p in LIST).upper()
    s_sent = "".join(f(p, num[p]) for p in ORDER).upper()
    flags = []
    for s in (s_list, s_sent):
        a, b = s[:3], s[3:]
        flags.append("words" if (isword(a) and isword(b)) or isword(s) else "no")
    say(f"   {rname:28s} list order {s_list} ({flags[0]})   sentence order {s_sent} ({flags[1]})")
say("   -> none gives a 6-letter word or two 3-letter words (two blanks lines of three)")
say()

# 4. numbers as A1Z26
say("4. Numbers as A1Z26 letters:")
say("   list order     " + "".join(chr(64 + n) for n, _ in LIST))
say("   sentence order " + "".join(chr(64 + num[p]) for p in ORDER))
say("   reversed sent. " + "".join(chr(64 + num[p]) for p in reversed(ORDER)))
say("   -> no word")
say()

# 5. numbers in sentence order as the content of the blanks
s = [num[p] for p in ORDER]
say("5. Numbers read in sentence order fill the six blanks as "
    f"{s[0]} {s[1]} {s[2]} / {s[3]} {s[4]} {s[5]} -> 453 517.")
say("   Nothing on the card uses or explains 453 517; kept as an open question, not a result.")

text = "\n".join(out) + "\n"
os.makedirs(os.path.join(ROOT, "results"), exist_ok=True)
with open(os.path.join(ROOT, "results", "part3_tests.txt"), "w") as f:
    f.write(text)
print(text, end="")
