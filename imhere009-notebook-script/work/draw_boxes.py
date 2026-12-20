"""Draw the word boxes from results/word_boxes.json on the photo (check image)."""
import json, os, sys
import cv2
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
b = json.load(open(os.path.join(ROOT, "results", "word_boxes.json")))
t = json.load(open(os.path.join(ROOT, "results", "transcription.json")))
im = cv2.imread(os.path.join(ROOT, "src", "codes_18q794h_sample.jpeg"))
for li, boxes in enumerate(b):
    for wi, (x0, y0, x1, y1) in enumerate(boxes or []):
        col = [(0, 0, 255), (0, 160, 0), (255, 0, 0)][wi % 3]
        cv2.rectangle(im, (x0, y0), (x1, y1), col, 4)
        cv2.putText(im, t[li]["words"][wi]["text"][:7], (x0, y1 + 28), cv2.FONT_HERSHEY_SIMPLEX, 0.9, col, 2)
out = sys.argv[1]
im = cv2.resize(im, (1500, int(1500 * im.shape[0] / im.shape[1])))
cv2.imwrite(out, im)
