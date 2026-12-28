# Print ASCII darkness maps of the thumbnail lines (for manual transcription).
import sys
from PIL import Image
import numpy as np
a=np.array(Image.open(sys.argv[1]).convert('L')).astype(float)
bg=np.median(a)
d=np.clip((bg-a)/(bg-40),0,1)
ch=' .:-=+*#%@'
bands=[(3,12),(13,23),(24,33),(34,44),(44,54),(55,64),(65,75)]
sel=[int(x) for x in sys.argv[2].split(',')] if len(sys.argv)>2 else range(1,8)
for i in sel:
    y0,y1=bands[i-1]
    print('LINE',i)
    print('    '+''.join(str((x//10)%10) for x in range(140)))
    print('    '+''.join(str(x%10) for x in range(140)))
    for y in range(y0,y1+1):
        print('%3d '%y+''.join(ch[min(9,int(v*10))] for v in d[y]))
