"""Usage: python3 -I strip_story_text.py <temple.json> <arizona.json>
Keep full text only for passages whose name also occurs in the Arizona page (needed for the comparison);
replace the rest of The Temple of No's story text by its length and SHA-1, plus its outgoing links."""
import json, sys, hashlib, re
t = json.load(open(sys.argv[1])); az = {p['name'] for p in json.load(open(sys.argv[2]))['passages']}
for p in t['passages']:
    if p['name'] in az or p['text'].startswith('[image data'):
        continue
    txt = p['text']
    p['links'] = [m.split('|')[-1] for m in re.findall(r'\[\[([^\]]*)\]\]', txt)]
    p['text'] = '[story text omitted: %d chars, sha1 %s]' % (len(txt), hashlib.sha1(txt.encode()).hexdigest())
json.dump(t, open(sys.argv[1], 'w'), indent=1, ensure_ascii=False)
