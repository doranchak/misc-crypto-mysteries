"""Print the transcription decoded with a (partial) key file: lines 'N=x' or 'N=xy' (x = letter, ? = unknown)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tx import parse


def load_key(path):
    k = {}
    for line in open(path):
        line = line.split('#')[0].strip()
        for item in line.split():
            n, v = item.split('=')
            k[int(n)] = v
    return k


def render(lines, key, numbers=False):
    out = []
    for lab, toks in lines:
        s = []
        for t in toks:
            if t[0] == 'c':
                v = key.get(t[1], '?')
                s.append(f'{v}' if not numbers else f'{t[1]}:{v}')
                if numbers:
                    s.append(' ')
            elif t[0] == 'w':
                s.append(' [' + t[1] + '] ')
            elif t[0] == 'gap':
                s.append(' ### ')
            elif t[0] == 'u':
                s.append('¿')
            elif t[0] == 'p':
                s.append(' / ')
        out.append(f'{lab}  ' + ''.join(s))
    return '\n'.join(out)


if __name__ == '__main__':
    key = load_key(sys.argv[1])
    print(render(parse(), key, numbers='-n' in sys.argv))
