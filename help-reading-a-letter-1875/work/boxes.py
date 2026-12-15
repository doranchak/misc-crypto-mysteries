# Word boxes (x0, y0, x1, y1) on img/6LfCC2M.jpg used for the zoom crops in the report.
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
BOXES = {
 'pm':        (35, 4, 185, 58),
 'tuesday':   (298, 4, 472, 58),
 'aug17':     (470, 4, 632, 58),
 'mans':      (618, 8, 762, 66),
 'dearwife':  (55, 68, 305, 124),
 'ithink':    (305, 80, 762, 136),
 'lima':      (70, 126, 178, 180),
 'telling':   (440, 116, 745, 182),
 'thenknew':  (40, 176, 560, 232),
 'saturday':  (545, 216, 755, 272),
 'piqua':     (550, 268, 755, 332),
 'there':     (45, 322, 215, 380),
 'sunday':    (40, 374, 205, 434),
 'ifound':    (340, 372, 505, 432),
 'ellen':     (500, 368, 615, 428),
 'some8':     (610, 368, 690, 428),
 'some16':    (630, 796, 762, 856),
 'paralized': (40, 534, 260, 600),
 'dr':        (630, 624, 762, 684),
 'johnston':  (380, 1012, 615, 1074),
 'anow':      (35, 1120, 220, 1174),
 'almost':    (440, 1118, 762, 1174),
 'blind':     (35, 1164, 190, 1216),
 'mrs':       (385, 1164, 590, 1224),
 'myself':    (575, 1164, 755, 1224),
 'amp_watch': (380, 488, 520, 542),
 'amp_nurse': (520, 1076, 680, 1128),
 'amp_may':   (295, 804, 400, 858),
 'amp_piqua': (680, 268, 755, 326),
 'she18':     (40, 908, 240, 966),
}
if __name__ == '__main__':
    import cv2, numpy as np
    json.dump(BOXES, open(os.path.join(HERE, '..', 'results', 'word_boxes.json'), 'w'), indent=1)
    im = cv2.imread(os.path.join(HERE, '..', 'img', '6LfCC2M.jpg'))
    tiles = []
    for k, (x0, y0, x1, y1) in BOXES.items():
        c = cv2.resize(im[y0:y1, x0:x1], None, fx=1.6, fy=1.6)
        c = cv2.copyMakeBorder(c, 18, 4, 4, 4, cv2.BORDER_CONSTANT, value=(255, 255, 255))
        cv2.putText(c, k, (4, 14), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 0, 255), 1)
        tiles.append(c)
    W = 1500; rows = []; cur = []; w = 0
    for t in tiles:
        if w + t.shape[1] > W and cur:
            rows.append(cur); cur = []; w = 0
        cur.append(t); w += t.shape[1]
    rows.append(cur)
    out = []
    for r in rows:
        h = max(t.shape[0] for t in r)
        row = np.hstack([cv2.copyMakeBorder(t, 0, h - t.shape[0], 0, 0, cv2.BORDER_CONSTANT, value=(255, 255, 255)) for t in r])
        out.append(cv2.copyMakeBorder(row, 0, 0, 0, W - row.shape[1], cv2.BORDER_CONSTANT, value=(255, 255, 255)))
    cv2.imwrite(os.path.join(HERE, '..', 'results', 'word_boxes_check.png'), np.vstack(out))
