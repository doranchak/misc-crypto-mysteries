"""Decode the sharedStrings of 'Test for fonts.xlsx'.
Hypothesis: Windows-1251 (Cyrillic) bytes were turned into Unicode with the
IBM PC code page 437 table.  Fix = re-encode as cp437, decode as cp1251.
Usage: python3 -I decode_strings.py <unzipped xlsx dir> <out json>
"""
import sys, json, re
import xml.etree.ElementTree as ET
NS = {'m': 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
d = sys.argv[1]
root = ET.parse(d + '/xl/sharedStrings.xml').getroot()
strings = []
for si in root.findall('m:si', NS):
    strings.append(''.join(t.text or '' for t in si.iter('{%s}t' % NS['m'])))

def fix(s):
    return s.encode('cp437').decode('cp1251')

out = []
for i, s in enumerate(strings):
    nonascii = sorted({c for c in s if ord(c) > 127})
    try:
        f = fix(s); ok = True
    except Exception as e:
        f = 'ERR ' + repr(e); ok = False
    out.append({'index': i, 'raw': s, 'fixed': f, 'roundtrip': ok,
                'raw_nonascii': ''.join(nonascii),
                'raw_codepoints': ' '.join('U+%04X' % ord(c) for c in nonascii)})
    print(i, ok, f)
json.dump(out, open(sys.argv[2], 'w'), ensure_ascii=False, indent=1)
