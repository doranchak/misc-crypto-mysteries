import sys, os, glob, json, subprocess, difflib
S = "/Users/doranchak/Library/CloudStorage/GoogleDrive-doranchak@gmail.com/My Drive/Crypto/Crimo cipher/attachments/Crimo cipher - full book - image scans"
TMP = sys.argv[1]
def key(s):
    b=os.path.basename(s); return int(b.split('(')[1].split(')')[0]) if '(' in b else 0
fs = sorted(glob.glob(S+'/*.jpg'), key=key)
pages = json.load(open('pages.json'))['pages_raw']
out = {}
for i in range(1, 28):
    f = fs[i]
    base = f'{TMP}/ocr_{i:02d}'
    if not os.path.exists(base+'.txt'):
        subprocess.run(['tesseract', f, base, '--psm', '6', '-c', "tessedit_char_whitelist=0123456789'`"], capture_output=True)
    lines = [l.strip() for l in open(base+'.txt') if l.strip()]
    out[i] = lines
    ocr = ''.join(lines)
    ref = pages[(i-1) % 9]
    sm = difflib.SequenceMatcher(None, ref, ocr, autojunk=False)
    ops = [op for op in sm.get_opcodes() if op[0] != 'equal']
    lens = sorted(set(len(l) for l in lines))
    print(f'page {i:2d}: rows={len(lines)} rowlens={lens} ocrlen={len(ocr)} diffs={len(ops)}',
          [(op[0], op[1], ref[op[1]:op[2]], ocr[op[3]:op[4]]) for op in ops][:8])
json.dump(out, open('ocr_lines.json','w'))
