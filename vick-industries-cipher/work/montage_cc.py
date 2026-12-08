import numpy as np, pickle, collections
from PIL import Image, ImageDraw
ccs,reps=pickle.load(open('work/ccs_cl.pkl','rb'))
c=collections.Counter(d['cl'] for d in ccs)
order=[k for k,v in c.most_common()]
S=110; cols=20
rows=(len(order)+cols-1)//cols
M=Image.new('L',(cols*S,rows*(S+14)),255); dr=ImageDraw.Draw(M)
for i,k in enumerate(order):
    h,w,a,pb=reps[k]; m=np.unpackbits(pb)[:h*w].reshape(h,w)
    im=Image.fromarray(((1-m)*255).astype(np.uint8))
    sc=min(1,(S-10)/max(h,w)*1.0)
    sc=0.5
    im=im.resize((max(1,int(w*sc)),max(1,int(h*sc))))
    x=(i%cols)*S; y=(i//cols)*(S+14)
    M.paste(im,(x+5,y+14))
    dr.text((x+2,y),f'{k}:{c[k]}',fill=0)
M.save('work/cc_inventory.png'); print(M.size)
