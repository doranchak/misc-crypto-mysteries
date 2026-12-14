"""Signal 2 (m3z8c5r1v7b2.zip): six 900x260 black/white noise frames.
XOR (= overlaying transparencies) of the right pair reveals text.
Writes pair statistics, the revealed images and the Vigenere decryption.

Run with /opt/homebrew/bin/python3.11 (numpy + PIL).
"""
import os, itertools, hashlib, zlib
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SIG = os.path.join(ROOT, "signal2")
log = []

frames, comments = [], []
for i in range(1, 7):
    im = Image.open(os.path.join(SIG, f"frame_0{i}.png"))
    a = np.array(im)
    vals = np.unique(a)
    comments.append(im.info.get("Comment", ""))
    frames.append((a > 127).astype(np.uint8))
    log.append(f"frame_0{i}.png: {im.size[0]}x{im.size[1]} mode {im.mode}, values {vals.tolist()}, "
               f"white {frames[-1].mean():.4f}, PNG comment {comments[-1]!r}")

def same_neighbour(x):
    return (x[:, 1:] == x[:, :-1]).mean()

for i, f in enumerate(frames, 1):
    log.append(f"frame {i} alone: right-neighbour agreement {same_neighbour(f):.4f} (random noise = 0.5)")

rows = ["pair  ink(xor)  neighbour-agreement"]
for a, b in itertools.combinations(range(6), 2):
    x = frames[a] ^ frames[b]
    rows.append(f"{a+1}^{b+1}   {x.mean():.4f}    {same_neighbour(x):.4f}" + ("   <-- image" if same_neighbour(x) > 0.6 else ""))
hits3 = []
for r in range(3, 7):
    for S in itertools.combinations(range(6), r):
        x = np.bitwise_xor.reduce([frames[s] for s in S])
        if same_neighbour(x) > 0.6:
            hits3.append("^".join(str(s + 1) for s in S))
rows.append("subsets of 3-6 frames with structure: " + (", ".join(hits3) or "none"))
open(os.path.join(ROOT, "results", "signal2_pairs.txt"), "w").write("\n".join(rows) + "\n")

for a, b in [(1, 4), (2, 5)]:
    x = frames[a - 1] ^ frames[b - 1]
    Image.fromarray(((1 - x) * 255).astype(np.uint8)).save(os.path.join(ROOT, "img", f"signal2_xor{a}{b}.png"), optimize=True)

# tags: are they hashes of anything obvious?
tags = [c.split()[0].split("=")[1] for c in comments]
hit = []
for i in range(6):
    raw = open(os.path.join(SIG, f"frame_0{i+1}.png"), "rb").read()
    for nm, data in [("pixels", frames[i].tobytes()), ("file", raw), ("name", f"frame_0{i+1}".encode())]:
        for h in ("md5", "sha1", "sha256"):
            if tags[i] in hashlib.new(h, data).hexdigest():
                hit.append(f"frame {i+1} {nm} {h}")
        if tags[i] in format(zlib.crc32(data), "08x"):
            hit.append(f"frame {i+1} {nm} crc32")
log.append(f"tags {tags}: hash matches (md5/sha1/sha256/crc32 of pixels, file, name): {hit or 'none'}")

# key from the comments, Vigenere on the 2^5 text (transcribed from img/signal2_xor25.png)
key = "".join(c.split("=")[1] for c in " ".join(comments).split() if c.startswith(("k1=", "k2="))).upper()
CT = "CECQIL TUCYJV GKJHZY RAVREC"
A = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
pt, i = [], 0
for ch in CT:
    if ch.isalpha():
        pt.append(A[(A.index(ch) - A.index(key[i % len(key)])) % 26]); i += 1
    else:
        pt.append(ch)
pt = "".join(pt)
log.append("frames 1^4 read: KEEP LOOKING (decoy)")
log.append(f"frames 2^5 read: {CT}")
log.append(f"key = k1 + k2 = {key}")
log.append(f"Vigenere decrypt: {pt}")
open(os.path.join(ROOT, "results", "signal2_decode.txt"), "w").write("\n".join(log) + "\n")
print("\n".join(log)); print("\n".join(rows))
