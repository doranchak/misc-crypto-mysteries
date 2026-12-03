from PIL import Image
import numpy as np
A=np.array(Image.open('higher-resolution.webp').convert('RGB')).astype(int)
r,g,b=A[...,0],A[...,1],A[...,2]
# blue-ish ink: dark in red and b>=r-5 (exclude brown marker where r>b+30)
ink=(r<140)&(b>=r-10)
prof=ink[280:2080,300:1420].sum(1)
sm=np.convolve(prof,np.ones(9)/9,'same')
# find local maxima separated by >=35 px
peaks=[]
for y in range(len(sm)):
    if sm[y]>40 and sm[y]==sm[max(0,y-30):y+31].max(): peaks.append((y+280,int(sm[y])))
print(peaks)
# valleys between peaks
