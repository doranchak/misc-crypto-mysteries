import sys
c=''.join(l.strip() for l in open(sys.argv[1]))
print(' '.join(str(ord(ch)-65) for ch in c))
