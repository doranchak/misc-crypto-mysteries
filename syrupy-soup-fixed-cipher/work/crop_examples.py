# Crop example-word images (img/words/ex_<word>.jpg) and the quoted words (img/words/<line>_<i>.jpg).
# The position->word map for the copyrighted part of the paragraph is kept out of the repo on purpose;
# pass it as argv[3] (JSON: {"p5.4": ["it","ti",""] , ...}).
import json, sys, re
from PIL import Image
im = Image.open(sys.argv[1]).convert('RGB'); W = json.load(open(sys.argv[2]))['lines']
ann = json.load(open(sys.argv[4])); out = sys.argv[5]
def box(key):
    ln, i = key.split('.'); return W[ln][int(i)][1:]
for key in ann['quoted']:
    im.crop(tuple(box(key))).save(f'{out}/{key.replace(".","_")}.jpg', quality=85)
if sys.argv[3] != '-':
    ex = json.load(open(sys.argv[3])); lst = []
    for key, (plain, written, note) in ex.items():
        name = 'ex_' + re.sub(r'[^a-z]', '', plain.lower())
        im.crop(tuple(box(key))).save(f'{out}/{name}.jpg', quality=85)
        lst.append([plain, written, note, f'img/words/{name}.jpg'])
    lst.sort(key=lambda r: (len(re.sub(r'[^A-Za-z]','',r[0])), r[0].lower()))
    json.dump(lst, open(sys.argv[6], 'w'), indent=1)
