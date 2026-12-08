import pickle,sys,numpy as np,collections
from PIL import Image,ImageDraw
D=pickle.load(open('work/gtypes4.pkl','rb'))
c=collections.Counter(it['t'] for it in D['items'])
ts=[int(x) for x in sys.argv[2].split(',')]
S=200
M=Image.new('L',(S*len(ts),S+20),255);dr=ImageDraw.Draw(M)
for i,t in enumerate(ts):
    h,w,a,m=D['reps'][t];im=Image.fromarray(((1-m)*255).astype(np.uint8))
    sc=min(1,(S-10)/max(h,w)); im=im.resize((int(w*sc),int(h*sc)))
    M.paste(im,(i*S+5,20)); dr.text((i*S+5,2),f'{t}:{c[t]}',fill=0)
M.save(sys.argv[1])
