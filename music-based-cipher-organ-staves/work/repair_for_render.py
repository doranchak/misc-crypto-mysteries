"""Make a render-friendly copy of the ciphertext MusicXML (pitches untouched):
add <type> + <time-modification> to the triplet (dur 8) and sextuplet (dur 4) notes/rests,
mark whole-measure rests, and draw the pedal staff with an 8vb bass clef (the encoder wrote the
pedal notes an octave low, so with the 8vb clef they sit on the staff like the other two staves)."""
import sys, xml.etree.ElementTree as ET
src, dst = sys.argv[1], sys.argv[2]
tree = ET.parse(src); root = tree.getroot()
TUP = {8: ('eighth', 3, 2), 4: ('16th', 6, 4)}
for m in root.iter('measure'):
    for n in m.findall('note'):
        d = n.find('duration')
        if d is None: continue
        dur = int(d.text)
        if dur == 72 and n.find('rest') is not None:
            n.find('rest').set('measure', 'yes'); continue
        if dur in TUP and n.find('type') is None:
            typ, act, norm = TUP[dur]
            t = ET.Element('type'); t.text = typ
            tm = ET.Element('time-modification')
            a = ET.SubElement(tm, 'actual-notes'); a.text = str(act)
            b = ET.SubElement(tm, 'normal-notes'); b.text = str(norm)
            kids = list(n); idx = kids.index(n.find('voice')) + 1
            n.insert(idx, t); n.insert(idx + 1, tm)
for clef in root.iter('clef'):
    if clef.get('number') == '3':
        c = ET.SubElement(clef, 'clef-octave-change'); c.text = '-1'
tree.write(dst, encoding='UTF-8', xml_declaration=True)
