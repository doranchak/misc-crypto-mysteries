import numpy as np, json
from PIL import Image
from scipy import ndimage
im=np.array(Image.open('cipher.png').convert('L'))
ink=im<128
bands=[(130,217),(317,405),(497,576),(678,759),(853,940),(1039,1127),(1220,1298),(1411,1481),(1583,1663),(1763,1843)]
PLAIN=["stop using AI for your fucking",
"products you lazy fucking dipshit,",
"maybe learn a thing or two and",
"use actual talent and stop being a",
"promptstitute you AI dick sucker oh",
"my god you piss me off,",
"meanwhile look at me who made",
"my own font with things that",
"aren't even letters?? stop being a",
"useless piece of shit."]
out=[]
for li,(a,b) in enumerate(bands):
    sub=ink[a-5:b+5]
    lab,n=ndimage.label(sub,structure=np.ones((3,3)))
    objs=ndimage.find_objects(lab)
    comps=[]
    for k,sl in enumerate(objs):
        ys,xs=sl
        comps.append(dict(x0=xs.start,x1=xs.stop,y0=ys.start+a-5,y1=ys.stop+a-5,area=int((lab[sl]==k+1).sum())))
    comps.sort(key=lambda c:c['x0'])
    # word split by gaps
    words=[];cur=[comps[0]];right=comps[0]['x1']
    for c in comps[1:]:
        if c['x0']-right>45: words.append(cur);cur=[c]
        else: cur.append(c)
        right=max(right,c['x1'])
    words.append(cur)
    pw=PLAIN[li].split(' ')
    print(li+1,len(words),len(pw),[len(w) for w in words],pw)
    out.append(dict(words=[[ (c['x0'],c['y0'],c['x1'],c['y1'],c['area']) for c in w] for w in words],plain=pw))
json.dump(out,open('work/comps.json','w'))
