import json,collections,math
d=json.load(open('cipher.json')); full=d['full']
X=".¿ç¡,µ˛qyϕ"; Y="•*-ˇ'∆˚˘¥ºπΩÔ∞#?^"
DEL=712; s=full[:DEL]+full[DEL+1:]
bold_full=set(i+3 for i in d['bold_body_idx'])  # body idx -> full idx
bold=set((i if i<DEL else i-1) for i in bold_full if i!=DEL)
bs=''.join('0' if c in X else '1' for c in s)
vals=[int(bs[i:i+8],2) for i in range(0,len(bs)-7,8)]
txt=''.join(chr(v) for v in vals)
# per char: 8-symbol groups
groups=collections.defaultdict(list)
for k,ch in enumerate(txt): groups[ch].append(s[8*k:8*k+8])
for ch in 'e t'.split(' ')+[' ']:
    print(repr(ch),groups[ch][:8])
# symbol usage by bit position
print('symbol x bitpos (0=MSB)')
for c in X+Y:
    row=[sum(1 for k in range(len(vals)) if s[8*k+b]==c) for b in range(8)]
    if sum(row): print(f'{c:>2}',row,sum(row))
# within-class sequence: is next symbol predictable? transitions
seq0=[c for c in s if c in X]; seq1=[c for c in s if c in Y]
print('class0 count',len(seq0),'class1',len(seq1))
# bold
print('bold count',len(bold))
for i in sorted(bold):
    k=i//8; b=i%8
    print(i,s[i],'char',k,repr(txt[k]) if k<len(txt) else None,'bit',b, end=' | ')
print()
