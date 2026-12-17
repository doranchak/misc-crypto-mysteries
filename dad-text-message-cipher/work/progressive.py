"""Progressive / Trithemius-style shifts: P_i = s*(C_i) - (a + b*i) mod 26 for every
a,b (and Beaufort form P_i = a + b*i - C_i), also with letter index restarting per row
of 16 (as the post is laid out), and affine-mono variants P = u*C + v.
Prints best scores only."""
import numpy as np, lm
C = lm.toi(lm.CT)
L = C.size
rows = []
for mode in ["global", "per_row16"]:
    i = np.arange(L) if mode == "global" else np.arange(L) % 16
    for a in range(26):
        for b in range(26):
            for form in ["vig", "beau"]:
                P = (C - a - b * i) % 26 if form == "vig" else (a + b * i - C) % 26
                rows.append((lm.score(lm.tos(P)), mode, form, a, b))
for u in [1, 3, 5, 7, 9, 11, 15, 17, 19, 21, 23, 25]:
    for v in range(26):
        rows.append((lm.score(lm.tos((u * C + v) % 26)), "affine", "mono", u, v))
rows.sort(reverse=True)
with open("../results/progressive_ct.tsv", "w") as f:
    f.write("score\tmode\tform\ta_or_u\tb_or_v\n")
    for r in rows[:50]:
        f.write("%.1f\t%s\t%s\t%d\t%d\n" % r)
for r in rows[:5]:
    print("%.1f\t%s\t%s\t%d\t%d" % r)
