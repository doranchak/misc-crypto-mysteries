# Re-inflate the leftover fragment with a guessed 32 KB window: the Sub-filtered RGBA bytes
# of the CURRENT image for the rows just before the fragment starts (hypothesis: earlier version ~ same picture).
import sys, pickle, numpy as np
OUT=sys.argv[1] if len(sys.argv)>1 else 'acrop_win.pkl'   # usage: acrop_window.py OUT.pkl (run from the folder root)
from PIL import Image
sys.path.insert(0,'work')
import importlib.util
spec=importlib.util.spec_from_file_location('ai','work/acrop_inflate.py'); ai=importlib.util.module_from_spec(spec)
sys.argv=['x','img/c893mesju5he1.png','/dev/null']; spec.loader.exec_module(ai)
cur=np.array(Image.open('img/c893mesju5he1.png').convert('RGBA')).astype(np.int32)
H,W,_=cur.shape; stride=1+W*4
# Sub-filter every row
filt=[]
for y in range(H):
    row=cur[y].reshape(-1)
    left=np.concatenate([np.zeros(4,np.int32),row[:-4]])
    filt.append(np.concatenate([[1],(row-left)%256]))
filt=np.concatenate(filt).astype(np.int64)
total=H*stride
FRAG_OUT=2182153
start=total-FRAG_OUT
window=filt[start-32768:start].tolist()
print('fragment starts at decompressed offset',start,'row',start/stride)
# patch inflate: prefix window
def inflate_with(data,bitpos,prefix):
    import types
    res,endp,nb=None,None,None
    # copy of ai.inflate but res starts with prefix
    br=ai.BitReader(data,bitpos); res=list(prefix); n0=len(res)
    while True:
        final=br.bits(1); typ=br.bits(2)
        if typ==0:
            br.p=(br.p+7)&~7; ln=br.bits(16); nl=br.bits(16)
            for i in range(ln): res.append(br.bits(8))
        else:
            if typ==1: lt,dt=ai.FIXL,ai.FIXD
            else:
                hlit=br.bits(5)+257; hdist=br.bits(5)+1; hclen=br.bits(4)+4
                order=[16,17,18,0,8,7,9,6,10,5,11,4,12,3,13,2,14,1,15]
                cl=[0]*19
                for i in range(hclen): cl[order[i]]=br.bits(3)
                ct=ai.build(cl); lens=[]
                while len(lens)<hlit+hdist:
                    s=ai.decsym(br,ct)
                    if s<16: lens.append(s)
                    elif s==16: lens+=[lens[-1]]*(3+br.bits(2))
                    elif s==17: lens+=[0]*(3+br.bits(3))
                    else: lens+=[0]*(11+br.bits(7))
                lt=ai.build(lens[:hlit]); dt=ai.build(lens[hlit:])
            while True:
                s=ai.decsym(br,lt)
                if s<256: res.append(s)
                elif s==256: break
                else:
                    s-=257; L=ai.LB[s]+br.bits(ai.LE[s]); ds=ai.decsym(br,dt); Dd=ai.DB[ds]+br.bits(ai.DE[ds])
                    st=len(res)-Dd
                    for k in range(L): res.append(res[st+k])
        if final: break
    return res[n0:]
out=inflate_with(ai.stream,21784,window)
print(len(out))
pickle.dump(out,open(OUT,'wb'))
