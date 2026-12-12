# Re-encrypt the plaintext with a standard Porta implementation, using the recovered
# per-letter row sequence, and check it reproduces the posted ciphertext exactly.
def porta(text,rows):
    out=[];k=0
    for ch in text:
        if not ch.isalpha(): out.append(ch); continue
        r=(ord(rows[k].upper())-65)//2; k+=1
        i=ord(ch.lower())-97
        if i<13: out.append(chr(97+13+(i+r)%13))
        else:    out.append(chr(97+((i-13-r)%13)))
    return ''.join(out)
P='how many treasure chest are seen in memeland'
C='tak yzbm hdqoeifs ovsgf zds gsqm wm ysnqxzbp'
rows='YCYYYYYYCYCCYYCYCCYCYCCYCYCCCYCCYYYYY'
assert porta(P,rows)==C and porta(C,rows)==P
print('Porta(plaintext, rows) == ciphertext:',porta(P,rows)==C)
print('Porta(ciphertext, rows) == plaintext:',porta(C,rows)==P)
print('rows:',rows)
