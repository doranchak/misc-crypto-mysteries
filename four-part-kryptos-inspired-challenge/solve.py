#!/usr/bin/env python3
"""
Four-part Kryptos-inspired challenge (u/DevolutionZero, r/codes 1x6maq4) -- encoders/decoders for
all four parts and verifier.  Run:  python3 solve.py

Shared building blocks (all discovered by analysis, then verified by re-encoding):

  ALPHA  = A..Z 0..9 . , ! ?                      (40 symbols, index n = 0..39)
  n2u(n) = (8*n + 1) mod 39      (n = 39 is a fixed point)   -> "grid index" u
  grid   : u -> (row, col) = (u % 10, u // 10)               -> 10 rows x 4 columns
  token  : str(row) + (str(col) if col else "")   -- a trailing-zero-stripped 2-digit code
           (the one cell u = 0 is written "04" instead of "0")
  Part 1 : plaintext -> tokens, written in REVERSE order            (key "A" = no shift)
  Part 2 : u' = (u + index(key letter)) mod 40, key "SIMPLE", then as Part 1
  Part 3 : ciphertext char = ALPHA[8*n mod 39]  after an 8x5 spiral transposition per 40-letter block
  Part 4 : u' = (u + key) mod 40 with key SIMPLE counted by plaintext position (as Part 2), then the u'
           values are laid into 8x5 spirals (as Part 3), read row by row, written as tokens, and the
           token order is reversed (as Parts 1-2).  360 letters = 9 blocks = 360 tokens = 626 digits.
"""
from data import ALPHA, P1_NUM, P2_NUM, P3, P4_NUM, P4_LENS

def n2u(n):  return 39 if n == 39 else (8 * n + 1) % 39
def u2n(u):  return 39 if u == 39 else (5 * (u - 1)) % 39      # 5 = 8^-1 mod 39

def tok_of_u(u):
    if u == 0: return "04"
    r, c = u % 10, u // 10
    return str(r) + (str(c) if c else "")

def u_of_tok(t):
    if t == "04": return 0
    return int(t) if len(t) == 1 else int(t[0]) + 10 * int(t[1])

# ---------------------------------------------------------------- Part 1 / 2
def encode_tokens(plain, key="A", shift_one=True):
    """key 'A' => no shift (Part 1).  Returns the reversed digit string."""
    toks = []
    for j, ch in enumerate(plain):
        k = 0 if key == "A" else ALPHA.index(key[j % len(key)])
        toks.append(tok_of_u((n2u(ALPHA.index(ch)) + k) % 40))
    return "".join(toks[::-1]), toks[::-1]

def decode_tokens(tokens, key="A"):
    rt = tokens[::-1]
    out = ""
    for j, t in enumerate(rt):
        k = 0 if key == "A" else ALPHA.index(key[j % len(key)])
        out += ALPHA[u2n((u_of_tok(t) - k) % 40)]
    return out

P1_PLAIN = ("SOMETIMESSOMETHINGTHATLOOKSSIMPLEISACTUALLYMOREDECEPTIVETHANITFIRSTSEEMS,TAKEASECRET"
            "COMPARTMENTDESKFOREXAMPLE,YOUCOULDLOOKATITFORYEARSANDNEVEREVENREALISETHEREAREHIDDEN"
            "COMPARTMENTSONITTHENONEPERSONSITSATITATABIRTHDAYPARTYYOUHAVEANDINONLY30SECONDSTHEY"
            "HAVEFOUNDTHEFIRSTBUTTONORKEY.")
P2_PLAIN = ("THETHINGABOUTKEEPINGYOURPUZZLESIMPLEISTHATYOUCANADDANOTHERCOMPARTMENTTOITWITHOUTMAKING"
            "ITIMPOSSIBLE,REMEMBERTHATPERSONWHOFOUNDTHEFIRSTCOMPARTMENTEASILY,WELLTHEYCOULDNOTFIGURE"
            "OUTWHATITWASUSEDFOR,BUTTHEPERSONTHATHADSATATTHEDESKBOXFORALLTHATTIMEINSTANTLYRECOGNISED"
            "THESHAPE,AGIFTSOMEONEGAVETHEMWITHTHETABLE,THEYPUTITINTOTHESLOTAND...")

# ---------------------------------------------------------------- Part 3
def spiral(W=5, H=8):
    """cell order of a counter-clockwise spiral starting top-left, going down first"""
    seen, order, r, c = set(), [], 0, 0
    dirs, di = [(1, 0), (0, 1), (-1, 0), (0, -1)], 0
    for _ in range(W * H):
        order.append(r * W + c); seen.add((r, c))
        for _ in range(2):
            dr, dc = dirs[di % 4]; nr, nc = r + dr, c + dc
            if 0 <= nr < H and 0 <= nc < W and (nr, nc) not in seen: break
            di += 1
        r, c = nr, nc
    return order

SP = spiral()
def p3_decode(ct):
    letters = "".join(ALPHA[u2n((ALPHA.index(ch) + 1) % 40)] for ch in ct)   # u = x + 1
    return "".join("".join(letters[b*40 + i] for i in SP) for b in range(len(letters)//40))

def p3_encode(pt):
    letters = []
    for b in range(len(pt)//40):
        blk = pt[b*40:(b+1)*40]; grid = [None]*40
        for k, i in enumerate(SP): grid[i] = blk[k]
        letters += grid
    return "".join(ALPHA[(n2u(ALPHA.index(ch)) - 1) % 40] for ch in letters)

P3_PLAIN = ("ACOMPARTMENTONTHEOPPOSITESIDEOPENS,THETWOLOOKATITPUZZLEDANDINDISBELIEF,WHATATFIRSTLOOKED"
            "SIMPLEREQUIREDTHEMBOTHTOTHINKOUTSIDETHEBOX.THEYBOTHWALKOVERTOINSPECTITANDINSIDEISAFOLDED"
            "PIECEOFPAPERWITHCODEDTEXTANDA40CHARACTERDIALONTHEWALLFACEINSIDE.")

# ---------------------------------------------------------------- Part 4
P4_PLAIN = ("AFTERHOURSOFMESSINGWITHTHEPUZZLETHEPERSONWHOOPENEDTHEFIRSTHOLENOTICESTHATIFTHEYFOLDTHEPAPER"
            "INVERSEOFHOWITORIGINALLYWASASINGULARWORDISFORMED,THETWOCANNOTCONTAINTHEIREXCITEMENTANDRUSH"
            "TOTHETABLE,THEOWNEROFTHETABLETURNSTHEDIALTOTHEWORDONTHEPAGEAND,NOTHINGHAPPENS.THESINGLEWORD"
            "THEYHADREVEALEDWASREVERSE,YETTHEYNEVERSOLVEDTHEPUZZLE.THEYHADALREADYFOUNDWHATTHEYNEEDED.")

def p4_encode(pt, key="SIMPLE"):
    """plaintext -> u -> +key (plaintext position) -> 8x5 spiral per block -> tokens -> reversed"""
    u = [(n2u(ALPHA.index(ch)) + ALPHA.index(key[p % len(key)])) % 40 for p, ch in enumerate(pt)]
    cells = []
    for b in range(len(pt) // 40):
        grid = [None] * 40
        for k, i in enumerate(SP): grid[i] = u[b*40 + k]
        cells += grid
    toks = [tok_of_u(x) for x in cells][::-1]
    return "".join(toks), toks

def p4_decode(digits, lens, key="SIMPLE"):
    """digits + token lengths (digit order) -> plaintext.  The segmentation has to be known: the
    digit string alone is ambiguous, and the posted mask does not give it (see the report)."""
    toks, d = [], 0
    for L in lens:
        toks.append(digits[d:d+int(L)]); d += int(L)
    assert d == len(digits)
    cells = [u_of_tok(t) for t in toks[::-1]]
    out = ""
    for b in range(len(cells) // 40):
        for k in range(40):
            p = b*40 + k
            out += ALPHA[u2n((cells[b*40 + SP[k]] - ALPHA.index(key[p % len(key)])) % 40)]
    return out

def main():
    ok = True
    # Part 1
    d1, _ = encode_tokens(P1_PLAIN, "A")
    print("Part 1: re-encoded digit string == puzzle digits :", d1 == P1_NUM, f"({len(d1)} digits)")
    ok &= d1 == P1_NUM
    # Part 2
    d2, _ = encode_tokens(P2_PLAIN, "SIMPLE")
    print("Part 2: re-encoded digit string == puzzle digits :", d2 == P2_NUM, f"({len(d2)} digits)")
    ok &= d2 == P2_NUM
    # Part 3
    c3 = p3_encode(P3_PLAIN)
    print("Part 3: re-encoded ciphertext == puzzle string   :", c3 == P3, f"({len(c3)} chars)")
    print("Part 3: decode(ciphertext) == plaintext          :", p3_decode(P3) == P3_PLAIN)
    ok &= c3 == P3 and p3_decode(P3) == P3_PLAIN
    # Part 4
    d4, toks4 = p4_encode(P4_PLAIN)
    lens4 = "".join(str(len(t)) for t in toks4)
    print("Part 4: re-encoded digit string == puzzle digits :", d4 == P4_NUM, f"({len(d4)} digits, {len(toks4)} tokens)")
    print("Part 4: decode(digits, segmentation) == plaintext:", p4_decode(P4_NUM, P4_LENS) == P4_PLAIN and lens4 == P4_LENS)
    ok &= d4 == P4_NUM and p4_decode(P4_NUM, P4_LENS) == P4_PLAIN and lens4 == P4_LENS
    print()
    for name, p in (("PART 1", P1_PLAIN), ("PART 2", P2_PLAIN), ("PART 3", P3_PLAIN), ("PART 4", P4_PLAIN)):
        print(name); print(p); print()
    print("ALL FOUR PARTS VERIFIED" if ok else "MISMATCH")

if __name__ == "__main__":
    main()
