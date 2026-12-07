"""Decode transcription.txt with KEY; print each line as glyph-word=decoded."""
import sys, os
KEY = dict(x.split('=') for x in '2=я 3=у 4=е 6=г 7=о 9=а A=л B=р E=й N=д O=п T=ь U=ч Y=с a=в c=т f=т g=с h=к k=н l=х p=ю q=и s=ж t=ц u=п w=м x=ы y=з z=е'.split())
for kv in sys.argv[1:]:
    a, b = kv.split('='); KEY[a] = b
here = os.path.dirname(os.path.abspath(__file__))
for line in open(os.path.join(here, 'transcription.txt'), encoding='utf-8'):
    if line.startswith('#') or not line.strip(): continue
    lab, *ws = line.split()
    out = []
    for w in ws:
        d = ''.join(KEY.get(c, c) for c in w)
        out.append(f'{w}={d}')
    print(lab, ' '.join(out))
