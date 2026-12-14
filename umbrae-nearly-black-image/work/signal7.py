"""Signal 7 (w5x9d3k7r2t6.pdf): "DOSSIER 7 / THE LAST DOOR".
  - The numbers are drawn in a Courier font whose ToUnicode map permutes the digits, so copied/extracted
    text is wrong ("CALIBRATION 0123456789" copies as 2536974810). The true values are the drawn glyphs,
    i.e. the raw bytes of the content stream.
  - A hidden optional-content layer "Corrections" (off by default) says letter A begins with the answer
    of door SIX (not door two, as the visible page says), letters only.
  - N1 and N2 share a 256-bit prime: gcd factors both, so letters A and B decrypt (textbook RSA, e=65537).
    B = "HILL CIPHER THREE BY THREE. COLUMN VECTORS. A IS ZERO."
    A = 57-letter Hill ciphertext; crib THEOWLWAITSBYTHEOLDGATE gives the 3x3 key ->
        THE OWL WAITS BY THE OLD GATE / THE LAST LAMP BURNS FOR THOSE WHO STAYED (+X)
  - N3 shares nothing and resists quick attacks: letter C stays sealed ("two of them can be opened").
Writes results/signal7_decode.txt and img/signal7_page*.png (needs Ghostscript for the renders).
"""
import os, re, hashlib, itertools, subprocess, shutil, tempfile
from math import gcd, isqrt
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
SRC = os.path.join(ROOT, "signal7", "w5x9d3k7r2t6.pdf")
raw = open(SRC, "rb").read(); txt = raw.decode("latin1")
log = [f"{os.path.basename(SRC)}: {len(raw)} bytes, md5 {hashlib.md5(raw).hexdigest()}"]
log.append("C2PA / Content Credentials present: " + str(b"c2pa" in raw.lower()))
log.append("catalog: " + re.search(r"/Type /Catalog.*?>>\s*>>\s*>>", txt).group(0))
log.append("optional content group: " + re.search(r"/Type /OCG[^>]*", txt).group(0) + "  (listed under /OFF: hidden by default)")

# ---- ToUnicode map of font F1 (Courier) ----
cmap = {int(a, 16): int(b, 16) for a, b in re.findall(r"<([0-9A-F]{2})> <([0-9A-F]{4})>", txt)}
remap = {chr(a): chr(b) for a, b in cmap.items() if a != b and 0x30 <= a <= 0x39}
log.append("ToUnicode remaps (drawn -> copied): " + " ".join(f"{a}->{b}" for a, b in sorted(remap.items())))
copy = str.maketrans("".join(sorted(remap)), "".join(remap[k] for k in sorted(remap)))

stream = re.search(r"stream\r?\n(.*?)endstream", txt, re.S).group(1)
shown = re.findall(r"/(F\d) [\d.]+ Tf 1 0 0 1 \d+ \d+ Tm \((.*?)\) Tj", stream.split("/OC /MC0 BDC")[0])   # visible layer only
log += ["", "page text as drawn (left) and as a copy/extractor gives it for the remapped font F1 (right):"]
for font, s in shown:
    s = s.replace("\\(", "(").replace("\\)", ")")
    log.append(f"  [{font}] {s}" + (f"   ->   {s.translate(copy)}" if font == "F1" and s.translate(copy) != s else ""))
oc = re.search(r"/OC /MC0 BDC(.*?)EMC", stream, re.S).group(1)
log += ["", "hidden layer (drawn in dark red, 0.6 0 0 rg):"] + ["  " + s for s in re.findall(r"\((.*?)\) Tj", oc)]

lines = [s.replace("\\(", "(").replace("\\)", ")") for _, s in shown]
def num(label): i = lines.index(label); return int(lines[i + 1] + lines[i + 2])
N = [num("N1"), num("N2"), num("N3")]
CT = [num("A (sealed with N1)"), num("B (sealed with N2)"), num("C (sealed with N3)")]
e = 65537
log += ["", f"e = {e}; moduli: " + ", ".join(f"N{i+1} {n.bit_length()} bits" for i, n in enumerate(N))]
for i, j in ((0, 1), (0, 2), (1, 2)):
    log.append(f"gcd(N{i+1}, N{j+1}) = {gcd(N[i], N[j]).bit_length()}-bit number")
p = gcd(N[0], N[1]); q1, q2 = N[0] // p, N[1] // p
assert p * q1 == N[0] and p * q2 == N[1]
log += [f"shared prime p = {p}", f"N1 = p x {q1}", f"N2 = p x {q2}"]
def dec(c, n, q):
    d = pow(e, -1, (p - 1) * (q - 1)); m = pow(c, d, n); return m.to_bytes((m.bit_length() + 7) // 8, "big")
A = dec(CT[0], N[0], q1).decode("ascii"); B = dec(CT[1], N[1], q2).decode("ascii")
log += ["", f"letter A = {A}", f"letter B = {B}"]

# ---- N3: quick checks ----
n3 = N[2]; small = [x for x in range(2, 100000) if all(x % y for y in range(2, isqrt(x) + 1))]
a = isqrt(n3) + 1; ferm = False
for _ in range(1000000):
    b2 = a * a - n3; b = isqrt(b2)
    if b * b == b2: ferm = True; break
    a += 1
aa = 2
for j in range(2, 100000): aa = pow(aa, j, n3)
log += ["", "N3 (letter C): " + f"no prime factor below 100,000: {all(n3 % x for x in small)}; Fermat (1e6 steps) found: {ferm}; "
        f"Pollard p-1 (B=1e5) gcd: {gcd(aa - 1, n3)}; shares no factor with N1/N2 -> letter C stays sealed"]
cn = [int(str(x).translate(copy)) for x in N]
log.append("with copied digits the moduli only share " + str(gcd(gcd(cn[0], cn[1]), cn[2])) + " (and e would be " + "65537".translate(copy) + ")")

# ---- Hill 3x3, column vectors, A=0 ----
def minv(M, m=26):
    M = np.array(M, dtype=np.int64) % m; det = int(round(np.linalg.det(M))) % m
    if gcd(det, m) != 1: return None
    adj = np.array([[((-1) ** (i + j)) * int(round(np.linalg.det(np.delete(np.delete(M, j, 0), i, 1)))) for j in range(3)] for i in range(3)])
    return (pow(det, -1, m) * adj) % m
v = lambda s: [ord(c) - 65 for c in s]
def crack(ct, crib):
    nt = len(crib) // 3; P = np.array(v(crib[:3 * nt])).reshape(nt, 3).T; C = np.array(v(ct[:3 * nt])).reshape(nt, 3).T
    for cols in itertools.combinations(range(nt), 3):
        Pi = minv(P[:, cols])
        if Pi is None: continue
        K = (C[:, cols] @ Pi) % 26
        return K, cols, bool(((K @ P) % 26 == C).all())
    return None, None, False
for name, crib in (("door two (visible page)", "VELVETANCHORORCHIDNICKEL"), ("door six (hidden layer)", "THEOWLWAITSBYTHEOLDGATE")):
    K, cols, ok = crack(A, crib)
    log.append(f"crib {name}: key from trigrams {cols}, fits all {len(crib)//3} crib trigrams: {ok}")
K, cols, ok = crack(A, "THEOWLWAITSBYTHEOLDGATE"); Ki = minv(K)
PT = "".join(chr(c + 65) for c in ((Ki @ np.array(v(A)).reshape(-1, 3).T) % 26).T.ravel())
log += [f"Hill key K = {K.tolist()} (rows; ciphertext column = K x plaintext column mod 26)", f"K inverse = {Ki.tolist()}",
        f"letter A decrypted: {PT}", "  = THE OWL WAITS BY THE OLD GATE / THE LAST LAMP BURNS FOR THOSE WHO STAYED (+ X pad)"]
open(os.path.join(ROOT, "results", "signal7_decode.txt"), "w").write("\n".join(log) + "\n")
print("\n".join(log))

# ---- renders ----
gs = shutil.which("gs")
if gs:
    with tempfile.TemporaryDirectory() as td:
        on = os.path.join(td, "on.pdf"); open(on, "wb").write(raw.replace(b"/D << /OFF [7 0 R]", b"/D << /ON  [7 0 R]"))
        for src, out in ((SRC, "signal7_page.png"), (on, "signal7_page_corrections.png")):
            subprocess.run([gs, "-q", "-dSAFER", "-dBATCH", "-dNOPAUSE", "-sDEVICE=png16m", "-r110", "-sOutputFile=" + os.path.join(ROOT, "img", out), src], check=True)
    from PIL import Image
    Image.open(os.path.join(ROOT, "img", "signal7_page.png")).crop((40, 20, 800, 690)).save(os.path.join(ROOT, "img", "signal7_page_top.png"))
    Image.open(os.path.join(ROOT, "img", "signal7_page_corrections.png")).crop((40, 995, 760, 1065)).save(os.path.join(ROOT, "img", "signal7_corrections_crop.png"))
