import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
def overlay(pt, src=os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'ciphertext.txt')):
    t = open(src).read(); out = []; i = 0
    for ch in t:
        if ch.isalpha(): out.append(pt[i]); i += 1
        else: out.append(ch)
    return ''.join(out)
if __name__ == '__main__':
    print(overlay(open(sys.argv[1]).read().strip()))
