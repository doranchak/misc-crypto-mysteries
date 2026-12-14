import os, base64
here=os.path.dirname(os.path.abspath(__file__))
s=open(os.path.join(here,'../results/layer2_braille.txt'),encoding='utf-8').read()
MORSE={'-----':'0','.----':'1','..---':'2','...--':'3','....-':'4','.....':'5','-....':'6','--...':'7','---..':'8','----.':'9',
       '.-':'A','-...':'B','-.-.':'C','-..':'D','.':'E','..-.':'F'}
rows=[]
for i,ln in enumerate(s.split('\n'),1):
    g=ln.split('⠀')
    m=[x.replace('⠨','.').replace('⠤','-') for x in g]
    h=''.join(MORSE[x] for x in m)
    rows.append((i,ln,' '.join(m),h,chr(int(h,16))))
b64=''.join(r[4] for r in rows)
with open(os.path.join(here,'../results/transcription.txt'),'w',encoding='utf-8') as f:
    f.write('# r/Cipher 1ercn6g "Somebody asked me to decode this mess" (u/KetanSadheora, 2024-08-13)\n')
    f.write('# Layer 2 (UTF-8 Braille, 48 lines) read as Braille ASCII -> Morse -> hex byte -> ASCII char\n')
    f.write('# line | braille | morse | hex | char\n')
    for r in rows: f.write('%2d | %s | %s | %s | %s\n'%r)
    f.write('\n# ASCII (layer 4): %s\n# Base64-decoded (layer 5): %r\n'%(b64, base64.b64decode(b64).decode()))
print(open(os.path.join(here,'../results/transcription.txt'),encoding='utf-8').read()[-200:])
