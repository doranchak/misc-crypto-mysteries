# Extract the three ciphertexts from the raw selftext (Arctic Shift JSON) into results/
import json, re, sys, os
base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
st = json.load(open(os.path.join(base, 'src/post.json')))['data'][0]['selftext']
parts = re.split(r'\n\n(?:2\.|3\.)\n\n', st)
assert len(parts) == 3, len(parts)
def code_lines(s):
    return [l[4:] for l in s.split('\n') if l.startswith('    ')]
c1 = '\n'.join(code_lines(parts[0]))
c2 = '\n'.join(code_lines(parts[1]))
c3 = '\n'.join(code_lines(parts[2]))
for name, c in (('c1', c1), ('c2', c2), ('c3', c3)):
    with open(os.path.join(base, 'results', name + '_ciphertext.txt'), 'w', encoding='utf-8') as f:
        f.write(c)
    print(name, len(c), 'chars;', 'entities:', re.findall(r'&[a-z#0-9]+;', c)[:10])
print('c3 codepoint range', min(map(ord, c3)), max(map(ord, c3)))
print('c3 any >255?', [hex(ord(ch)) for ch in c3 if ord(ch) > 255])
print('c3 newlines', c3.count('\n'))
