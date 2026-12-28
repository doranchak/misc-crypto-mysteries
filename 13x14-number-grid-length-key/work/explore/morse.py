M={'.-':'A','-...':'B','-.-.':'C','-..':'D','.':'E','..-.':'F','--.':'G','....':'H','..':'I','.---':'J','-.-':'K','.-..':'L','--':'M','-.':'N','---':'O','.--.':'P','--.-':'Q','.-.':'R','...':'S','-':'T','..-':'U','...-':'V','.--':'W','-..-':'X','-.--':'Y','--..':'Z','-----':'0','.----':'1','..---':'2','...--':'3','....-':'4','.....':'5','-....':'6','--...':'7','---..':'8','----.':'9'}
G=[l.split() for l in open('grid.txt')]
rows=[''.join(r) for r in G]
orders={'rows':''.join(rows),'cols':''.join(''.join(G[i][j] for i in range(14)) for j in range(13))}
for on,S in orders.items():
  for keep in ('012',):
    T=''.join(c for c in S if c in keep+'X')
    for dot,dash,sep in (('1','2','0'),('2','1','0')):
        words=[]
        for chunk in T.replace('X','0').split(sep):
            if not chunk: words.append('/'); continue
            code=chunk.replace(dot,'.').replace(dash,'-')
            words.append(M.get(code,'['+code+']'))
        print(on,'dot='+dot,'dash='+dash,''.join(words))
    print(on,'raw012',T)
# per row
for r in rows:
    t=''.join(c for c in r if c in '012X')
    print(r,t)
