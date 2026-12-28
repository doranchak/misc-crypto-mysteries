"""Decode u/Hot-Prompt-5388's "Decode this one" (r/ciphers 1yokjfw).
Hint "A + B split": join line A and line B, split the 97 chars into 7-char columns
(14 columns; the last has 6), write them side by side and read across the rows."""
import json, os
from ct import A, B
C = A + B                       # 97 chars, includes U+241F
H, W = 7, 14
# literal decryption: column-major fill, row-major read (identity key)
cols, p = [], 0
for j in range(W):
    h = H if j < W - 1 else H - 1  # 97 = 13*7 + 6
    cols.append(C[p:p+h]); p += h
lit_rows = [''.join(c[r] for c in cols if r < len(c)) for r in range(H)]
literal = ''.join(lit_rows)

# reconstructed plaintext (as laid out in the 14-wide grid; 4 spaces dropped by OP)
P_rows = ["Okay, \u241fY'know ",
          "what, start hi",
          "dingthey love ",
          "guys?how? Just",
          " HOW you might",
          "justfrom the C",
          "IA, like you."]
P = ''.join(P_rows)
assert len(P) == 97 and sorted(P) == sorted(C), "letter multiset must match"
# ideal ciphertext of P with the same geometry
ideal = ''.join(''.join(P_rows[r][j] for r in range(H) if j < len(P_rows[r])) for j in range(W))
right_ok = ideal[42:] == C[42:]
print('multiset identical:', sorted(P) == sorted(C))
print('right 8 columns (ct[42:97]) identical:', right_ok)
diff = [i for i in range(97) if ideal[i] != C[i]]
print('ct positions differing from ideal:', len(diff), diff)
# Rule R (row-5 letter written one column late) for left columns 0..3
def ruleR(rows, ncols):
    out = []
    for c in range(ncols):
        out += [rows[r][c] for r in range(5)]
        if c > 0: out.append(rows[5][c-1])
        out.append(rows[6][c])
    return ''.join(out)
r = ruleR(P_rows, 4)
print('rule R cols0-3 :', repr(r)); print('actual ct[0:27]:', repr(C[:27]), r == C[:27])
print('tail ideal  :', repr(ideal[27:42])); print('tail actual :', repr(C[27:42]))
for row in lit_rows: print('|' + row + '|')
res = dict(post='https://www.reddit.com/r/ciphers/comments/1yokjfw/decode_this_one/',
           A=A, B=B, ciphertext=C, columns=cols, literal_rows=lit_rows, literal=literal,
           plaintext_grid=P_rows, plaintext=P,
           plaintext_readable="Okay, [\u241f] Y'know what, start hiding, they love guys? How? Just HOW you might just from the CIA, like you.",
           ideal_ciphertext=ideal, right_block_exact=right_ok, differing_positions=diff,
           ruleR_cols0_3_exact=(r == C[:27]))
os.makedirs('../results', exist_ok=True)
json.dump(res, open('../results/solution.json', 'w'), ensure_ascii=False, indent=1)
