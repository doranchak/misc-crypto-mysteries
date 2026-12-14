"""Re-encode the recovered flag with the reconstructed recipe and check it
reproduces the posted 5,888-character string byte for byte.

Recipe (what a CyberChef user would click):
  plaintext + "\n" (as from `echo`)
  -> To Base64
  -> To Hex (delimiter: space)            e.g. "51 30 6c ..."
  -> To Morse Code (letter delim: space, word delim: line feed)
  -> To Braille (North American Braille ASCII: '.'->U+2828, '-'->U+2824, ' '->U+2800)
  -> To Hex (delimiter: space)            UTF-8 bytes "e2 a0 a8 ..."
  -> To Base64
"""
import base64, os, sys
here = os.path.dirname(os.path.abspath(__file__))
MORSE = {'A':'.-','B':'-...','C':'-.-.','D':'-..','E':'.','F':'..-.','0':'-----','1':'.----','2':'..---',
         '3':'...--','4':'....-','5':'.....','6':'-....','7':'--...','8':'---..','9':'----.'}
# Braille ASCII (Unicode braille dot numbers) for the three characters used
BRAILLE_ASCII = {'.': '⠨',  # dots 4-6
                 '-': '⠤',  # dots 3-6
                 ' ': '⠀',  # blank cell
                 '\n': '\n'}

def encode(pt: str) -> str:
    l5 = (pt + '\n').encode()
    l4 = base64.b64encode(l5).decode()                       # Q0lU...Cg==
    l3 = ' '.join('%02x' % b for b in l4.encode())           # 51 30 6c ...
    morse = '\n'.join(' '.join(MORSE[c] for c in w.upper()) for w in l3.split(' '))
    l2 = ''.join(BRAILLE_ASCII[c] for c in morse)
    l1 = ' '.join('%02x' % b for b in l2.encode('utf-8'))
    return base64.b64encode(l1.encode()).decode()

if __name__ == '__main__':
    ct = open(os.path.join(here, 'ciphertext_queue.txt')).read().strip()
    flag = sys.argv[1] if len(sys.argv) > 1 else open(os.path.join(here, '../results/plaintext.txt')).read().strip()
    out = encode(flag)
    print('re-encoded length', len(out), 'identical to post:', out == ct)
