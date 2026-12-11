import cv2, numpy as np, pickle, sys, time, re
sys.path.insert(0, 'work')
from ocr_lib import *
T = pickle.load(open('results/templates.pkl', 'rb')); FT = build_fast(T)
for f in sys.argv[1:]:
    g = ink(cv2.imread(f)); t = time.time(); nums = []; low = []
    for a, b, full in bands(g):
        if not full: continue
        d, sc = read_line_fast(g, a, b, FT); nums += parse(d)
        low += [round(s - s2, 3) for s, s2, *_ in sc if s - s2 < 0.1]
    print(f[-8:], 'time', round(time.time() - t, 2), 'n', len(nums), 'lowmargin', sorted(low)[:10])
    if f.endswith('f000.png'):
        op = [int(x) for x in re.findall(r'\d+', open('source/comment_g6j7byw_Mrfriedk42.txt').read())][1:]
        print('match OP', ' '.join(map(str, nums)) in ' '.join(map(str, op)))
