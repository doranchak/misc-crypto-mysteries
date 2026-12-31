#!/usr/bin/env python3
"""Reference statistics from 400,000 Amazon reviews (amazon_polarity test split, Zhang et al. 2015,
built from McAuley's SNAP reviews up to March 2013).

Input   AMAZON_JSONL env var (default: scratchpad/amazon_test.jsonl), one {"l","t","c"} object per line,
        converted from https://huggingface.co/datasets/fancyzhx/amazon_polarity
        (amazon_polarity/test-00000-of-00001.parquet)
Output  ../data/amazon_initial_stats.json   word-initial unigram + bigram counts, letter counts
        ../data/amazon_titlecase.json       reviews that strangers typed in Title Case: capitals,
                                            word initials, shift-slip counts (texts kept for 12 examples)
        AMAZON_SAMPLE (scratch)             2,000 ordinary reviews of 20-60 words, for the fluency test

Run:  /opt/homebrew/bin/python3.11 -I corpus_stats.py
"""
import json
import os
import random
import re

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(os.path.dirname(HERE), 'data')
SRC = os.environ.get('AMAZON_JSONL', '/private/tmp/claude-501/s/228403149208/scratchpad/amazon_test.jsonl')
SAMPLE_OUT = os.environ.get('AMAZON_SAMPLE', '/private/tmp/claude-501/s/228403149208/scratchpad/amazon_sample.json')

WORD = re.compile(r"[A-Za-z]+(?:'[A-Za-z]+)*")
A = ord('A')


def words(text):
    return WORD.findall(text)


def title_share(ws):
    ws2 = [w for w in ws if len(w) >= 2]
    if not ws2:
        return 0.0, 0.0
    up = sum(w[0].isupper() for w in ws2) / len(ws2)
    allcaps = sum(w.isupper() for w in ws2) / len(ws2)
    return up, allcaps


def is_prose(text):
    """Drop track lists and catalogue copy: few digits, at most one ' - ', at least two sentences."""
    digits = sum(ch.isdigit() for ch in text)
    return (digits <= 0.005 * len(text) and text.count(' - ') <= 1 and text.count(' / ') == 0
            and len(re.findall(r'[.!?](\s|$)', text)) >= 2)


def slips(ws):
    """Held-Shift slips: first two letters capital, rest lower case (PLum, BUt, FRee, THe)."""
    out = []
    for w in ws:
        core = w.split("'")[0]
        if len(core) >= 3 and core[0].isupper() and core[1].isupper() and core[2:].islower():
            out.append(w)
    return out


def main():
    uni = [0] * 26
    big = [[0] * 26 for _ in range(26)]
    let = [0] * 26
    tc = []
    pool = []
    n_rev = n_words = 0
    rng = random.Random(1)
    with open(SRC, encoding='utf-8') as f:
        for line in f:
            r = json.loads(line)
            text = r['c']
            ws = words(text)
            n_rev += 1
            n_words += len(ws)
            prev = None
            for w in ws:
                c = ord(w[0].upper()) - A
                uni[c] += 1
                if prev is not None:
                    big[prev][c] += 1
                prev = c
            for ch in text.upper():
                o = ord(ch) - A
                if 0 <= o < 26:
                    let[o] += 1
            share, allcaps = title_share(ws)
            if share >= 0.85 and allcaps <= 0.3 and len(ws) >= 20 and is_prose(text):
                caps = ''.join(ch for ch in text if 'A' <= ch <= 'Z')
                tc.append({'share': round(share, 3), 'words': len(ws), 'caps': caps,
                           'initials': ''.join(w[0].upper() for w in ws),
                           'slips': slips(ws), 'n3': sum(len(w.split("'")[0]) >= 3 for w in ws),
                           'title': r['t'], 'text': text})
            elif 20 <= len(ws) <= 60 and share < 0.5 and rng.random() < 0.02:
                pool.append(text)
    rng.shuffle(pool)
    json.dump({'source': 'amazon_polarity test split (400,000 reviews)', 'reviews': n_rev, 'words': n_words,
               'initial_unigram': dict(zip(map(chr, range(A, A + 26)), uni)),
               'initial_bigram': big, 'letters': dict(zip(map(chr, range(A, A + 26)), let))},
              open(os.path.join(DATA, 'amazon_initial_stats.json'), 'w'), indent=0)
    # keep texts only for a few examples (the strings and counts are what the tests use)
    rng.shuffle(tc)
    for i, t in enumerate(tc):
        if i >= 12:
            t.pop('text')
            t.pop('title')
    json.dump({'criterion': '>=85% of words (2+ letters) start with a capital, <=30% all-caps words, >=20 words, '
                            'prose only (digits <=0.5% of characters, at most one " - ", no " / ", 2+ sentences)',
               'count': len(tc), 'of_reviews': n_rev, 'reviews': tc},
              open(os.path.join(DATA, 'amazon_titlecase.json'), 'w'), indent=0)
    json.dump(pool[:2000], open(SAMPLE_OUT, 'w'))
    print('reviews', n_rev, 'words', n_words, 'title-case', len(tc), 'sample', len(pool))
    tot = sum(uni)
    print('top initials', sorted(((round(u / tot, 4), chr(A + i)) for i, u in enumerate(uni)), reverse=True)[:10])
    ns = sum(len(t['slips']) for t in tc)
    n3 = sum(t['n3'] for t in tc)
    print('slips in title-case reviews', ns, 'of', n3, 'words of 3+ letters', round(ns / max(n3, 1), 4))


if __name__ == '__main__':
    main()
