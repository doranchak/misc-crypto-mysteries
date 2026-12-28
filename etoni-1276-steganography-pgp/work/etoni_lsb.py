"""ETONI 1276 clue-1 LSB scheme: encoder / decoder.

Scheme (recovered from etoni1276_clue1.png):
  * payload = message bytes + b"###ETONI_END###"
  * bits taken MSB-first from each byte
  * written into the least-significant bit of R, G, B of each pixel in turn,
    pixels in row-major order starting at (0,0)   [zsteg: b1,rgb,lsb,xy]

  decode:  python3.11 -I etoni_lsb.py decode in.png
  encode:  python3.11 -I etoni_lsb.py encode cover.png message.txt out.png
  selftest: python3.11 -I etoni_lsb.py selftest clue.png   (re-embeds the decoded payload, checks pixel identity)
"""
import sys, numpy as np
from PIL import Image

TERM = b"###ETONI_END###"

def decode(path):
    a = np.array(Image.open(path).convert('RGB'))
    bits = (a.reshape(-1) & 1)
    data = np.packbits(bits[:len(bits) // 8 * 8]).tobytes()
    end = data.find(TERM)
    if end < 0:
        raise ValueError('terminator not found')
    return data[:end]

def encode(cover, message: bytes):
    a = np.array(cover.convert('RGB')).copy()
    flat = a.reshape(-1)
    bits = np.unpackbits(np.frombuffer(message + TERM, dtype=np.uint8))
    if len(bits) > flat.size:
        raise ValueError('message too long: %d bits > %d capacity' % (len(bits), flat.size))
    flat[:len(bits)] = (flat[:len(bits)] & 0xFE) | bits
    return Image.fromarray(a, 'RGB')

if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'decode':
        sys.stdout.write(decode(sys.argv[2]).decode('utf-8', 'replace'))
    elif cmd == 'encode':
        msg = open(sys.argv[3], 'rb').read()
        encode(Image.open(sys.argv[2]), msg).save(sys.argv[4])
        print('wrote', sys.argv[4], len(msg), 'bytes +', len(TERM), 'terminator =', (len(msg) + len(TERM)) * 8, 'bits')
    elif cmd == 'selftest':
        im = Image.open(sys.argv[2]); msg = decode(sys.argv[2])
        re = encode(im, msg)
        same = np.array_equal(np.array(re), np.array(im.convert('RGB')))
        print('payload', len(msg), 'bytes; terminator ends at bit', (len(msg) + len(TERM)) * 8,
              '= pixel', (len(msg) + len(TERM)) * 8 / 3, '; re-embed identical to original:', same)
