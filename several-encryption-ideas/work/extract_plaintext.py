# Write private/plaintext_yefim.txt from u/YefimShifrin's comment m3qmtdk (the three spoiler paragraphs).
# The unredacted archive copy lives in private/comments_full.json (git-ignored: the passage is copyrighted);
# src/comments.json is the same archive with that passage redacted.
import os, re, json
base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = os.path.join(base, 'private/comments_full.json')
d = json.load(open(src))['data']
body = [x for x in d if x['id'] == 'm3qmtdk'][0]['body']
paras = re.findall(r'>!(.*?)!<', body, re.S)
open(os.path.join(base, 'private/plaintext_yefim.txt'), 'w').write('\n'.join(paras) + '\n')
print(len(paras), 'paragraphs,', sum(c.isalpha() for c in ''.join(paras)), 'letters')
