# Treat the seek answers as operations and apply them to the reply phrase (contains the answers).
M={'A':'.-','B':'-...','C':'-.-.','D':'-..','E':'.','F':'..-.','G':'--.','H':'....','I':'..','J':'.---','K':'-.-','L':'.-..','M':'--',
   'N':'-.','O':'---','P':'.--.','Q':'--.-','R':'.-.','S':'...','T':'-','U':'..-','V':'...-','W':'.--','X':'-..-','Y':'-.--','Z':'--..',
   '0':'-----','1':'.----','2':'..---','3':'...--','4':'....-','5':'.....','6':'-....','7':'--...','8':'---..','9':'----.'}
R={v:k for k,v in M.items()}
A='ABCDEFGHIJKLMNOPQRSTUVWXYZ'
def caesar(s,k): return ''.join(A[(A.index(c)+k)%26] if c in A else c for c in s)
def atbash(s): return ''.join(A[25-A.index(c)] if c in A else c for c in s)
phrase='SNAKE FOR LOTUS BUTTERFLY'
words=phrase.split()
def morse_words(ws): return [[M[c] for c in w] for w in ws]
def dec(codes): return ''.join(R.get(c,'?') for c in codes)
mw=morse_words(words)
swap=lambda c:c.translate(str.maketrans('.-','-.'))
print('Morse:',' / '.join(' '.join(w) for w in mw))
print('each code reversed     :',' '.join(dec([c[::-1] for c in w]) for w in mw))
print('dots<->dashes          :',' '.join(dec([swap(c) for c in w]) for w in mw))
print('reversed+swapped       :',' '.join(dec([swap(c[::-1]) for c in w]) for w in mw))
whole=' / '.join(' '.join(w) for w in mw)[::-1]
print('whole Morse reversed   :',' '.join(dec(w.split()) for w in whole.split(' / ')))
for k in (3,-3):
    for lab,s in (('reversed codes',' '.join(dec([c[::-1] for c in w]) for w in mw)),('swapped',' '.join(dec([swap(c) for c in w]) for w in mw)),
                  ('whole reversed',' '.join(dec(w.split()) for w in whole.split(' / '))),('atbash',atbash(phrase))):
        print('caesar%+d of %-15s: %s'%(k,lab,caesar(s,k)))
# Morse as binary (dot=0/dash=1 and reverse) per word
for lab,f in (('dot0 dash1',lambda c:c.replace('.','0').replace('-','1')),('dot1 dash0',lambda c:c.replace('.','1').replace('-','0'))):
    b=''.join(f(c) for w in mw for c in w)
    print(lab,len(b),b, ' -> 5-bit A=0/1:',''.join(A[int(b[i:i+5],2)%26] for i in range(0,len(b)-4,5)))
