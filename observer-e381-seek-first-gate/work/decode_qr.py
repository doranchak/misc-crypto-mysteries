import cv2, sys
img = cv2.imread(sys.argv[1])
d = cv2.QRCodeDetector()
val, pts, st = d.detectAndDecode(img)
print("cv2 QRCodeDetector:", repr(val)[:3000])
try:
    da = cv2.QRCodeDetectorAruco()
    val2, pts2, st2 = da.detectAndDecode(img)
    print("aruco:", repr(val2)[:3000])
except Exception as e:
    print("aruco err", e)
try:
    w = cv2.wechat_qrcode_WeChatQRCode()
    r, p = w.detectAndDecode(img)
    print("wechat:", r)
except Exception as e:
    print("wechat err", e)
