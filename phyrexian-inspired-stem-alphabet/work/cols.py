import cv2, numpy as np, sys
for name in ['dpal1muaxtjf1','bt15xouaxtjf1']:
    im=cv2.imread(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'..','source','page%s_%s.jpg'%({'dpal1muaxtjf1':'1','bt15xouaxtjf1':'2'}[name],name)))
    g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY)
    # dark pencil pixels
    d=(g<110).astype(np.uint8)
    H,W=g.shape
    y0,y1=int(H*0.28),int(H*0.82)
    prof=d[y0:y1].sum(0)
    # smooth
    k=np.ones(15)/15; p=np.convolve(prof,k,'same')
    # peaks
    peaks=[]
    for x in range(20,W-20):
        if p[x]==p[x-20:x+21].max() and p[x]>40: peaks.append((x,int(p[x])))
    print(name,peaks)
