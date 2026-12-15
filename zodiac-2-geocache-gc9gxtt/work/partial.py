# Partial key from the 34-letter crib in the reversed last two rows; show the grid
import os
H = os.path.dirname(os.path.abspath(__file__))
rd = lambda p: ''.join(open(p).read().split())
V = {'v1': rd(os.path.join(H, '../results/old_ascii_from_page_2023.txt')),
     'v2': rd(os.path.join(H, '../results/current_ascii_from_page.txt'))}
crib = 'IHOPEYOUAREHAVINGLOTSOFFUNINTRYING'
for k, c in V.items():
    tail = c[306:][::-1]
    key = {}
    for s, p in zip(tail, crib):
        assert key.setdefault(s, p) == p
    print(k, len(key), 'symbols keyed; covers', sum(ch in key for ch in c), 'of 340 cells')
    for r in range(20):
        row = c[r*17:(r+1)*17]
        print('%2d ' % (r+1) + ' '.join(key.get(ch, '.') for ch in row) + '    ' + row)
