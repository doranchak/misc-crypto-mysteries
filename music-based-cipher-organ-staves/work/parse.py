"""Parse ciphertext.musicxml into a flat event list (JSON)."""
import sys, json, xml.etree.ElementTree as ET
ALT = {None: '', '1': '#', '-1': 'b', '2': 'x', '-2': 'bb'}
STEPS = 'CDEFGAB'; SEMI = {'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}
def parse(path):
    root = ET.parse(path).getroot()
    out = []
    for m in root.find('part').findall('measure'):
        mn = int(m.get('number')); pos = 0; key = None
        for el in m:
            if el.tag == 'attributes':
                k = el.find('key')
                if k is not None: key = int(k.find('fifths').text)
            elif el.tag == 'backup': pos -= int(el.find('duration').text)
            elif el.tag == 'forward': pos += int(el.find('duration').text)
            elif el.tag == 'note':
                ev = dict(measure=mn, key=key, staff=int(el.find('staff').text), voice=int(el.find('voice').text))
                ev['grace'] = el.find('grace') is not None
                ev['cue'] = el.find('cue') is not None
                ev['rest'] = el.find('rest') is not None
                d = el.find('duration'); ev['dur'] = int(d.text) if d is not None else 0
                ev['pos'] = pos
                ty = el.find('type'); ev['type'] = ty.text if ty is not None else None
                p = el.find('pitch')
                if p is not None:
                    s = p.find('step').text; a = p.find('alter'); o = int(p.find('octave').text)
                    alt = int(a.text) if a is not None else 0
                    ev.update(step=s, alter=alt, octave=o, name=s + ALT[a.text if a is not None else None] + str(o),
                              midi=12 * (o + 1) + SEMI[s] + alt, diatonic=7 * o + STEPS.index(s))
                acc = el.find('accidental'); ev['acc'] = acc.text if acc is not None else None
                nots = el.find('notations'); ev['marks'] = []
                if nots is not None:
                    for c in nots.iter():
                        if c.tag in ('arpeggiate', 'trill-mark', 'tremolo'): ev['marks'].append(c.tag)
                out.append(ev)
                if not ev['grace']: pos += ev['dur']
    return out
if __name__ == '__main__':
    evs = parse(sys.argv[1])
    json.dump(evs, open(sys.argv[2], 'w'), indent=0)
    print(len(evs), 'events')
