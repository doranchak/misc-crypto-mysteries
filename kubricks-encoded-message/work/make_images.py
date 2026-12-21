import cv2
P='/Users/doranchak/projects/github/misc-crypto-mysteries/kubricks-encoded-message/'
im=cv2.imread(P+'src/reddit-image/gs048sl1onaa1.jpg'); print(im.shape)
cv2.imwrite(P+'img/telegram.jpg',im,[1,92])
for n,(x0,y0,x1,y1),f in (('header',(60,15,640,235),2),('message',(66,230,626,360),2.4),('collation',(66,395,580,490),2.4)):
    c=cv2.resize(im[y0:y1,x0:x1],None,fx=f,fy=f,interpolation=cv2.INTER_CUBIC); cv2.imwrite(P+f'img/{n}.jpg',c,[1,88])
