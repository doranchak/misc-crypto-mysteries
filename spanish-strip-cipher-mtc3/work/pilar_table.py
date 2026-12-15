"""CLAVE PILAR homophone table (1940, DGS Madrid - Gobierno Civil de Malaga), transcribed from Fig. 5 of
Peinado et al., RECSI XV (2018) p. 238: column letter (for the strip position drawn there) -> homophones."""
PILAR = {"S": "10 11 32 89", "K": "09 69 82", "U": "16 44 95", "L": "04 20 46 88", "F": "19 49 81 93",
         "Ch": "28 40 76 86 87", "D": "14 43 83", "W": "02 30 47 68", "P": "07 63 94", "Z": "27 42 55 96",
         "H": "05 22 54 79", "C": "06 21 75 97", "T": "12 66 99", "V": "03 26 77 80", "I": "01 38 41 71",
         "Q": "25 53 67 73", "M": "34 58 91", "O": "08 37 62", "Ñ": "15 36 61", "N": "23 39 56 64 74",
         "J": "18 59 92", "A": "33 50 72 98", "E": "00 35 52", "X": "17 48 90", "G": "13 78 85",
         "R": "31 45 70 84", "Y": "24 51 65", "B": "29 57 60"}
if __name__ == "__main__":
    nums = sorted(int(x) for v in PILAR.values() for x in v.split())
    assert nums == list(range(100)), "table must hold 00-99 once"
    print(len(PILAR), "columns, all 100 numbers once")
