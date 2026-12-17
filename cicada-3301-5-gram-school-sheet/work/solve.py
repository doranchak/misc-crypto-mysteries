"""Decrypt the Cicada 3301 (2014) "5-gram" message posted by u/matcks.
Method: write the 70 characters in 5 rows of 14, reorder the columns as
2 8 9 1 12 13 11 4 5 7 3 0 6 10 (0-based ciphertext column numbers), read the rows.
Also re-encrypts the plaintext to check the round trip. No external data needed."""
import os
CT = "IDGTK UMLOO ARWOE RTHIS UTETL HUTIA TSLLO UIMNI TELNJ 7TFYV OIUAU SNOCO 5JI4M EODZZ".replace(" ", "")
W = 14
ORDER = [2, 8, 9, 1, 12, 13, 11, 4, 5, 7, 3, 0, 6, 10]      # plaintext column i = ciphertext column ORDER[i]
INV = [ORDER.index(c) for c in range(W)]                      # ciphertext column c = plaintext column INV[c]
rows = [CT[i:i+W] for i in range(0, len(CT), W)]
pt = "".join("".join(r[c] for c in ORDER) for r in rows)
enc = "".join("".join(pt[i+INV[c]] for c in range(W)) for i in range(0, len(pt), W))
assert enc == CT
out = []
out.append("ciphertext grid (5 x 14, filled row by row):")
out.append("col  " + " ".join(f"{c:>2}" for c in range(W)))
for r in rows: out.append("     " + " ".join(f"{ch:>2}" for ch in r))
out.append("")
out.append("columns reordered " + " ".join(map(str, ORDER)) + ":")
for i in range(0, len(pt), W): out.append("     " + " ".join(f"{ch:>2}" for ch in pt[i:i+W]))
out.append("")
out.append("plaintext: " + pt)
out.append("spaced:    GOOD WORK. ULTIMATE TRUTH IS THE ULTIMATE ILLUSION. JOIN US AT FV7LYUCMEOZZD5J4.ONIO(N)")
out.append("onion:     fv7lyucmeozzd5j4.onion  (16-char Tor v2 address; final N of ONION dropped to fit 70 = 5 x 14)")
out.append("round trip re-encryption matches ciphertext: True")
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "results", "solution.txt"), "w").write("\n".join(out) + "\n")
print("\n".join(out))
