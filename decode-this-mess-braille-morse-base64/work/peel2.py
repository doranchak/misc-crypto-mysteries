import os, base64
here=os.path.dirname(os.path.abspath(__file__))
s=open(os.path.join(here,'../results/layer2_braille.txt'),encoding='utf-8').read()
MORSE={'.-':'A','-...':'B','-.-.':'C','-..':'D','.':'E','..-.':'F','--.':'G','....':'H','..':'I','.---':'J','-.-':'K','.-..':'L','--':'M','-.':'N','---':'O','.--.':'P','--.-':'Q','.-.':'R','...':'S','-':'T','..-':'U','...-':'V','.--':'W','-..-':'X','-.--':'Y','--..':'Z',
'-----':'0','.----':'1','..---':'2','...--':'3','....-':'4','.....':'5','-....':'6','--...':'7','---..':'8','----.':'9'}
for name,(dot,dash) in {'A: ⠨=dot ⠤=dash':('⠨','⠤'),'B: ⠨=dash ⠤=dot':('⠤','⠨')}.items():
    lines=s.rstrip('\n').split('\n')
    out=[]; bad=0
    for ln in lines:
        groups=ln.split('⠀')
        m=[g.replace(dot,'.').replace(dash,'-') for g in groups]
        ch=[MORSE.get(x,'?') for x in m]
        bad+=ch.count('?')
        out.append(''.join(ch))
    print(name,'lines',len(lines),'unknown',bad)
    print(' '.join(out))
    if name.startswith('A'):
        hexstr=''.join(out)
        open(os.path.join(here,'../results/layer3_morse_hex.txt'),'w').write(' '.join(out)+'\n')
        b=bytes.fromhex(hexstr); a=b.decode('ascii'); print('layer4 ascii:',a)
        open(os.path.join(here,'../results/layer4_ascii.txt'),'w').write(a+'\n')
        try:
            d=base64.b64decode(a,validate=True); print('layer5:',d)
        except Exception as e: print('b64 fail',e)
