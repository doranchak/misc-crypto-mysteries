"""Decode transcription_final.txt. L18 words 1-9 are reversed (written right-to-left)."""
import os
KEY = {'9':'а','u':'б','a':'в','6':'г','N':'д','4':'е','s':'ж','y':'з','q':'и','E':'й','h':'к','A':'л',
       'w':'м','k':'н','7':'о','B':'р','g':'с','f':'т','3':'у','z':'У','F':'ф','l':'х','t':'ц','Y':'ч',
       'c':'ш','C':'щ','x':'ы','T':'ь','e':'э','O':'ю','2':'я','U':'?'}
PI = {'u'}  # glyph shared by б and п; resolved per word below
BP = {  # word index in the whole text -> 'п' where the shared glyph is п (filled by context)
}
here = os.path.dirname(os.path.abspath(__file__))
def lines():
    for line in open(os.path.join(here, 'transcription_final.txt'), encoding='utf-8'):
        if line.startswith('#') or not line.strip(): continue
        lab, *ws = line.split()
        yield lab, ws
def dec(w):
    return ''.join(KEY.get(c, c) for c in w if c not in '!^')
if __name__ == '__main__':
    for lab, ws in lines():
        d = [dec(w) for w in ws]
        if lab == 'L18':
            d = [x[::-1] for x in d][::-1]
        print(lab, ' '.join(d))
