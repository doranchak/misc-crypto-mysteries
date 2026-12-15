"""Keep only the K best placements (by score) in each crib .keys file. Usage: python3.11 -I trim_crib_keys.py K FILE..."""
import sys
K = int(sys.argv[1])
for fn in sys.argv[2:]:
    blocks, cur = [], None
    for line in open(fn):
        if line.startswith("RANK "):
            cur = [line]; blocks.append(cur)
        elif cur is not None:
            cur.append(line)
    blocks.sort(key=lambda b: -float(b[0].split()[3]))
    with open(fn, "w") as f:
        for b in blocks[:K]: f.writelines(b)
