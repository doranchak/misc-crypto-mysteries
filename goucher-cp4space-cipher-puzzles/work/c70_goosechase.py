"""Cipher 70 'Wild goose chase': ROT13 the 35 instructions, then carry them out on a 15x15 Scrabble board.
Each step's reasoning is in the comments. The board ends with two materials, PLATINUM (column 13)
and PINE (column 3); platinum is denser, so the password is 'platinumpine' (accepted by the blog).
Writes results/70_plain.txt (the decoded instructions + the board after the key steps)."""
import codecs, copy, os
B = os.path.dirname(os.path.abspath(__file__)) + '/..'
post = open(B + '/src/puzzles/70.txt').read().split('=== COMMENTS')[0].split('\n', 4)[4]
steps = codecs.decode(post, 'rot13')
G = [['.'] * 16 for _ in range(16)]          # G[row][col], 1-based, row 1 at the top
log = []
def show(title):
    log.append(title); log.extend(f'{r:2d}  ' + ''.join(G[r][1:16]) for r in range(1, 16)); log.append('')
def put(r, c, s, down=False):
    for i, ch in enumerate(s):
        y, x = (r + i, c) if down else (r, c + i)
        assert G[y][x] in ('.', ch), (y, x, G[y][x], ch); G[y][x] = ch
def swap(a, b): G[a[0]][a[1]], G[b[0]][b[1]] = G[b[0]][b[1]], G[a[0]][a[1]]
def comps():
    seen, out = set(), []
    for r in range(1, 16):
        for c in range(1, 16):
            if G[r][c] != '.' and (r, c) not in seen:
                st, comp = [(r, c)], []; seen.add((r, c))
                while st:
                    y, x = st.pop(); comp.append((y, x))
                    for yy, xx in ((y+1, x), (y-1, x), (y, x+1), (y, x-1)):
                        if 1 <= yy <= 15 and 1 <= xx <= 15 and G[yy][xx] != '.' and (yy, xx) not in seen:
                            seen.add((yy, xx)); st.append((yy, xx))
                out.append(comp)
    return sorted(out, key=len, reverse=True)
# 1-3: black king on e8 -> Dynkin diagram E8 = chain of 7 nodes with a branch at the 3rd = skeleton of 3-methylheptane (15 chars = row 8)
put(8, 1, '3-METHYLHEPTANE')
# 4: left column = the perfect number 33550336 (8 digits, contains the 3); bottom-left square = 6, also perfect
put(8, 1, '33550336', down=True)
# 5: preantepenultimate row = row 12: 0LIGOSACCHARIDE (the digit 0 doubles as O)
put(12, 1, '0LIGOSACCHARIDE')
# 6: clue numbers = columns: (1) 33550336 is triangular (T_8191); (3) contraction MAPPING theorem; (5) METRONOME (anagram of monotreme,
#    'My marvellous monotreme'); (7) SYZYGY; (9) METHODICAL; (11) IMPECCABLE (un-peck-able); (13) PAINTING; (15) BEELZEBUB
put(8, 3, 'MAPPING', True); put(6, 5, 'METRONOME', True); put(5, 7, 'SYZYGY', True); put(5, 9, 'METHODICAL', True)
put(6, 11, 'IMPECCABLE', True); put(7, 13, 'PAINTING', True); put(7, 15, 'BEELZEBUB', True)
# 7: row 10 = 5-PROPYLDECANOL (hyphen + P,A,R,O,L,E fill the even columns)
put(10, 1, '5-PROPYLDECANOL'); show('after step 7')
# 8: swap A (heptAne) <-> O (decanOl): 3-methylheptone, 5-propyldecanal, and column 13 PAINTING -> POINTING
swap((8, 13), (10, 14))
# 9-10: X under POINTING makes row 15 read E X B (E cross B ~ Poynting vector); correct POINTING -> POYNTING
G[15][13] = 'X'; G[9][13] = 'Y'
# 11-12: strip the side chains 5-propyl (leaves DECANAL: pertaining to a dean) and 3-methyl
for c in range(1, 9): G[10][c] = G[8][c] = '.'
show('after step 12')
# 13-14: Graham's number ends ...2464195387, penultimate digit n = 8: undo step 8
swap((8, 13), (10, 14))
# 15-16: column 1 rows 11-15 = 5,0,3,3,6 -> 8,0,3,8,6 = 80386 (processor), then remove it
G[11][1] = '8'; G[14][1] = '8'; assert ''.join(G[r][1] for r in range(11, 16)) == '80386'
for r in range(11, 16): G[r][1] = '.'
# 17: drink 8 glasses of wine. 18: remaining digit 3 (9,1) <-> letter above the X (14,13)
swap((9, 1), (14, 13))
# 19: remove B, U, Z
rem19 = [(r, c, G[r][c]) for r in range(1, 16) for c in range(1, 16) if G[r][c] in 'BUZ']
for r, c, _ in rem19: G[r][c] = '.'
# 20: cycle L(10,15)->(9,13), Y(9,13)->(9,11), E(9,11)->(10,15): column 15 all E, row 9 reads G A R G O Y L E
G[9][13], G[9][11], G[10][15] = G[10][15], G[9][13], G[9][11]
# 21: remove CANOE (row 10). 22: put back the B at (13,11): column 11 reads CABLE (Vince Cable)
assert ''.join(G[10][11:16]) == 'CANOE'
for c in range(11, 16): G[10][c] = '.'
G[13][11] = 'B'; show('after step 22')
# 23: remove 'ME' (rows 6-7, col 5) and everything outside the largest component
big = set(comps()[0])
for r in range(1, 16):
    for c in range(1, 16):
        if (r, c) not in big: G[r][c] = '.'
# 24: each A to the lowest empty square of its column (never upward): column 13 now reads LATIN3X ('Latin 3X')
for c in range(1, 16):
    for r in range(15, 0, -1):
        if G[r][c] == 'A':
            low = max([y for y in range(1, 16) if G[y][c] == '.'] or [0])
            if low > r: G[r][c] = '.'; G[low][c] = 'A'
assert ''.join(G[r][13] for r in range(9, 16)) == 'LATIN3X'
# 25: second-largest component one square down
sec = comps()[1]; vals = {p: G[p[0]][p[1]] for p in sec}
for r, c in sec: G[r][c] = '.'
for (r, c), v in vals.items(): G[r + 1][c] = v
# 26: 'today' in Latin = HODIE, all in column 9: remove those tiles
for r in (6, 8, 9, 10, 11): G[r][9] = '.'
# 27: the second-largest component is H-shaped: white bishop (#) where the H was
G[8][9] = '#'
# 28: columns 6, 7 and 8 each hold one letter (S, A, C). Removing columns 7+8 leaves CHARIOT in row 12;
#     either choice gives the same answer
G[15][7] = G[12][8] = '.'
# 29: the bishop threatens I, I and the consonant N (12,5): swap them
swap((8, 9), (12, 5))
# 30: the lowest empty square of column 13 is row 8, where NEPT_NE needs a U: the 3 becomes U
G[14][13] = 'U'
# 31: my middle initial (Adam P. Goucher): the P at (7,13) drops into (8,13); the other P's are blocked
G[8][13], G[7][13] = 'P', '.'
# 32: swap the X with the highest tile (the M at (5,9))
swap((15, 13), (5, 9))
# 33: swap G and E in row 15: the bishop now sits above O-M-G, and column 3 reads PINE
swap((15, 3), (15, 5))
# 34: RIDE -> RIOT (row 12 CHARIDE -> CHARIOT)
s = ''.join(G[12][1:16]); i = s.find('RIDE')
for k, ch in enumerate('RIOT'): G[12][1 + i + k] = ch
show('final board')
col = lambda c, a, b: ''.join(G[r][c] for r in range(a, b + 1))
assert col(13, 8, 15) == 'PLATINUM' and col(3, 12, 15) == 'PINE'
# 35: two materials, in decreasing density: platinum (21.4 g/cm3) then pine (~0.5)
answer = 'platinumpine'
open(B + '/results/70_plain.txt', 'w').write('DECODED INSTRUCTIONS (ROT13)\n\n' + steps.strip() + '\n\nBOARD\n\n' + '\n'.join(log) +
    f'\nMaterials: PLATINUM (col 13) and PINE (col 3) -> password: {answer}\n')
print('\n'.join(log[-17:])); print('password:', answer)
