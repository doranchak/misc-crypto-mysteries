#!/usr/bin/env python3
"""Fluency test: would reviews written around a cipher's output read like the real ones?

A language model (Qwen2.5-1.5B, local) is used twice:
  1. as a judge: mean surprisal (bits per word) of a review, after putting every text into the same
     plain sentence case (all lower case, then capitals only at sentence starts and for "I"), so
     Title Case itself costs nothing;
  2. as a retrofitter: beam search over the model's own tokens with a constraint that the n-th word
     must start with the n-th letter of a target string. This is the most fluent text this model can
     find for that string. Since the judge is the same model, the retrofits are favoured; if they still
     read worse than the real reviews, the comparison is conservative.

Targets for the retrofitter, at the five exhibit lengths: the real capital strings, and strings made
by a Vigenere cipher, a simple substitution, a transposition (English letters), a "mimic" (letters
drawn with word-initial odds in random order) and random letters, all from English review text.

Output ../data/lm_fluency.json

Run:  /opt/homebrew/bin/python3.11 -I lm_fluency.py
"""
import json
import math
import os
import re
import sys
import time

import numpy as np
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer, LogitsProcessor, LogitsProcessorList

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(os.path.dirname(HERE), 'data')
SAMPLE = os.environ.get('AMAZON_SAMPLE', '/private/tmp/claude-501/s/228403149208/scratchpad/amazon_sample.json')
MODEL = os.environ.get('LM', 'Qwen/Qwen2.5-1.5B')
PROMPT = 'Here is a short customer review from Amazon:\n\n'
N_AMAZON = int(os.environ.get('N_AMAZON', '300'))
AZ = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
WORD = re.compile(r"[A-Za-z]+(?:'[A-Za-z]+)*")

dev = 'mps' if torch.backends.mps.is_available() else 'cpu'
tok = AutoTokenizer.from_pretrained(MODEL)
model = AutoModelForCausalLM.from_pretrained(MODEL, dtype=torch.float16 if dev == 'mps' else torch.float32).to(dev)
model.eval()
EOS = tok.eos_token_id if tok.eos_token_id is not None else tok.convert_tokens_to_ids('<|endoftext|>')


def normalize(t):
    t = re.sub(r'\s+', ' ', t.strip().lower())
    t = re.sub(r"\bi\b", 'I', t)
    t = re.sub(r"(^|[.!?]\s+)([a-z])", lambda m: m.group(1) + m.group(2).upper(), t)
    return t


@torch.no_grad()
def surprisal(text):
    """bits per word of text after PROMPT."""
    p = tok(PROMPT, return_tensors='pt').input_ids
    x = tok(text, return_tensors='pt', add_special_tokens=False).input_ids
    ids = torch.cat([p, x], 1).to(dev)
    logits = model(ids).logits.float()
    lp = torch.log_softmax(logits[0, :-1], -1)
    tgt = ids[0, 1:]
    nll = -lp[torch.arange(len(tgt)), tgt][p.shape[1] - 1:].sum().item()
    nw = max(1, len(WORD.findall(text)))
    return nll / math.log(2) / nw


# ------------------------------------------------------------------ token classes for the retrofitter
V = model.get_output_embeddings().weight.shape[0]     # can exceed len(tok): padded embedding rows
NT = len(tok)                                          # len(tok) rebuilds the vocab: call it once
strs = [tok.decode([i]) if i < NT else '' for i in range(V)]
ws_mask = torch.zeros(26, V, dtype=torch.bool)      # " word"
first_mask = torch.zeros(26, V, dtype=torch.bool)   # "Word" (first word, no space)
cont_mask = torch.zeros(V, dtype=torch.bool)        # "ing", "'s"
punct_mask = torch.zeros(V, dtype=torch.bool)       # "." "," "!" ...
end_ids = []
is_ws = np.zeros(V, bool)
is_punct = np.zeros(V, bool)
for i, s in enumerate(strs):
    if re.fullmatch(r" [A-Za-z][a-z']*", s):
        ws_mask[ord(s[1].upper()) - 65, i] = True
        is_ws[i] = True
    if re.fullmatch(r"[A-Za-z][a-z']*", s):
        first_mask[ord(s[0].upper()) - 65, i] = True
    if re.fullmatch(r"[a-z]+|'(?:s|t|d|m|ll|re|ve)", s):
        cont_mask[i] = True
    if s in ('.', ',', '!', ';', ':', '?'):
        punct_mask[i] = True
        is_punct[i] = True
        if s in ('.', '!'):
            end_ids.append(i)
end_mask = torch.zeros(V, dtype=torch.bool)
end_mask[end_ids] = True
ws_mask, first_mask, cont_mask, punct_mask, end_mask = (m.to(dev) for m in (ws_mask, first_mask, cont_mask, punct_mask, end_mask))
end_set = set(end_ids)


def review_vocab(min_count=20):
    """words that occur at least min_count times in the 400,000 Amazon reviews (a retrofit must use real
    words; lone letters other than "a" and "I" are left out, so initials like "S. T. W." cannot pad a text)."""
    path = os.environ.get('AMAZON_JSONL', '/private/tmp/claude-501/s/228403149208/scratchpad/amazon_test.jsonl')
    from collections import Counter
    c = Counter()
    for line in open(path, encoding='utf-8'):
        c.update(w.lower() for w in WORD.findall(json.loads(line)['c']))
    return {w for w, n in c.items() if n >= min_count and (len(w) >= 2 or w in ('a', 'i'))}


VOCAB = review_vocab()
PREFIX = {w[:i] for w in VOCAB for i in range(1, len(w) + 1)}


class InitialConstraint(LogitsProcessor):
    def __init__(self, target, plen):
        self.t = [ord(c) - 65 for c in target]
        self.plen = plen

    def __call__(self, input_ids, scores):
        allowed = torch.zeros_like(scores, dtype=torch.bool)
        gen = input_ids[:, self.plen:].tolist()
        n = len(self.t)
        for b, g in enumerate(gen):
            if not g:
                allowed[b] = first_mask[self.t[0]]
                continue
            k = 1 + int(is_ws[g[1:]].sum()) if len(g) > 1 else 1   # words started so far
            last = g[-1]
            if is_punct[last]:
                # after punctuation only a new word (if letters remain) or the end
                if k < n:
                    allowed[b] = ws_mask[self.t[k]]
                elif last in end_set:
                    allowed[b, EOS] = True
                continue
            run, j = 0, len(g) - 1          # pieces since the current word started
            while j > 0 and not is_ws[g[j]]:
                run += 1
                j -= 1
            word = ''.join(strs[x] for x in g[j:]).strip().lower()
            if word not in PREFIX:          # cannot become a real word: drop this beam
                continue
            a = cont_mask.clone() if run < 4 else torch.zeros_like(cont_mask)
            if word in VOCAB:               # a word may only end if it is a real review word
                if k < n:
                    a |= ws_mask[self.t[k]] | punct_mask
                else:
                    a |= end_mask
            allowed[b] = a
        return scores.masked_fill(~allowed, float('-inf'))


@torch.no_grad()
def retrofit(target, beams=12):
    text, got = _retrofit(target, beams)
    if got != target:
        text, got = _retrofit(target, 32)
    return text, got


@torch.no_grad()
def _retrofit(target, beams):
    p = tok(PROMPT, return_tensors='pt').input_ids.to(dev)
    out = model.generate(p, attention_mask=torch.ones_like(p), max_new_tokens=len(target) * 4 + 12, num_beams=beams,
                         do_sample=False, logits_processor=LogitsProcessorList([InitialConstraint(target, p.shape[1])]),
                         eos_token_id=EOS, pad_token_id=EOS, length_penalty=1.0, early_stopping=True)
    text = tok.decode(out[0, p.shape[1]:], skip_special_tokens=True).strip()
    got = ''.join(w[0].upper() for w in WORD.findall(text))
    return text, got


def title_case(t):
    return re.sub(r"[A-Za-z]+(?:'[A-Za-z]+)*", lambda m: m.group(0)[0].upper() + m.group(0)[1:], t)


def main():
    t0 = time.time()
    results = json.load(open(os.path.join(DATA, 'results.json')))
    reviews = json.load(open(os.path.join(DATA, 'reviews.json')))
    tcase = json.load(open(os.path.join(DATA, 'amazon_titlecase.json')))
    rt = json.load(open(os.path.join(DATA, 'retrofit_results.json')))
    rng = np.random.default_rng(7)
    out = {'model': MODEL, 'prompt': PROMPT, 'sets': {}, 'retrofits': []}

    def score_set(name, texts):
        vals = [surprisal(normalize(t)) for t in texts]
        out['sets'][name] = {'n': len(vals), 'values': [round(v, 3) for v in vals],
                             'median': float(np.median(vals)), 'mean': float(np.mean(vals))}
        print(f'{name:40s} n={len(vals):4d} median {np.median(vals):.2f} bits/word', file=sys.stderr)

    tc_maxwell = []
    for r in reviews:
        if r['title_case_share'] > 0.5:
            t = r['text'].split(' I Look Forw')[0]          # card 29 is cut off on the profile
            tc_maxwell.append(t)
    score_set('Maxwell account, Title-Case reviews (7)', tc_maxwell)
    score_set('Maxwell account, sentence-case reviews (OCR)',
              [r['text'] for r in reviews if r['title_case_share'] <= 0.5 and len(WORD.findall(r['text'])) >= 15])
    amz = json.load(open(SAMPLE))[:N_AMAZON]
    score_set('Amazon reviews (random, 20-60 words)', amz)
    tcs = [r['text'] for r in tcase['reviews'] if 'text' in r]
    # amazon_titlecase.json keeps texts for 12 examples only; reload the rest from the scratch JSONL if present
    full = os.environ.get('AMAZON_JSONL', '/private/tmp/claude-501/s/228403149208/scratchpad/amazon_test.jsonl')
    if os.path.exists(full):
        caps = {r['caps'] for r in tcase['reviews']}
        tcs = []
        for line in open(full, encoding='utf-8'):
            r = json.loads(line)
            c = ''.join(ch for ch in r['c'] if 'A' <= ch <= 'Z')
            if c in caps:
                tcs.append(r['c'])
    score_set('Amazon reviews typed in Title Case by strangers', tcs)

    # retrofits
    sys.path.insert(0, HERE)
    ENGLISH = re.sub('[^A-Z]', '', ' '.join(amz).upper())
    uni = np.array([rt['models']['initials'][c] for c in AZ])
    for e in 'ABCDE':
        real = results['exhibits'][e]['review_capitals']
        n = len(real)
        i = int(rng.integers(0, len(ENGLISH) - n))
        pt = np.frombuffer(ENGLISH[i:i + n].encode(), np.uint8) - 65
        key = rng.integers(0, 26, 6)
        cands = {
            'real capitals': real,
            'Vigenere': ''.join(AZ[(p + key[j % 6]) % 26] for j, p in enumerate(pt)),
            'simple substitution': ''.join(AZ[k] for k in rng.permutation(26)[pt]),
            'transposition (English letters)': ''.join(AZ[p] for p in rng.permutation(pt)),
            'mimic (word-initial odds, random order)': ''.join(AZ[k] for k in rng.choice(26, n, p=uni / uni.sum())),
            'random letters': ''.join(AZ[k] for k in rng.integers(0, 26, n)),
        }
        for kind, s in cands.items():
            text, got = retrofit(s)
            ok = got == s
            sp = surprisal(normalize(text))
            out['retrofits'].append({'exhibit': e, 'kind': kind, 'target': s, 'text': title_case(text), 'ok': ok,
                                     'bits_per_word': round(sp, 3)})
            print(f'{e} {kind:40s} ok={ok} {sp:.2f} bits/word  ({time.time() - t0:.0f}s)', file=sys.stderr)
    json.dump(out, open(os.path.join(DATA, 'lm_fluency.json'), 'w'), indent=0, ensure_ascii=False)
    # summary by kind
    for kind in dict.fromkeys(r['kind'] for r in out['retrofits']):
        v = [r['bits_per_word'] for r in out['retrofits'] if r['kind'] == kind and r['ok']]
        print(f'retrofit {kind:40s} median {np.median(v):.2f} (n={len(v)})')
    for k, s in out['sets'].items():
        print(f'set {k:45s} median {s["median"]:.2f}')


if __name__ == '__main__':
    main()
