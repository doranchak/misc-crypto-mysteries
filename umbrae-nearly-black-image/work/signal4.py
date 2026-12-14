"""Signal 4 (h6d2q8s4n1v7.png): one file, three hiding places.
  visible image      -> LEDGER ENTRY 1: ISS AIIGJ ZZEMTD
  bytes after IEND   -> ZIP with ledger_entry_2.txt: KCIE ISS ASX XD HCME
  private chunk umBr -> a WAV; left-channel LSBs start with "PLOVER\\0" (the key)
Vigenere PLOVER, running on from entry 1 into entry 2 -> THE FERRY LEAVES / WHEN THE FOG IS THIN.
Writes signal4/ extracts, results/signal4_*.txt.  Run with /opt/homebrew/bin/python3.11.
"""
import os, io, re, struct, zipfile, wave, hashlib
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SRC = os.path.join(ROOT, "signal4", "h6d2q8s4n1v7.png")
OUT = os.path.join(ROOT, "signal4")
raw = open(SRC, "rb").read()
log = [f"{os.path.basename(SRC)}: {len(raw)} bytes, md5 {hashlib.md5(raw).hexdigest()}"]

# ---- PNG chunk walk ----
p, rows = 8, []
assert raw[:8] == b"\x89PNG\r\n\x1a\n"
while True:
    n = struct.unpack(">I", raw[p:p + 4])[0]; t = raw[p + 4:p + 8].decode("latin1")
    rows.append((t, p, n)); data = raw[p + 8:p + 8 + n]
    if t == "umBr":
        open(os.path.join(OUT, "umBr_chunk.wav"), "wb").write(data)
    p += 12 + n
    if t == "IEND":
        break
trail = raw[p:]
layout = ["offset    chunk   length   note"]
notes = {"IHDR": "1200x800 RGB", "caBX": "C2PA manifest (Content Credentials)", "umBr": "private chunk: a complete RIFF/WAVE file",
         "IDAT": "the visible image", "IEND": "end of PNG"}
for t, off, n in rows:
    layout.append(f"{off:8d}  {t}  {n:9d}   {notes.get(t, '')}")
layout.append(f"{p:8d}  (after IEND) {len(trail):5d}   {trail[:4]!r}: a ZIP archive")
log += layout
crit = [t for t, _, _ in rows if t[0].isupper()]
log.append("chunk naming: lower-case first letter = ancillary (viewers may skip it), so umBr and caBX are ignored by image viewers")

# ---- visible image ----
im = np.array(Image.open(SRC).convert("RGB")).astype(int)
g = im.mean(2)
log.append(f"image background level {np.median(g):.0f}/255; text read: 'LEDGER / ENTRY 1 / 1  ISS AIIGJ ZZEMTD / the rest is kept elsewhere'")

# ---- appended ZIP ----
z = zipfile.ZipFile(io.BytesIO(trail))
open(os.path.join(OUT, "appended.zip"), "wb").write(trail)
for zi in z.infolist():
    txt = z.read(zi.filename).decode()
    open(os.path.join(OUT, zi.filename), "w").write(txt)
    log.append(f"ZIP member {zi.filename}: {zi.file_size} bytes, deflated to {zi.compress_size}, dated {zi.date_time}: {txt!r}")

# ---- the WAV in umBr ----
w = wave.open(os.path.join(OUT, "umBr_chunk.wav"))
sr, ch, nf = w.getframerate(), w.getnchannels(), w.getnframes()
x = np.frombuffer(w.readframes(nf), dtype="<i2").reshape(-1, ch).astype(np.int32)
log.append(f"umBr WAV: {sr} Hz, {ch} channels, 16-bit, {nf/sr:.2f} s")
for c, name in enumerate("LR"):
    bits = (x[:, c] & 1).astype(np.uint8)
    by = np.packbits(bits[: len(bits) // 8 * 8]).tobytes()
    m = re.match(rb"[\x20-\x7e]+", by)
    log.append(f"{name} channel LSBs (MSB-first bytes): starts {by[:12]!r}; leading printable run {m.group(0) if m else b''!r}; "
               f"LSB ones overall {bits.mean():.4f}")
key_bytes = np.packbits((x[:, 0] & 1).astype(np.uint8)[:8 * 16]).tobytes()
key = key_bytes.split(b"\0")[0].decode()
after = np.packbits((x[8 * 7:, 0] & 1).astype(np.uint8)[: 8 * 20000]).tobytes()
pr = np.mean([(32 <= b < 127) for b in after])
log.append(f"key = '{key}' (NUL-terminated); the {len(after)} bytes after it are {pr:.3f} printable (random ~0.37): filler")
M = x.mean(1).astype(float); S = (x[:, 0] - x[:, 1]) / 2
a = (S @ M) / (M @ M)
log.append(f"stereo: L-R = {a:.4f} x mid + independent noise (std {np.std(S - a*M):.1f}); nothing drawn in its spectrogram")

# ---- decrypt ----
A = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
E1, E2 = "ISS AIIGJ ZZEMTD", "KCIE ISS ASX XD HCME"
def vig(text, key, start=0):
    out, i = [], start
    for c in text:
        if c.isalpha():
            out.append(A[(A.index(c) - A.index(key[i % len(key)])) % 26]); i += 1
        else:
            out.append(c)
    return "".join(out), i
p1, n1 = vig(E1, key)
p2, _ = vig(E2, key, n1)
p2r, _ = vig(E2, key, 0)
log.append(f"entry 1 -> {p1}")
log.append(f"entry 2 (key continues at letter {n1}, {n1 % len(key)} mod {len(key)} = '{key[n1 % len(key)]}') -> {p2}")
log.append(f"entry 2 with the key restarted (wrong) -> {'*' * len(p2r)} (not words)")
open(os.path.join(ROOT, "results", "signal4_decode.txt"), "w").write("\n".join(log) + "\n")
print("\n".join(log))
