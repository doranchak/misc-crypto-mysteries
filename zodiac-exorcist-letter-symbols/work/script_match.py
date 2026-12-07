"""Shape-match each mark group against real scripts (kana, simple kanji, Latin, Greek, digits, punctuation).

Each shape is reduced to a 1-px skeleton in a 64x64 box (aspect ratio kept) and compared with a
symmetric chamfer distance (mean px distance between skeletons). Upright only, plus the
same search with mirror / 90 / 180 / 270 rotations of the mark (reported separately).
A control renders candidate characters in a second font, fattens them, and checks the
matcher finds them again.
"""
import json, sys, numpy as np, cv2
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
FONT = '/System/Library/Fonts/Supplemental/Arial Unicode.ttf'
FONT2 = '/System/Library/Fonts/Supplemental/Songti.ttc'
N = 64

KATA = [chr(c) for c in range(0x30A1, 0x30FB) if chr(c) not in 'ヮヰヱヵヶヷヸヹヺ']
HIRA = [chr(c) for c in range(0x3041, 0x3097)]
KANJI = list('一乙九七十人二入八刀力了又下三上丈万与久丸及口工才山士子女小刃寸夕川千大土亡凡也己干弓勺'
             '円王化火牙介刈斤区欠月犬幻戸午公孔今氏支止尺手収冗心仁水切双太丹中弔天斗内日匹不夫父分文片'
             '方毛木厄友予六比皮少井互五元屯爪引卜丿乂亅几凵匕卩厂厶冂冖勹氵冫')
LATIN = list('ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789')
GREEK = list('ΑΒΓΔΕΖΗΘΙΚΛΜΝΞΟΠΡΣΤΥΦΧΨΩαβγδεζηθικλμνξοπρστυφχψω')
PUNCT = list('!¡?¿;:^~<>/\\|()[]{}#%&*+=')
SETS = dict(katakana=KATA, hiragana=HIRA, kanji=KANJI, latin=LATIN, greek=GREEK, punct=PUNCT)


def thin(img):
    """Zhang-Suen thinning on a 0/1 uint8 image."""
    img = img.copy().astype(np.uint8)
    changed = True
    while changed:
        changed = False
        for step in (0, 1):
            P = np.pad(img, 1)
            p2, p3, p4, p5 = P[:-2, 1:-1], P[:-2, 2:], P[1:-1, 2:], P[2:, 2:]
            p6, p7, p8, p9 = P[2:, 1:-1], P[2:, :-2], P[1:-1, :-2], P[:-2, :-2]
            nb = [p2, p3, p4, p5, p6, p7, p8, p9]
            B = sum(x.astype(int) for x in nb)
            seq = nb + [p2]
            A = sum(((seq[i] == 0) & (seq[i + 1] == 1)).astype(int) for i in range(8))
            if step == 0:
                c = (p2 * p4 * p6 == 0) & (p4 * p6 * p8 == 0)
            else:
                c = (p2 * p4 * p8 == 0) & (p2 * p6 * p8 == 0)
            m = (img == 1) & (B >= 2) & (B <= 6) & (A == 1) & c
            if m.any():
                img[m] = 0; changed = True
    return img


def normalize(mask, pad=4):
    ys, xs = np.nonzero(mask)
    if len(xs) == 0:
        return None
    crop = mask[ys.min():ys.max() + 1, xs.min():xs.max() + 1].astype(np.uint8)
    h, w = crop.shape
    s = (N - 2 * pad) / max(h, w)
    nh, nw = max(1, round(h * s)), max(1, round(w * s))
    r = cv2.resize(crop * 255, (nw, nh), interpolation=cv2.INTER_AREA) > 100
    out = np.zeros((N, N), np.uint8)
    oy, ox = (N - nh) // 2, (N - nw) // 2
    out[oy:oy + nh, ox:ox + nw] = r
    sk = thin(out)
    return sk if sk.any() else out


def render(ch, font_path=FONT, size=120, fatten=0):
    f = ImageFont.truetype(font_path, size)
    im = Image.new('L', (size * 2, size * 2), 0)
    ImageDraw.Draw(im).text((size // 2, size // 4), ch, fill=255, font=f)
    a = np.array(im) > 128
    if fatten:
        a = cv2.dilate(a.astype(np.uint8), np.ones((fatten, fatten), np.uint8)) > 0
    return a


def dt_of(sk):
    return cv2.distanceTransform((1 - sk).astype(np.uint8), cv2.DIST_L2, 3)


def chamfer(a, da, b, db):
    return 0.5 * (db[a > 0].mean() + da[b > 0].mean())


def group_mask(strokes, ids):
    xs = [s for s in strokes if s['id'] in ids]
    x0 = min(s['x'] for s in xs); y0 = min(s['y'] for s in xs)
    x1 = max(s['x'] + s['w'] for s in xs); y1 = max(s['y'] + s['h'] for s in xs)
    m = np.zeros((y1 - y0, x1 - x0), np.uint8)
    for s in xs:
        a = cv2.imread(str(ROOT / 'img' / 'strokes' / f"{s['id']}.png"), cv2.IMREAD_UNCHANGED)[:, :, 3] > 90
        m[s['y'] - y0:s['y'] - y0 + s['h'], s['x'] - x0:s['x'] - x0 + s['w']] |= a
    return m


def main(out_path):
    strokes = json.load(open(HERE / 'strokes.json'))
    GROUPS = {'G1 "!" (pin + dot)': ['pin', 'dot'], 'G1a pin alone': ['pin'],
              'G2 big mark': ['oval1', 'long', 'short1'], 'G3 "ı"': ['bar1'],
              'G4 "F"': ['fstem', 'oval2', 'fbar'], 'G5 "Λ"': ['lamL', 'lamR']}
    cand = []
    for sname, chars in SETS.items():
        for ch in chars:
            sk = normalize(render(ch))
            if sk is not None:
                cand.append((sname, ch, sk, dt_of(sk)))
    print('candidates', len(cand))
    # control: second font, fattened, must find itself
    ctrl = []
    for ch in 'ハトノ八人入下卜メケFKAYλ!':
        sk = normalize(render(ch, FONT2, fatten=9))
        d = dt_of(sk)
        ranked = sorted(cand, key=lambda c: chamfer(sk, d, c[2], c[3]))
        rank = next(i for i, c in enumerate(ranked) if c[1] == ch) + 1
        selfd = next(chamfer(sk, d, c[2], c[3]) for c in ranked if c[1] == ch)
        ctrl.append((ch, rank, ranked[0][1], round(float(selfd), 2)))
    print('control (char, rank of itself, top match, self distance):', ctrl)
    res = dict(control=[dict(ch=c, rank=r, top=t, d_self=x) for c, r, t, x in ctrl], groups={})
    for gname, ids in GROUPS.items():
        m = group_mask(strokes, ids)
        views = {'upright': m, 'mirrored': m[:, ::-1], 'rot90': np.rot90(m, -1), 'rot180': np.rot90(m, 2),
                 'rot270': np.rot90(m, 1)}
        gres = {}
        for vname, vm in views.items():
            sk = normalize(vm); d = dt_of(sk)
            scored = sorted(((chamfer(sk, d, c[2], c[3]), c[0], c[1]) for c in cand))
            gres[vname] = dict(top=[dict(ch=ch, set=s, d=round(float(x), 2)) for x, s, ch in scored[:12]],
                               per_set={s: [dict(ch=ch, d=round(float(x), 2)) for x, ss, ch in scored if ss == s][:5]
                                        for s in SETS})
        res['groups'][gname] = gres
        up = gres['upright']
        print(f"\n{gname}: upright top: " + ' '.join(f"{t['ch']}({t['d']})" for t in up['top'][:10]))
        for s in SETS:
            print(f"   {s:9}: " + ' '.join(f"{t['ch']}({t['d']})" for t in up['per_set'][s]))
        best_other = min((gres[v]['top'][0]['d'], v, gres[v]['top'][0]['ch']) for v in views if v != 'upright')
        print('   best non-upright view:', best_other)
    json.dump(res, open(out_path, 'w'), ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else str(HERE / 'script_match.json'))
