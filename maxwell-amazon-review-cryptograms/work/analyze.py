#!/usr/bin/env python3
"""Recover and check the five "cryptograms" of r/codes dv3xhu (u/c_ram, 2019-11-12).

Inputs
  ../images/source/imgur_8BgJB86_G-Maxwell_profile_2019-08-16.jpeg
      full-page screenshot of the "G. Maxwell" Amazon profile, uploaded by u/Lumyai to imgur
      album erpBwwF on 2019-08-16 (r/conspiracy comment ex1md93); 2284 x 33132 px
  data/ocr_cards_tesseract.txt   tesseract 5.5 (--psm 4) output for the 41 review cards

Outputs
  data/reviews.json              41 reviews: date, headline, product, text, capitals, title-case score
  data/results.json              exhibit checks, glyph measurement, statistics
  ../images/cards/*.jpg          crops of the profile header and the review cards used in the report

Run:  /opt/homebrew/bin/python3.11 -I analyze.py   (from this folder)
"""
import json
import os
import re
from collections import Counter

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SRC = os.path.join(ROOT, 'images', 'source', 'imgur_8BgJB86_G-Maxwell_profile_2019-08-16.jpeg')
Image.MAX_IMAGE_PIXELS = None

# The five groups as posted (selftext of dv3xhu, identical in r/conspiracy dv41z6)
POSTED = {
    'A': 'TIAFS ROSPL IWPAH SGCIH RTFTB BUWGB APTMU',
    'B': 'AVCHW BALOT OHBAS TSTWO SDAFR',
    'C': 'AGJDB AFBDW WHOCL JTSTC OAHAT AM',
    'D': 'GSLPW CBBWE AREON LMAWP ISFR',
    'E': 'JSHTT WIAVA SAGDL MISOA TWCJS TARSI LS',
}
IMGUR = {'A': 'K2mb6xM', 'B': 'tPanwhP', 'C': 'Kt2G1QF', 'D': 'g78ufkZ', 'E': 'frynAoZ'}

# Review texts read off the screenshot by eye (OCR turns "I" into "|"); card number -> text.
VERIFIED = {
    1: "A good friend of mine died recently under very tragic circumstances. Some of us saw it coming for quite a while but it was still a huge shock when it finally happened. I picked up this book at the advice of a friend and absolutely couldn't put it down. I'd read it walking the dog, getting fast food, or even just lounging around the house. It helped me realized that my friend really believed in something, and that giving your life for the CIA, NSA, FBI, Mossad, or other intelligence agency is truly a higher calling and not something to mourn. A wholehearted recommendation.",
    29: "I Really Enjoy Randy White's Writing And Appreciate His New Character. It's Great To See Doc Ford Starting To Have A Real Relationship With A Fascinating Woman Like Hannah And Her Adventures Are Griping As Well. Nicely Done Randy. I Look Forw\u2026",
    31: "Johnson Still Has The Touch. Walt And Vic Are Still A Great crimefighting Duo. LongMire Is Still the epitome Of A Tough Western lawman. and Craig Johnson Still Tells A Riveting Story. I Love this Series.",
    34: "Great Screen, Low Price, What Could Be Better. WE Are Really Enjoying Our New Lcd Monitor. And With Prime It Shipped FRee.",
    35: "Another Great Jack Daniels Book. A Fascinating BaDguy Who Wreaks Havoc On Chicago Leaving Jack To Save The City Of skokie And Herself. A Thrill A Minute.",
    36: "A Very Compelling Heroine Who Brings A Lot Of Trouble On Herself But Always Seems To Slip Through With Only Slight Damages. A Fun Read.",
    37: "I Always Enjoy Nikki's Stories And This One Is A very Nice Romance as well As A Very Hot BDSM Tale. My Wife And I Get Some Very Nice Ideas From Nikki.",
    39: "This Is A Fun Story Reminiscent Of Stephanie PLum. It's Well Plotted And Has Some Great Characters. I Haven't Read The First Two Books BUt Will Go Back And Pick TheM Up.",
}
EXHIBIT_CARD = {'A': 39, 'B': 36, 'C': 35, 'D': 34, 'E': 31}
# The CIA-book review (card 1) is shown truncated on the profile; its full text is from the
# r/Epstein cqxd3h post and Ted Gup's op-ed.


def card_runs(a):
    """Rows where x=950 (inside the review column, x 944-2000) is page background, not card white."""
    bg = a[:, 950] < 250
    runs, start = [], None
    for y, b in enumerate(bg):
        if b and start is None:
            start = y
        if not b and start is not None:
            runs.append((start, y - 1))
            start = None
    if start is not None:
        runs.append((start, len(bg) - 1))
    return [r for r in runs if r[1] - r[0] >= 8]


def cards_from_image(im):
    a = np.asarray(im.convert('L')).astype(int)
    runs = card_runs(a)
    first = next(i for i, r in enumerate(runs) if r[0] > 1300)   # gap above the first review
    boxes = []
    for i in range(first, len(runs) - 1):
        y0, y1 = runs[i][1] + 1, runs[i + 1][0]
        if y1 - y0 >= 200 and y0 < 31300:
            boxes.append((y0, y1))
    return boxes, runs


def parse_ocr(path):
    txt = open(path, encoding='utf-8').read()
    out = {}
    for block in re.split(r'^##### ', txt, flags=re.M)[1:]:
        head, *lines = block.split('\n')
        k = int(re.match(r'card(\d+)', head).group(1))
        lines = [l.strip() for l in lines if l.strip()]
        date = None
        body = []
        for l in lines:
            m = re.search(r'reviewed a product\s*[-\u00b7]\s*(.+)$', l)
            if m:
                date = m.group(1).strip()
                continue
            body.append(l)
        out[k] = {'date': date, 'ocr_lines': body}
    return out


def text_between(lines, headline, product):
    """OCR review text: the lines after the headline line, up to the first line that starts the product
    name, a rating-stars line or the helpful-votes line."""
    norm = lambda x: re.sub(r'[^a-z0-9]', '', x.lower())
    hi = next((i for i, l in enumerate(lines) if norm(headline)[:14] and norm(l).endswith(norm(headline)[-14:])), None)
    if hi is None:
        hi = next(i for i, l in enumerate(lines) if norm(headline)[:10] in norm(l))
    prod_keys = [norm(w) for w in re.split(r'[:(]', product) if len(norm(w)) >= 6]
    out = []
    for l in lines[hi + 1:]:
        n = norm(l)
        if any(k[:12] in n for k in prod_keys) or re.search(r'helpful vote', l) or (n and len(l) < 25 and not l.rstrip().endswith(('.', '!'))):
            break
        out.append(l)
    return ' '.join(out)


def capitals(s):
    return ''.join(ch for ch in s if 'A' <= ch <= 'Z')


def title_case_score(s):
    """Share of alphabetic words (2+ letters, excluding "I") that start with a capital."""
    words = [w for w in re.findall(r"[A-Za-z][A-Za-z']*", s) if len(w) >= 2]
    if not words:
        return 0.0, 0
    caps = sum(1 for w in words if w[0].isupper())
    return caps / len(words), len(words)


def odd_capitals(s):
    """Capitals that are not the first letter of a word, plus all-capital words of 2 letters."""
    out = []
    for m in re.finditer(r"[A-Za-z][A-Za-z']*", s):
        w = m.group(0)
        if w in ('CIA', 'NSA', 'FBI', 'BDSM', 'PI'):
            continue
        for i, ch in enumerate(w):
            if i > 0 and ch.isupper():
                out.append((w, ch))
    return out


def glyph_top(card, y0, y1, x0, x1, thr=200):
    """Sub-pixel top edge (first row darker than thr, interpolated) of each column, minimum over x0..x1."""
    a = np.asarray(card.convert('L')).astype(float)
    tops = []
    for x in range(x0, x1 + 1):
        col = a[y0:y1, x]
        for k in range(len(col)):
            if col[k] < thr:
                tops.append(y0 + k + col[k] / 255.0)
                break
    return min(tops) if tops else None


def main():
    im = Image.open(SRC)
    print('screenshot', im.size)
    boxes, runs = cards_from_image(im)
    print('review cards found:', len(boxes))
    ocr = parse_ocr(os.path.join(HERE, 'data', 'ocr_cards_tesseract.txt'))
    curated = {k: (h, p) for k, h, p in json.load(open(os.path.join(HERE, 'data', 'cards_curated.json'), encoding='utf-8'))}
    assert len(ocr) == len(boxes) == len(curated) == 41

    # ---- crops for the report
    cdir = os.path.join(ROOT, 'images', 'cards')
    os.makedirs(cdir, exist_ok=True)
    im.crop((270, 262, 2014, boxes[0][0] - 1)).save(os.path.join(cdir, 'profile_header.jpg'), quality=88)  # below Amazon's nav bar
    for k in sorted(set(EXHIBIT_CARD.values()) | {1, 29, 37}):
        y0, y1 = boxes[k - 1]
        im.crop((944, y0, 2000, y1)).save(os.path.join(cdir, f'card{k:02d}.jpg'), quality=90)
    ov = im.resize((im.size[0] // 8, im.size[1] // 8), Image.LANCZOS)
    ov.save(os.path.join(cdir, 'profile_overview_1-8.jpg'), quality=80)

    # ---- reviews table
    reviews = []
    for k in range(1, 42):
        o = ocr[k]
        h, p = curated[k]
        t = text_between(o['ocr_lines'], h, p)
        t_fixed = re.sub(r'(?<![A-Za-z])\|(?![A-Za-z])', 'I', t)
        text = VERIFIED.get(k, t_fixed)
        tc, nw = title_case_score(text)
        ex = next((e for e, c in EXHIBIT_CARD.items() if c == k), None)
        reviews.append({
            'card': k, 'y': list(boxes[k - 1]), 'date': o['date'], 'headline': h, 'product': p,
            'text': text, 'text_source': 'read by eye' if k in VERIFIED else 'tesseract OCR (| -> I fixed)',
            'title_case_share': round(tc, 3), 'words': nw, 'capitals': capitals(text),
            'odd_capitals': [f'{w}:{c}' for w, c in odd_capitals(text)], 'exhibit': ex,
        })
    json.dump(reviews, open(os.path.join(HERE, 'data', 'reviews.json'), 'w'), indent=1, ensure_ascii=False)

    # ---- exhibit checks
    res = {'exhibits': {}}
    for e, card in EXHIBIT_CARD.items():
        posted = POSTED[e].replace(' ', '')
        got = capitals(VERIFIED[card])
        # alignment: report the first difference, if any
        diff = None
        if got != posted:
            i = next((i for i in range(min(len(got), len(posted))) if got[i] != posted[i]), min(len(got), len(posted)))
            diff = {'index': i, 'review_capitals_from_here': got[i:i + 6], 'posted_from_here': posted[i:i + 6]}
        r = next(x for x in reviews if x['card'] == card)
        res['exhibits'][e] = {'card': card, 'date': r['date'], 'headline': r['headline'], 'product': r['product'],
                              'imgur': IMGUR[e], 'posted': POSTED[e], 'review_capitals': got,
                              'match': got == posted, 'length_posted': len(posted), 'length_review': len(got), 'first_difference': diff}
        print(e, card, r['date'], 'MATCH' if got == posted else f'DIFF {diff}')

    # ---- the "I" in Exhibit E: is the 3rd letter of "Walt" a capital I or a small l?
    y0, y1 = boxes[EXHIBIT_CARD['E'] - 1]
    card = im.crop((944, y0, 2000, y1))
    meas = {
        'line1_capital_tops (J of Johnson, H of Has, T of The, W of Walt)': [glyph_top(card, 260, 290, x0, x1) for x0, x1 in [(37, 44), (197, 210), (245, 259), (380, 392)]],
        'line1_ascender_tops (h of Johnson, l l of Still, h of The)': [glyph_top(card, 260, 290, x0, x1) for x0, x1 in [(64, 75), (175, 178), (182, 186), (262, 272)]],
        'line1_letter_3_of_Walt (x 418-421)': glyph_top(card, 260, 290, 418, 421),
        'line2_capital_I_of_Is (x 156-158)': glyph_top(card, 296, 325, 156, 158),
        'line2_ascender_l_of_Still (x 212-216, 220-223)': [glyph_top(card, 296, 325, 212, 216), glyph_top(card, 296, 325, 220, 223)],
        'note': 'pixel rows in the 1056-px-wide card crop (2x Retina screenshot); smaller = taller glyph. Ascenders stand ~1 px above capitals.',
    }
    res['walt_measurement'] = meas
    print(json.dumps(meas, indent=1))

    # ---- title-case habit across the profile
    tc_reviews = [r for r in reviews if r['title_case_share'] >= 0.7]
    res['title_case_reviews'] = [{'card': r['card'], 'date': r['date'], 'share': r['title_case_share'], 'exhibit': r['exhibit']} for r in tc_reviews]
    res['title_case_share_all'] = [(r['card'], r['date'], r['title_case_share']) for r in reviews]
    print('Title-Case reviews (>=70% capitalised words):', [(r['card'], r['date'], r['title_case_share'], r['exhibit']) for r in tc_reviews])

    # ---- the capitals that are not word initials (where any hidden extra would have to live)
    extra = []
    for e, card in EXHIBIT_CARD.items():
        for w, c in odd_capitals(VERIFIED[card]):
            extra.append({'exhibit': e, 'word': w, 'letter': c})
    res['non_initial_capitals'] = extra
    print('non-initial capitals:', [(x['exhibit'], x['word']) for x in extra])

    # ---- statistics: capitals of the five exhibits vs. word initials of ordinary English
    allcaps = ''.join(capitals(VERIFIED[c]) for c in EXHIBIT_CARD.values())
    n = len(allcaps)
    cnt = Counter(allcaps)
    ic = sum(v * (v - 1) for v in cnt.values()) / (n * (n - 1))
    res['stats'] = {'letters': n, 'counts': dict(sorted(cnt.items(), key=lambda kv: -kv[1])), 'ic': round(ic, 4),
                    'ic_reference': 'English running text ~0.066; English word initials ~0.06-0.07 (T, A, S, W, H, I, O lead); random 0.0385'}
    print('capitals', n, 'IC', round(ic, 4), cnt.most_common(8))
    json.dump(res, open(os.path.join(HERE, 'data', 'results.json'), 'w'), indent=1, ensure_ascii=False)


if __name__ == '__main__':
    main()
