import cv2, numpy as np, pickle, sys, time, re
sys.path.insert(0, 'work')
from ocr_lib import *
T = pickle.load(open('results/templates.pkl', 'rb'))
img = cv2.imread(sys.argv[1]); g = ink(img)
t = time.time()
allnums = []; low = 0
for a, b, full in bands(g):
    if not full: continue
    d, sc = read_line(g, a, b, T)
    nums = parse(d); allnums += nums
    low += sum(1 for s, s2 in sc if s < 0.8 or s - s2 < 0.05)
    print(a, len(nums), min(s for s, _ in sc).__round__(3), min(s - s2 for s, s2 in sc).__round__(3), ' '.join(map(str, nums))[:70])
print('time', round(time.time() - t, 2), 'low-confidence glyphs', low)
op = [int(x) for x in re.findall(r'\d+', open('source/comment_g6j7byw_Mrfriedk42.txt').read())][1:]
s1 = ' '.join(map(str, allnums)); s2 = ' '.join(map(str, op))
print('frame text found in OP page1 at char', s2.find(s1[:200]), '; full match', s1 in s2)
