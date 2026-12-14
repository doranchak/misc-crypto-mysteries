import json, itertools, collections
G = json.load(open('results/groups.json'))
G = [g for g in G if g['n'] > 0]
MORSE = {'.-':'A','-...':'B','-.-.':'C','-..':'D','.':'E','..-.':'F','--.':'G','....':'H','..':'I','.---':'J','-.-':'K','.-..':'L','--':'M','-.':'N','---':'O','.--.':'P','--.-':'Q','.-.':'R','...':'S','-':'T','..-':'U','...-':'V','.--':'W','-..-':'X','-.--':'Y','--..':'Z',
 '.-.-.-':'.','--..--':',','..--..':'?','.----.':"'",'-.-.--':'!','-..-.':'/','-.--.':'(','-.--.-':')','.-...':'&','---...':':','-.-.-.':';','-...-':'=','.-.-.':'+','-....-':'-','..--.-':'_','.-..-.':'"','.--.-.':'@'}
for d in range(10):
    MORSE[('.'*d + '-'*(5-d)) if d<=5 else ('-'*(d-5)+'.'*(10-d))] = str(d)
base = {1:30,2:18,3:11}
STEPS='CDEFGAB'
def feats(n, prev):
    nm = n['name']; step = nm[0]; octv = int(nm[-1]); dia = 7*octv + STEPS.index(step)
    pos = dia - base[n['staff']]
    f = {}
    f['cue'] = n['cue']
    f['line'] = pos % 2 == 0
    f['treble'] = n['staff'] == 1
    f['s3'] = n['staff'] == 3
    f['s2'] = n['staff'] == 2
    f['altered'] = n['acc'] in ('sharp','flat')
    f['hasacc'] = n['acc'] is not None
    f['sharp'] = n['acc'] == 'sharp'
    f['flat'] = n['acc'] == 'flat'
    f['natural'] = n['acc'] == 'natural'
    f['up'] = prev is not None and n['midi'] > prev['midi']
    f['pos_hi'] = pos >= 4
    f['midi_odd'] = n['midi'] % 2 == 1
    f['black'] = n['midi'] % 12 in (1,3,6,8,10)
    return f
names = list(feats(G[0]['notes'][0], None).keys())
for fname in names:
    for inv in (False, True):
        out = []; ok = 0
        prev = None
        for g in G:
            code = ''
            for n in g['notes']:
                v = feats(n, prev)[fname] ^ inv
                code += '-' if v else '.'
                prev = n
            ch = MORSE.get(code)
            out.append(ch if ch else '#')
            ok += ch is not None
        print('%-9s inv=%d valid=%2d/29  %s' % (fname, inv, ok, ''.join(out)))
