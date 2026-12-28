"""Re-draw readings with the generator port and measure the fit to the Reddit image; make figures."""
import sys, json
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import numpy as np
from PIL import Image, ImageDraw
import render as R
from read_paths import classify

src, final, early, cand, imgdir, outjson = sys.argv[1:7]
orig = np.array(Image.open(src).convert('RGB')).astype(np.float32)
H, W = orig.shape[:2]
pos = R.layout(244)


def full(st):
    ng = len(st['mid'][0])
    return R.render_window(st, list(range(ng)), R.layout(ng), (0, -1, W, H - 1))


def stats(ren):
    d = np.abs(orig - ren).sum(-1)
    la, _ = classify(orig); lb, _ = classify(ren)
    return {'mean_abs_rgb': round(float(d.mean()), 2), 'label_disagree_pct': round(float((la != lb).mean() * 100), 2)}


res = {}
fin = json.load(open(final))['state']
r_final = full(fin)
res['final reading (= the Wikipedia paragraph)'] = stats(r_final)
res['single-cell refinement only (3 local minima left)'] = stats(full(json.load(open(early))['state']))
txt = open(cand).read().strip()
first_sentence = txt[:txt.index('life') + 5]
res['KA demo text (first sentence only)'] = stats(full(R.encode(first_sentence)))
lorem = ('Lorem ipsum dolor sit amet, consectetur adipiscing elit. ' * 20)[:973]
res['Lorem ipsum, same length'] = stats(full(R.encode(lorem)))
json.dump(res, open(outjson, 'w'), indent=1)
print(json.dumps(res, indent=1))
Image.fromarray(r_final.clip(0, 255).astype(np.uint8)).save(imgdir + '/rerender_final.png')
# side-by-side figure of the first row
crop = (0, 18, W, 138)
a = orig[crop[1]:crop[3], crop[0]:crop[2]]
b = r_final[crop[1]:crop[3], crop[0]:crop[2]]
d = np.abs(a - b).sum(-1, keepdims=True).repeat(3, -1).clip(0, 255)
sep = np.full((6, W, 3), 90, np.float32)
fig = np.concatenate([a, sep, b, sep, d], 0)
Image.fromarray(fig.astype(np.uint8)).save(imgdir + '/rerender_row1.png')
