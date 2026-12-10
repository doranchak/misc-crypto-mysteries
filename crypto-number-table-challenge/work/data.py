"""Transcription of Klaus Schmeh's crypto-number-table challenge (Cipherbrain, 2018-09-01).

Source: https://scienceblogs.de/klausis-krypto-kolumne/2018/09/01/can-you-break-the-crypto-number-table-challenge/

The base table is Nick Gessler's "crypto number table" image (Number-Table.jpg), which is the
Syllabary cipher key square.  Rows and columns are labelled 1 2 3 4 5 6 7 8 9 0 in that image.

O / 0: the image's pixel font draws the letter O and the digit 0 with the same glyph.  The
table's own layout settles which is which: every digit follows its letter (A 1, B 2, ... I 9,
J 0) and the multi-letter groups run alphabetically (ND NE NT O OF ON ...).  So the cell after
J (row 6, col 3) is the digit 0 and the cell after NT (row 7, col 4) is the letter O.  Schmeh's
worked example encodes the letter O as 63, i.e. he read those two cells the other way round.
CELL_O_SCHMEH / CELL_0_SCHMEH record his reading.
"""

LABELS = "1234567890"          # row/column order in the unvaried table

TABLE_ROWS = [
    "A 1 AL AN AND AR ARE AS AT ATE",
    "ATI B 2 BE C 3 CA CE CO COM",
    "D 4 DA DE E 5 EA ED EN ENT",
    "ER ERE ERS ES EST F 6 G 7 H",
    "8 HAS HE I 9 IN ING ION IS IT",
    "IVE J 0 K L LA LE M ME N",      # row 6, col 3 = digit 0 (follows J)
    "ND NE NT O OF ON OR OU P Q",    # row 7, col 4 = letter O (between NT and OF)
    "R RA RE RED RES RI RO S SE SH",
    "ST STO T TE TED TER TH THE THI THR",
    "TI TO U V VE W WE X Y Z",
]
TABLE = [r.split() for r in TABLE_ROWS]          # TABLE[ri][ci], ri/ci = index into LABELS
assert all(len(r) == 10 for r in TABLE)
CELLS = [c for r in TABLE for c in r]
assert len(set(CELLS)) == 100

# (row label, col label) of the two look-alike cells in the unvaried table
CELL_DIGIT0 = ("6", "3")
CELL_LETTERO = ("7", "4")

# Schmeh's worked example (unvaried table) and the varied-table example
EXAMPLE_PLAIN = ["TO", "BE", "OR", "N", "O", "T", "TO", "BE"]
EXAMPLE_PLAIN_CT = "02 24 77 60 63 93 02 24"
VARIED_ROW_LABELS = "7935461028"   # label printed beside base rows 1..9,0 in the varied image
VARIED_COL_LABELS = "3819507246"   # label printed above base cols 1..9,0
VARIED_EXAMPLE_CT = "88 99 17 66 19 21 88 99"

CIPHER_LINES = [
    "93 83 03 91 84 92 05 91 83 71 08 51 58 80 83 43 88 66 57 97 55",
    "02 54 00 66 12 10 49 35 65 33 50 07 83 33 84 20 88 10 59 65 65 59 70 92 10 59 59 91 54 83 97 02 52 97",
    "97 07 71 12 16 92 10 57 05 91 83 10 90 83 28 52 91 88 69 49 65 59 64 90 91 83 69 37",
    "00 12 16 91 85 70 81 69 81 50 12 92 70 81 60 10 90 21 59 59 64 90 02 74 52",
    "70 49 65 65 01 83 25 16 83 54 60 74 12 07 71 53 40 92 25 36 13 55 77 16 49 25 16 44 82",
    "62 81 65 16 84 40 92 01 80 70 81 65 55 92 16 84 29 16 40 33 92",
    "29 66 25 16 74 52 70 49 65 65 10 40 31 28 59 72 24 51 83 40 47 10 71 03 92 03",
    "40 93 03 71 25 73 50 02",
]
CIPHER = " ".join(CIPHER_LINES).split()
assert len(CIPHER) == 192

# Narga's hill-climber result (comment #8, 2018-09-01), confirmed correct by Schmeh (comment #9).
# Narga printed the lone-I cell as lower-case "i"; kept as posted.
NARGA = ("START AT THE RESTAURANT NEAR A81 NORTH OF SPRINGFiELD ON ROAD AT 31 FOLLOW THE FOOTPATH "
         "SOUTH THROUGH THE FORREST AFTER ABOUT 1 KiLOMETER TAKE ARIGHT AND WALK ALONG THE WALL "
         "AFTER 2OO METERS YOU WiLL REACH A PLAYGROUND IN THE CENTER OF WEHiCH IS A SMALL HAT IN "
         "THE REAR WALL OF THE HAT BEHIND THE BENCH YOU WiLL FIND A BOX CONTAINING FURTHER "
         "INSTRUCTIONS")


def cell(r_label, c_label):
    return TABLE[LABELS.index(r_label)][LABELS.index(c_label)]


def decrypt(ct, rowkey, colkey):
    """rowkey[i] / colkey[i] = cipher digit written for base row/col LABELS[i]."""
    rinv = {d: i for i, d in enumerate(rowkey)}
    cinv = {d: i for i, d in enumerate(colkey)}
    return [TABLE[rinv[n[0]]][cinv[n[1]]] for n in ct]


if __name__ == "__main__":
    # sanity checks against Schmeh's two worked examples
    pos = {c: (LABELS[ri], LABELS[ci]) for ri, r in enumerate(TABLE) for ci, c in enumerate(r)}
    schmeh = dict(pos)
    schmeh["O"], schmeh["0"] = pos["0"], pos["O"]          # Schmeh's reading of the look-alikes
    ex = " ".join(schmeh[c][0] + schmeh[c][1] for c in EXAMPLE_PLAIN)
    print("unvaried example:", ex, "OK" if ex == EXAMPLE_PLAIN_CT else "MISMATCH")
    ex2 = " ".join(VARIED_ROW_LABELS[LABELS.index(schmeh[c][0])] + VARIED_COL_LABELS[LABELS.index(schmeh[c][1])]
                   for c in EXAMPLE_PLAIN)
    print("varied example:  ", ex2, "OK" if ex2 == VARIED_EXAMPLE_CT else "MISMATCH")
    print(len(CIPHER), "numbers,", len(set(CIPHER)), "distinct")
