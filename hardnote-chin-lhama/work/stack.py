import cv2,glob,numpy as np,sys
S=sys.argv[1]
fs=sorted(glob.glob(S+'/hq/h_*.png'))
K=4
ref=cv2.imread(fs[len(fs)//2])
H,W=ref.shape[:2]
refg=cv2.cvtColor(ref,cv2.COLOR_BGR2GRAY).astype(np.float32)/255
# crop region of the page text for alignment
acc=[];
for i,f in enumerate(fs):
    im=cv2.imread(f); g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY).astype(np.float32)/255
    warp=np.eye(3,dtype=np.float32)
    try:
        cc,warp=cv2.findTransformECC(refg,g,warp,cv2.MOTION_HOMOGRAPHY,(cv2.TERM_CRITERIA_EPS|cv2.TERM_CRITERIA_COUNT,200,1e-6),None,5)
    except cv2.error as e:
        print('fail',f); continue
    big=cv2.resize(im,(W*K,H*K),interpolation=cv2.INTER_CUBIC)
    Sm=np.diag([K,K,1]).astype(np.float32); warpK=Sm@warp@np.linalg.inv(Sm)
    al=cv2.warpPerspective(big,warpK,(W*K,H*K),flags=cv2.INTER_CUBIC+cv2.WARP_INVERSE_MAP)
    acc.append(al.astype(np.float32))
    if i%40==0: print(i,cc)
st=np.stack(acc)
med=np.median(st,axis=0)
mean=st.mean(axis=0)
cv2.imwrite(S+'/work/stack_med.png',np.clip(med,0,255).astype(np.uint8))
cv2.imwrite(S+'/work/stack_mean.png',np.clip(mean,0,255).astype(np.uint8))
print('n',len(acc))
