#!/usr/bin/env python3
"""QWERTY keyboard-walk cipher used in u/carbsLAD's Valentine's Day message (r/codes 85s5mx).

Each letter is replaced by a neighbouring key on a QWERTY keyboard. The direction
cycles UP, RIGHT, DOWN, LEFT, one step per letter, and the cycle starts again at
the beginning of every sentence ("_" in the ciphertext). Spaces are written ".",
sentence ends "_", and commas and apostrophes are copied unchanged.

    python3 keyboard_walk.py decode            # decode the original message
    python3 keyboard_walk.py decode --no-slips # strict cycle, no writer slips
    python3 keyboard_walk.py encode "For me, everything changed."
    python3 keyboard_walk.py table             # print the four key tables
    python3 keyboard_walk.py letters > ../results/letter_table.tsv
"""
import os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from kb import U, R, D, L, rows  # noqa: E402

MOVES = {'U': U, 'R': R, 'D': D, 'L': L}
CYCLE = 'URDL'
ARROW = {'U': '↑', 'R': '→', 'D': '↓', 'L': '←'}

# Places where the writer lost one step of the cycle, found by alignment
# (sentence index, letter index inside the sentence where the change starts, adjustment).
SLIPS = [(0, 47, -1),   # "...BIRTHDAY | CARD": the DOWN step is used twice
         (2, 3, +1),    # "THE | LETTER": the LEFT step is skipped (cycle restarts)
         (4, 109, -1),  # "...EVERY TIME | YOU SMILED": the UP step is used twice (cycle restarts)
         (7, 37, +1)]   # "SIGIFIC|NCE": a step is used up by the A the writer left out

# The plaintext exactly as the writer spelled it, one string per sentence, letters aligned
# with the ciphertext (writer's spellings kept: CHANED, ARCHINNG, ENTERREED, TAGEDIES, SIGIFICNCE).
INTENDED = [
    "FOR ME EVERYTHING CHANED THE MOMENT I READ YOUR BIRTHDAY CARD FROM MY TWENTY FIRST BIRTHDAY",
    "AS INNOCENT AS THE CARD WAS IT CAUSED A CONSTANT ARCHINNG PAIN IN MY CHEST WHICH HAS NEVER DIMINISHED",
    "THE LETTER COULD FROM THE RAREST QUALITY",
    "IT MADE ME WEAK AS IF WITH ASIMPLE PENCILLED TEXTDESTROYED MY BARRIERS AND EXPOSED ME TO THE WORLD TO YOU",
    "FROM THERE ON EVERY TIME YOU ENTERREED A ROOM EVERYONE ELSE BLURRED EVERY TIME YOUR NAME WAS "
    "MENTIONEDMY HEART RACED AND EVERY TIME YOU SMILED I MELTED",
    "FROM THE TAGEDIES OF LIFE I DON T WISH TO WASTE TIME AND HAPPINESS",
    "AND ANY MOMENT WITH YOU IS TIME SPENT AT LIFE S MAXIMUM",
    "LIFE IS INSIGNIFICANT UNLESS WE ADD SIGIFICNCE TO IT AND I WANT YOU TO BE THE MOST SIGNIFICANT "
    "PERSON IN MY LIFE",
]


def load_ct():
    return open(os.path.join(HERE, '..', 'data', 'transcription.txt'), encoding='utf-8').read().strip()


def directions(n, si, slips):
    adj, out = 0, []
    for i in range(n):
        for s, p, a in slips:
            if s == si and p == i:
                adj = a
        out.append(CYCLE[(i + adj) % 4])
    return out


def preimages(d, c):
    return [chr(65 + k) for k in range(26) if MOVES[d](chr(65 + k)) == c]


def decode(ct, slips=SLIPS, prefer=None):
    """Return the decoded text; ambiguous letters are shown as [KM] / [QW]."""
    prefer = prefer or {}
    out = []
    for si, sent in enumerate(ct.split('_')):
        ds = directions(len(re.sub('[^A-Z]', '', sent)), si, slips)
        i, o = 0, ''
        for ch in sent:
            if 'A' <= ch <= 'Z':
                c = preimages(ds[i], ch)
                o += c[0] if len(c) == 1 else ('[' + ''.join(c) + ']' if c else '?')
                i += 1
            else:
                o += ' ' if ch == '.' else ch
        out.append(o)
    return '\n'.join(out)


def encode(text):
    text = text.upper().replace("'", '’')
    out, i = '', 0
    j = 0
    while j < len(text):
        ch = text[j]
        if 'A' <= ch <= 'Z':
            out += MOVES[CYCLE[i % 4]](ch)
            i += 1
        elif ch in '.!?':
            out += '_'
            i = 0
            while j + 1 < len(text) and text[j + 1] == ' ':
                j += 1
        elif ch == ' ':
            out += '.'
        elif ch in ',’':
            out += ch
            if ch == ',':
                while j + 1 < len(text) and text[j + 1] == ' ':
                    j += 1
        j += 1
    return out.rstrip('_')


def letter_rows(ct=None, slips=SLIPS):
    ct = ct or load_ct()
    rows_out = []
    for si, sent in enumerate(ct.split('_')):
        letters = re.sub('[^A-Z]', '', sent)
        pt = re.sub('[^A-Z]', '', INTENDED[si])
        assert len(pt) == len(letters), (si, len(pt), len(letters))
        ds = directions(len(letters), si, slips)
        for i, (c, p, d) in enumerate(zip(letters, pt, ds)):
            model = MOVES[d](p)
            rows_out.append((si + 1, i, c, d, p, model, 'ok' if model == c else 'writer slip'))
    return rows_out


def main(argv):
    cmd = argv[1] if len(argv) > 1 else 'decode'
    if cmd == 'decode':
        print(decode(load_ct(), [] if '--no-slips' in argv else SLIPS))
    elif cmd == 'encode':
        print(encode(' '.join(argv[2:])))
    elif cmd == 'table':
        for d in CYCLE:
            print(d, ARROW[d], 'plain  ABCDEFGHIJKLMNOPQRSTUVWXYZ')
            print('       cipher', ''.join(MOVES[d](chr(65 + k)) for k in range(26)))
    elif cmd == 'letters':
        print('sentence\tindex\tcipher\tdirection\tplain\tmodel_cipher\tstatus')
        for r in letter_rows():
            print('\t'.join(map(str, r)))
    else:
        print(__doc__)


if __name__ == '__main__':
    main(sys.argv)
