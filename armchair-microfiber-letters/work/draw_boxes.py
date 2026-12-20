import sys, json, cv2
im=cv2.imread(sys.argv[1]); boxes=json.load(open(sys.argv[2]))
if im.ndim==2 or im.shape[2]==1: im=cv2.cvtColor(im,cv2.COLOR_GRAY2BGR)
for b in boxes:
    x0,y0,x1,y1=b['box']; cv2.rectangle(im,(x0,y0),(x1,y1),(0,0,255),1); cv2.putText(im,b['id'],(x0+2,y0+12),cv2.FONT_HERSHEY_SIMPLEX,0.4,(0,0,255),1)
cv2.imwrite(sys.argv[3],im)
