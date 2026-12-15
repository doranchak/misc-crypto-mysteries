"""Planted controls for Part 3: 142-letter Spanish plaintexts (8 hand-written 1936-style telegrams +
corpus windows) enciphered with a simulated SSC table (decade rows, 28 columns, 3-5 homophones, random
homophone choice). Writes controls/cK.txt (numbers) and controls/cK.truth (letters).
Usage: python3.11 -I make_controls.py CORPUS NCORPUS"""
import random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from ssc_sim import encrypt, sample_pt

HERE = Path(__file__).resolve().parent
rng = random.Random(1936)
tel = [l.replace(" ", "")[:142] for l in (HERE / "telegram_controls.txt").read_text().split("\n") if l.strip()]
lines = [l.strip() for l in open(sys.argv[1]) if len(l) > 5000]
pts = tel + [sample_pt(lines, rng) for _ in range(int(sys.argv[2]))]
out = HERE / "controls"; out.mkdir(exist_ok=True)
for k, pt in enumerate(pts):
    assert len(pt) == 142, (k, len(pt))
    ct, key = encrypt(pt, rng)
    (out / f"c{k}.txt").write_text(" ".join(ct) + "\n")
    (out / f"c{k}.truth").write_text(pt.lower() + "\n")
    print(k, len(set(ct)), "distinct")
