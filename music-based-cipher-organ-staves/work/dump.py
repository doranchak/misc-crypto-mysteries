import sys, xml.etree.ElementTree as ET
t = ET.parse(sys.argv[1]); root = t.getroot()
part = root.find('part')
for m in part.findall('measure'):
    print('=== measure', m.get('number'), {k:v for k,v in m.attrib.items()})
    pos = 0
    for el in m:
        if el.tag == 'attributes':
            k = el.find('key')
            print('  [attributes] key fifths=', k.find('fifths').text if k is not None else None, ET.tostring(el, encoding='unicode').replace('\n','').replace(' ','')[:300] if m.get('number')!='1' else '')
        elif el.tag == 'backup':
            d = int(el.find('duration').text); pos -= d
            print('  [backup %d] pos=%d' % (d,pos))
        elif el.tag == 'forward':
            d = int(el.find('duration').text); pos += d
            print('  [forward %d] pos=%d' % (d,pos))
        elif el.tag == 'note':
            parts = []
            flags = [c.tag for c in el if c.tag in ('grace','cue','chord','rest')]
            p = el.find('pitch')
            if p is not None:
                s = p.find('step').text; a = p.find('alter'); o = p.find('octave').text
                parts.append('%s%s%s' % (s, {None:'', '1':'#','-1':'b','2':'x','-2':'bb'}[a.text if a is not None else None], o))
            acc = el.find('accidental')
            d = el.find('duration'); ty = el.find('type')
            dots = len(el.findall('dot'))
            tm = el.find('time-modification')
            v = el.find('voice').text; st = el.find('staff').text
            nots = el.find('notations')
            ntags = []
            if nots is not None:
                for c in nots.iter():
                    if c.tag != 'notations': ntags.append(c.tag + (('('+','.join('%s=%s'%kv for kv in c.attrib.items())+')') if c.attrib else '') + ((':'+c.text.strip()) if c.text and c.text.strip() else ''))
            other = [c.tag for c in el if c.tag not in ('grace','cue','chord','rest','pitch','accidental','duration','type','voice','staff','notations','dot','time-modification')]
            print('  pos=%3d st=%s v=%s %-6s %-14s acc=%-8s dur=%-4s type=%-8s dots=%d %s %s %s' % (pos, st, v, ','.join(flags), ' '.join(parts), acc.text if acc is not None else '', d.text if d is not None else '-', ty.text if ty is not None else '-', dots, ('tm=%s' % ET.tostring(tm,encoding='unicode').replace('\n','').replace(' ','')) if tm is not None else '', ' '.join(ntags), other))
            if d is not None and 'chord' not in flags:
                pos += int(d.text)
        elif el.tag == 'barline':
            print('  [barline]', ET.tostring(el, encoding='unicode').replace('\n','').replace(' ',''))
        else:
            print('  [%s]' % el.tag)
