"""Extract the posted string from the Arctic Shift post JSON and undo Reddit's
new-editor markdown escaping (backslash before punctuation)."""
import json, re, sys, os
here = os.path.dirname(os.path.abspath(__file__))
root = os.path.dirname(here)
post = json.load(open(os.path.join(root, 'src', 'post_9rmn3z.json')))['data'][0]
st = post['selftext']
paras = [p for p in st.split('\n\n') if p.strip() and p.strip() != '&#x200B;']
raw_md = paras[2]
# undo markdown escapes: "\X" -> "X" for ASCII punctuation X
plain = re.sub(r'\\([!-/:-@\[-`{-~])', r'\1', raw_md)
open(os.path.join(root, 'results', 'ciphertext_markdown.txt'), 'w').write(raw_md + '\n')
open(os.path.join(root, 'results', 'ciphertext.txt'), 'w').write(plain + '\n')
print(len(raw_md), len(plain))
print(plain)
print(paras[3])
