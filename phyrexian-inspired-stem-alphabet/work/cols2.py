import cv2, numpy as np
for name,(y0,y1) in [('dpal1muaxtjf1',(1250,2700)),('bt15xouaxtjf1',(1350,2800))]:
    im=cv2.imread(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'..','source','page%s_%s.jpg'%({'dpal1muaxtjf1':'1','bt15xouaxtjf1':'2'}[name],name)))
    g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY)
    d=(g<120).astype(np.uint8)*255
    v=cv2.morphologyEx(d,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_RECT,(1,60)))
    prof=(v[y0:y1]>0).sum(0).astype(float)
    p=np.convolve(prof,np.ones(9)/9,'same')
    peaks=[x for x in range(40,len(p)-40) if p[x]==p[x-40:x+41].max() and p[x]>100]
    print(name,[(x,int(p[x])) for x in peaks])
