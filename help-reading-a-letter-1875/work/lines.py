# Line bands (y0, y1) in pixels of img/6LfCC2M.jpg (762x1277), used by the report's line viewer.
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
BANDS = [(4,58),(70,128),(126,178),(176,228),(228,278),(270,326),(322,378),
         (374,432),(430,486),(486,538),(536,598),(592,652),(648,708),(702,756),
         (752,804),(802,858),(856,910),(912,964),(962,1014),(1012,1068),(1076,1126),
         (1122,1170),(1166,1214)]
if __name__ == '__main__':
    json.dump(BANDS, open(os.path.join(HERE, '..', 'results', 'line_bands.json'), 'w'))
    import cv2
    im = cv2.imread(os.path.join(HERE, '..', 'img', '6LfCC2M.jpg'))
    for i, (a, b) in enumerate(BANDS):
        col = (0, 0, 255) if i % 2 == 0 else (255, 0, 0)
        cv2.rectangle(im, (2 + 3 * (i % 2), a), (758 - 3 * (i % 2), b), col, 1)
        cv2.putText(im, str(i + 1), (5, a + 18), cv2.FONT_HERSHEY_SIMPLEX, 0.45, col, 1)
    cv2.imwrite(os.path.join(HERE, '..', 'results', 'line_bands_check.png'), im)
