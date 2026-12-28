"""Extract post body and comments from the saved Reddit thread HTML (stdlib only)."""
import re, json, sys, html as H
s = open(sys.argv[1], encoding='utf-8').read()
def text(fragment):
    fragment = re.sub(r'<(br|/p|/li|/div)[^>]*>', '\n', fragment)
    return H.unescape(re.sub(r'<[^>]+>', '', fragment)).strip()
out = {}
m = re.search(r'<shreddit-post [^>]*>', s)
attrs = dict(re.findall(r'([\w-]+)="([^"]*)"', m.group(0)))
out['post'] = {k: attrs.get(k) for k in ['author', 'post-title', 'created-timestamp', 'score', 'comment-count', 'permalink']}
# body: div with slot="text-body"
i = s.find('slot="text-body"')
j = s.find('</shreddit-post>', i) if i >= 0 else -1
out['body'] = text(s[i:j]) if i >= 0 else None
coms = []
for cm in re.finditer(r'<shreddit-comment ([^>]*)>', s):
    a = dict(re.findall(r'([\w-]+)="([^"]*)"', cm.group(1)))
    k = s.find('slot="comment"', cm.end())
    e = s.find('</div>', s.find('</p>', k))
    seg = s[k:s.find('<shreddit-comment-action-row', k)]
    coms.append({'author': a.get('author'), 'depth': a.get('depth'), 'thingid': a.get('thingid'), 'parentid': a.get('parentid'),
                 'created': a.get('created'), 'score': a.get('score'), 'text': text('<x ' + seg)})
out['comments'] = coms
json.dump(out, open(sys.argv[2], 'w'), indent=1, ensure_ascii=False)
