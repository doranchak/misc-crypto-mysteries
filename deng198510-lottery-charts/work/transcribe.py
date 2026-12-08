"""Read the three lottery trend charts cell by cell (no OCR needed).

In a trend chart (走势图) every number has its own column, so a row's numbers
are simply the columns whose cell holds ink.  Grid-line x positions were found
from luminance dips (scipy find_peaks on the column-median brightness).

Run from the report folder:  /opt/homebrew/bin/python3.11 -I work/transcribe.py
Writes work/transcription.json.
"""
import json
import numpy as np
from PIL import Image


def load(path):
    rgb = np.array(Image.open(path).convert('RGB')).astype(int)
    lum = rgb.mean(axis=2)
    sat = rgb.max(axis=2) - rgb.min(axis=2)
    return rgb, lum, sat


def read_ball_chart(path, lines, per_row):
    """Grey number text on a pale grid; the blue header bar is excluded by saturation."""
    _, lum, sat = load(path)
    text = (lum < 150) & (sat < 60)
    ys = np.where(text.sum(axis=1) > 0)[0]
    runs = []
    for y in ys:
        if runs and y - runs[-1][1] <= 2:
            runs[-1][1] = y
        else:
            runs.append([y, y])
    rows = []
    for y0, y1 in (r for r in runs if r[1] - r[0] >= 5):
        nums = [j + 1 for j in range(len(lines) - 1)
                if text[y0:y1 + 1, lines[j] + 1:lines[j + 1] - 1].sum() >= 8]
        assert len(nums) == per_row, (path, y0, nums)
        rows.append({'y': [int(y0), int(y1)], 'nums': nums})
    return rows


# Chart 2: 双色球 red balls 01-33 (33 cells; left edge x=0)
SSQ_LINES = [0, 22, 43, 65, 86, 108, 129, 151, 172, 194, 215, 237, 258, 280, 302, 323, 345,
             366, 388, 410, 431, 453, 475, 497, 518, 540, 562, 585, 607, 629, 652, 674, 697, 719]
# Chart 3: 大乐透 front zone 01-35 (cell 01 and 35 are cut by the screenshot edges)
DLT_LINES = [0, 14, 34, 55, 76, 96, 117, 138, 159, 180, 200, 220, 240, 261, 281, 302, 323, 343,
             364, 385, 406, 427, 448, 470, 490, 512, 533, 554, 576, 597, 619, 640, 661, 683, 704, 720]
# Chart 1: 排列5, five position zones x ten digit cells, plus row lines
P5_LINES = [128, 141, 152, 164, 176, 187, 199, 210, 222, 234, 246, 258, 270, 282, 293, 305, 317,
            329, 340, 352, 364, 377, 388, 400, 411, 423, 435, 446, 458, 470, 482, 495, 506, 518,
            530, 541, 553, 565, 576, 588, 600, 613, 625, 636, 648, 659, 671, 683, 694, 706, 719]
P5_ROWS = [13, 32, 51, 70, 89, 107, 126, 145, 164, 183, 201, 220, 239, 258, 277, 295, 314, 333,
           352, 371, 389, 408, 427, 446, 465, 483, 502, 521, 540, 559, 577, 596, 615, 634, 652,
           671, 690, 709, 728, 746, 765, 784, 803, 822, 840, 859, 878, 897, 916, 934, 953]
P5_LEFT = [(25, 41), (42, 58), (59, 75), (76, 92), (93, 109)]   # digit columns of the left panel


def read_p5(path):
    rgb, lum, sat = load(path)
    text = (lum < 170) & (sat < 70)
    out = []
    for i in range(50):
        y0, y1 = P5_ROWS[i] + 2, P5_ROWS[i + 1] - 1
        digits = []
        for z in range(5):
            hit = [d for d in range(10)
                   if text[y0:y1, P5_LINES[10 * z + d] + 1:P5_LINES[10 * z + d + 1] - 1].sum() >= 3]
            assert len(hit) == 1, (i, z, hit)
            digits.append(hit[0])
        # colour of each digit in the left panel: red or blue ink
        red = []
        for x0, x1 in P5_LEFT:
            cell = rgb[y0:y1, x0:x1].reshape(-1, 3)
            l = cell.mean(axis=1)
            ink = cell[l < l.min() + 40]
            red.append(bool((ink[:, 0] - ink[:, 2]).mean() > 0))
        out.append({'row': 214 + i, 'y': [y0, y1], 'digits': digits, 'red': red})
    return out


if __name__ == '__main__':
    res = {
        'pl5': read_p5('img/chart1-pai-lie-5.png'),
        'ssq': read_ball_chart('img/chart2-shuangseqiu-red.png', SSQ_LINES, 6),
        'dlt': read_ball_chart('img/chart3-daletou-front.png', DLT_LINES, 5),
    }
    # the app's bottom "出号统计" row (read by eye from the image), per position, digits 0-9
    res['pl5_count_row_read'] = [[4, 7, 4, 6, 4, 7, 0, 6, 3, 9], [5, 8, 8, 4, 6, 5, 3, 4, 4, 3],
                                 [3, 4, 5, 6, 7, 6, 2, 6, 5, 6], [7, 5, 7, 8, 7, 5, 1, 2, 3, 5],
                                 [2, 5, 6, 7, 5, 3, 6, 6, 5, 5]]
    # the sum column (和) of the left panel, read by eye
    res['pl5_sum_column_read'] = [29, 19, 17, 23, 19, 22, 12, 20, 18, 18, 26, 23, 21, 24, 29, 28, 27,
                                  32, 29, 8, 18, 12, 21, 22, 14, 23, 15, 30, 23, 22, 17, 23, 19, 16,
                                  24, 27, 30, 23, 25, 24, 23, 21, 17, 31, 29, 13, 23, 20, 15, 16]
    json.dump(res, open('work/transcription.json', 'w'), indent=1)
    print({k: len(v) for k, v in res.items()})
