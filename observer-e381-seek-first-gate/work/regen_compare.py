# Re-encode the decoded payload with stock generators and compare module-for-module with the posted QR.
import json, sys, numpy as np, cv2
img = cv2.imread(sys.argv[1]); text, _, _ = cv2.QRCodeDetector().detectAndDecode(img)
open(sys.argv[3], "w", encoding="utf-8").write(text)
G = np.array(json.load(open(sys.argv[2]))["grid"])
import qrcode, segno
q = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_H, border=0)
q.add_data(text); q.make(fit=True)
M = np.array(q.get_matrix(), int)
print("python-qrcode (optimize=20 default): version", q.version, "mask", q.mask_pattern, "size", M.shape, "diff modules", int((M != G).sum()) if M.shape == G.shape else "shape mismatch")
for mask in range(8):
    q2 = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_H, border=0, mask_pattern=mask)
    q2.add_data(text); q2.make(fit=True); M2 = np.array(q2.get_matrix(), int)
    if M2.shape == G.shape: print(" python-qrcode mask", mask, "diff", int((M2 != G).sum()))
s = segno.make(text, error="H", boost_error=False)
S = np.array([[1 if v else 0 for v in row] for row in s.matrix])
print("segno: version", s.version, "mask", s.mask, "size", S.shape, "diff", int((S != G).sum()) if S.shape == G.shape else "shape mismatch")
