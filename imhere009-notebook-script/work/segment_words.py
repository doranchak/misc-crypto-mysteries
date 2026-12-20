"""Find word bounding boxes in the r/codes sample photo so the report can overlay
the reading.  Ink = dark, unsaturated pixels; each text line is a horizontal band;
words are runs of ink columns separated by gaps wider than a per-line threshold,
chosen so the number of runs equals the number of transcribed words.

usage: python3.11 -I work/segment_words.py   (from the report folder)
"""
import json, os, sys
import numpy as np
import cv2

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG = os.path.join(ROOT, "src", "codes_18q794h_sample.jpeg")

S = 3021 / 1400                     # small-preview -> full-resolution factor
CENTRES = [172, 258, 340, 420, 500, 575, 655, 735, 815, 890, 965, 1040]


def main():
    trans = json.load(open(os.path.join(ROOT, "results", "transcription.json")))
    im = cv2.imread(IMG)
    hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
    ink = (hsv[..., 2] < 60).astype(np.uint8)
    ink[:, : int(100 * S)] = 0              # red margin line / page edge
    n, lab, st, cen = cv2.connectedComponentsWithStats(ink, 8)
    comps = [[int(v) for v in st[i][:4]] + [float(cen[i][1])] for i in range(1, n)
             if st[i][4] >= 40 and st[i][3] >= 9]     # drop specks and thin bar fragments
    centres = [c * S for c in CENTRES]
    nearest = lambda cy: int(np.argmin([abs(cy - c) for c in centres]))
    # baseline / bar top of each line from its tall components (glyph stems);
    # 25th percentile so descenders (M, G, Y stems) do not drag the baseline down
    base, top = [], []
    for li, c in enumerate(centres):
        tall = [(y, y + h) for x, y, w, h, cy in comps if h > 70 and nearest(cy) == li]
        top.append(float(np.percentile([t for t, b in tall], 25)))
        base.append(float(np.percentile([b for t, b in tall], 25)))
    per_line = [[] for _ in centres]
    punct = [[] for _ in centres]
    for x, y, w, h, cy in comps:
        if 10 <= h <= 50 and w <= 75:
            nxt = lambda j: top[j + 1] if j + 1 < len(top) else 1e9
            below = [j for j, b in enumerate(base) if b - 8 <= cy <= min(b + 50, nxt(j) - 5)]
            if below:                     # period / comma / caret hanging under a line
                punct[below[0]].append([x, y, x + w, y + h])
                continue
        li = nearest(cy)
        if abs(cy - centres[li]) < 50 * S:
            per_line[li].append([x, y, x + w, y + h])
    out = []
    for li, boxes in enumerate(per_line):
        boxes.sort()
        runs = []                         # merge components whose x-ranges overlap
        for b in boxes:
            if runs and b[0] <= runs[-1][2]:
                r = runs[-1]
                runs[-1] = [r[0], min(r[1], b[1]), max(r[2], b[2]), max(r[3], b[3])]
            else:
                runs.append(list(b))
        want = len(trans[li]["words"])
        if len(runs) < want:
            print("line", li + 1, "only", len(runs), "runs for", want, "words")
            out.append(None)
            continue
        gaps = sorted(range(len(runs) - 1), key=lambda i: runs[i + 1][0] - runs[i][2], reverse=True)
        cut = sorted(gaps[: want - 1])
        words, start = [], 0
        for i in cut + [len(runs) - 1]:
            grp = runs[start: i + 1]
            words.append([min(g[0] for g in grp), min(g[1] for g in grp),
                          max(g[2] for g in grp), max(g[3] for g in grp)])
            start = i + 1
        for p in punct[li]:               # punctuation joins the word on its left
            over = [i for i, wd in enumerate(words) if wd[0] <= (p[0] + p[2]) / 2 <= wd[2]]
            k = over[0] if over else max([i for i, wd in enumerate(words) if wd[0] <= p[0]] or [0])
            wd = words[k]
            x1 = max(wd[2], p[2])
            if k + 1 < len(words):        # never grow into the next word
                x1 = min(x1, words[k + 1][0] - 2)
            words[k] = [min(wd[0], p[0]), min(wd[1], p[1]), x1, max(wd[3], p[3])]
        w = sorted([runs[i + 1][0] - runs[i][2] for i in range(len(runs) - 1)], reverse=True)
        print("line", li + 1, "words", len(words), "punct", len(punct[li]),
              "smallest word gap", w[want - 2] if want > 1 else "-",
              "largest in-word gap", w[want - 1] if len(w) >= want else "-")
        out.append(words)
    json.dump(out, open(os.path.join(ROOT, "results", "word_boxes.json"), "w"))


if __name__ == "__main__":
    main()
