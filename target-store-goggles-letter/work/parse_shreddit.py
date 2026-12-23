# Extract shreddit-comment author/score/body text from a saved new-Reddit (2024+) page
import re, html, sys, json
s = open(sys.argv[1], encoding='utf-8', errors='replace').read()
out = []
for m in re.finditer(r'<shreddit-comment\s([^>]*)>', s):
    attrs = dict(re.findall(r'([\w-]+)="([^"]*)"', m.group(1)))
    # body is in the next <div ... slot="comment" ...> ... </div>
    j = s.find('slot="comment"', m.end())
    k = s.find('</div>', j)
    body = s[j:k]
    body = html.unescape(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', body.split('>', 1)[-1]))).strip()
    out.append(dict(author=attrs.get('author'), thingid=attrs.get('thingId'), parentid=attrs.get('parentId'),
                    depth=attrs.get('depth'), score=attrs.get('score'), created=attrs.get('ariaLabel'), body=body))
json.dump(out, open(sys.argv[2], 'w'), indent=1, ensure_ascii=False)
print(len(out), 'comments')
