"""Extract the bare number stream of each ad (Thomas Ernst's reading: roman = arabic,
book names ignored) from the transcription, and the list of 'a-b' ranges."""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(HERE, "..", "data", "refs.json")))
ROM = {'i': 1, 'v': 5, 'x': 10, 'l': 50, 'c': 100}
def rom(s):
    s = s.lower().replace('1', 'l')   # '1xvi' printed for lxvi
    t = 0
    for i, ch in enumerate(s):
        v = ROM[ch]
        if i + 1 < len(s) and ROM[s[i + 1]] > v: t -= v
        else: t += v
    return t
HEAD = {1: r'^.*?"The Hitchors,"', 2: r'^.*?For the rest\.', 3: r'^STAR\. —', 4: r'^S\. – 10 SNTNCES\. —', 5: r'^S\. —'}
TAIL = {1: '', 2: r'"Let the Lord.*$', 3: r'— 1\. The Book\.$', 4: r'— A\. STONE ALONE\.$', 5: ''}
TOK = re.compile(r"(?<![A-Za-z])(1x[vix]+|[ivxlcIVXLC]+(?=[.,;: ]|$)|\d+)(?:st)?", re.I)
def stream(ad, keep_head_one=True):
    t = D["ads"][str(ad)]["text"]
    t = re.sub(HEAD[ad], '', t)
    t = t.replace('lI. Cor', 'II. Cor')
    if TAIL[ad]: t = re.sub(TAIL[ad], '', t)
    # drop words that are not numerals but consist of roman letters
    t = re.sub(r'\b(Cantt?|Cor|Rev|Acts|Exo|Exod|Deut|Dan|Matt|Mark|Luke|Job|Lam|Mal|Psal?|Ps|Isa|Jer|Hos|Gen|John|Heb|Rom|Prov|Num|Sam|Ezek|Peter|Thess|Gsl|Gal|James|chap|Oxo|ox\.o)\.?', ' ', t, flags=re.I)
    t = re.sub(r'\bv\.(?= ?\d)', ' ', t)          # 'v.' = verse in ad 1
    t = re.sub(r'\bto\b', ' ', t)
    nums = []
    for m in TOK.finditer(t):
        s = m.group(1)
        nums.append(int(s) if s.isdigit() else rom(s))
    ranges = [(int(a), int(b)) for a, b in re.findall(r'(\d+) ?- ?(\d+)', t)]
    return nums, ranges, t
if __name__ == "__main__":
    allr = []
    for ad in range(1, 6):
        n, r, t = stream(ad)
        allr += r
        print(ad, len(n), ' '.join(map(str, n)))
        print('   ranges', r)
    asc = sum(a < b for a, b in allr); print('ranges total', len(allr), 'ascending', asc, 'equal', sum(a == b for a, b in allr))
