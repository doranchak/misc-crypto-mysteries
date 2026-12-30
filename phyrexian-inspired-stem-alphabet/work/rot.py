import cv2
for name,tag in [('dpal1muaxtjf1','p1'),('bt15xouaxtjf1','p2')]:
    im=cv2.imread(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'..','source','page%s_%s.jpg'%({'dpal1muaxtjf1':'1','bt15xouaxtjf1':'2'}[name],name)))
    r=cv2.rotate(im,cv2.ROTATE_90_COUNTERCLOCKWISE)
    cv2.imwrite(tag+'_rot.png',r)
    h,w=r.shape[:2]
    s=cv2.resize(r,(w//3,h//3))
    for y in range(0,s.shape[0],50):
        cv2.line(s,(0,y),(40,y),(0,0,255),2); cv2.putText(s,str(y*3),(42,y+8),cv2.FONT_HERSHEY_SIMPLEX,0.5,(0,0,255),1)
    for x in range(0,s.shape[1],100):
        cv2.putText(s,str(x*3),(x,15),cv2.FONT_HERSHEY_SIMPLEX,0.45,(255,0,0),1)
    cv2.imwrite(tag+'_rot_small.jpg',s)
    print(tag,r.shape)
