"""Enlarged crops of the two notebook pages (perspective-straightened)."""
import cv2, numpy as np, os
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
def warp(src,quad,w,h,out,mirror=False):
    im=cv2.imread(os.path.join(R,src),0)
    if mirror: im=im[:,::-1]
    M=cv2.getPerspectiveTransform(np.float32(quad),np.float32([[0,0],[w,0],[w,h],[0,h]]))
    o=cv2.warpPerspective(im,M,(w,h),flags=cv2.INTER_CUBIC)
    o=cv2.createCLAHE(2.0,(4,4)).apply(o)
    cv2.imwrite(os.path.join(R,out),o)
# Salter page: TL, TR, BR, BL in the 500x375 frame
warp('src/phancy-livejournal/20080627bigsleep1.jpg',[(217,60),(370,98),(318,300),(150,240)],1500,1700,'img/salter-page.png')
warp('src/screenagekicks/framed214thebigsleep3.jpg',[(222,50),(378,75),(310,340),(130,290)],1500,1900,'img/sternwood-page.png')
# the table alone
im=cv2.imread(os.path.join(R,'src/phancy-livejournal/20080627bigsleep1.jpg'),0)
M=cv2.getPerspectiveTransform(np.float32([(180,186),(315,226),(295,277),(160,234)]),np.float32([[0,0],[1700,0],[1700,690],[0,690]]))
cv2.imwrite(os.path.join(R,'img/salter-table.png'),cv2.createCLAHE(2.0,(4,4)).apply(cv2.warpPerspective(im,M,(1700,690),flags=cv2.INTER_LANCZOS4)))
