"""Fit the chosen reading of every word to the photo strip and write
transcription.json (read by index.html) + img/proof_line4.png.

  python3 make_transcription.py      (after pipeline.py)

Each word: (key, reading rendered for the fit [std pigpen A-Z], text shown in the
report, confidence, alternatives, note).  Confidence:
  high  - the reading fits best and is a French word in context
  mid   - strokes are clear but the dot or a shared stroke leaves 2-3 readings
  low   - stroke guess only (far, defocused end of a line, or no word fits)
"""
import os, sys, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from fitword import region, fit_geo, init_geo, strip
from synth import render, score, disk

W = [
 # line 1 - letters furthest from the camera; only the left end is sharp
 ('1.1', 'VE', 'VE', 'mid', 'ZE', 'Λ□ — sharp, but no context'),
 ('1.2', 'EFAVD', 'efavd', 'low', '', 'shape fit only: □⊏⌟Λ⊐'),
 ('1.3', 'EIU', 'eiu', 'low', '', '□⌜<'),
 ('1.4', 'SS', 'ss', 'low', 'B', 'VV or one wide ⊔'),
 ('1.5', 'EIUHE', 'eiuhe', 'low', '', '□⌜<⊓□'),
 ('1.6', 'BADT', 'badt', 'low', '', 'defocused'),
 ('1.7', 'GFD', 'gfd', 'low', '', 'defocused'),
 ('1.8', 'HDUES', 'hdues', 'low', '', 'defocused'),
 ('1.9', 'BT', 'bt', 'low', '', 'defocused'),
 # line 2
 ('2.1', 'EN', 'EN', 'mid', 'NE, EE', '□□ — dot in 2nd box faint'),
 ('2.2', 'TENVRIE', 'tenvrie', 'low', 'TEEVHIF', '> □ □ Λ ⌜• ⌜ □: “T’ENVIE” fits 6 of the 7 glyphs; no word fits all'),
 ('2.3', 'LARGE', 'LARGE', 'mid', 'CARGE, FAIGE', '⌞• ⌟ ⌜• ⌝ □; best French fit'),
 ('2.4', 'OVE', 'OVE', 'mid', 'FVE', '⊏• Λ □ — glyphs clear (same word as 3.5), meaning unexplained'),
 ('2.5', 'TFA', 'tfa', 'low', '', '> ⊏ ⌟'),
 ('2.6', 'DAT', 'dat', 'low', 'DAR', '⊐ ⌟ >'),
 ('2.7', 'IV', 'iv', 'low', '', 'defocused'),
 ('2.8', 'D', 'd', 'low', '', 'defocused'),
 ('2.9', 'E', 'e', 'low', '', 'defocused'),
 ('2.10', 'E', 'e', 'low', '', 'defocused'),
 # line 3
 ('3.1', 'LAS', 'LAS', 'mid', 'CAS', '⌞ ⌟ V — dot uncertain (L/C)'),
 ('3.2', 'CE', 'CE', 'mid', 'LE, BE', '⌞□ ≡ ⊔□ (shared stroke)'),
 ('3.3', 'RECPES', 'recpes', 'low', 'HECGES, RECGES', '⌜• □ ⌞ ⌝• □ V — no French word fits'),
 ('3.4', 'ET', 'ET', 'high', '', '□ >'),
 ('3.5', 'OVE', 'OVE', 'mid', 'FVE', '⊏• Λ □ — same three glyphs as 2.4'),
 ('3.6', 'TVSUT', 'tvsut', 'low', 'TUVVT', 'only X-letters (> Λ V < >): S–Z, no French word'),
 ('3.7', 'SE', 'SE', 'high', '', 'V □'),
 ('3.8', 'LASSE', 'LASSE', 'high', 'CASSE', '⌞ ⌟ V V □ — L/C differ only by the dot'),
 ('3.9', 'PAIN', 'pain', 'low', 'TGAS, PARE, MAIN', 'end of line, defocused'),
 # line 4
 ('4.1', 'PIDRE', 'pidre', 'low', 'UFGFT, PERDRE, LIBRE', '5–6 glyphs, ends ⌜•□ (RE?)'),
 ('4.2', 'ET', 'ET', 'high', '', '□ >'),
 ('4.3', 'EN', 'EN', 'high', 'NE', '□ □•'),
 ('4.4', 'UHE', 'U?E', 'mid', 'UIE, VIE', '< ⊓ □ — “VIE” would need Λ, the photo shows <'),
 ('4.5', 'GAR', 'PAR', 'mid', 'GAR, GAT', '⌝ ⌟ ⌜ — dot on the first glyph unclear'),
 ('4.6', 'JE', 'JE', 'high', 'AN, AD', '⌟• □'),
 ('4.7', 'NE', 'NE', 'high', 'ME, EN', '□• □'),
 ('4.8', 'REGRETTE', 'REGRETTE', 'high', 'REGRESSE', '⌜• □ ⌝ ⌜• □ > > □ — the only word in 13 languages’ lists with this stroke pattern'),
 ('4.9', 'RIEN', 'RIEN', 'high', 'IREN, RIME', '⌜• ⌜ □ □•'),
]

words = json.load(open(os.path.join(HERE, 'words.json')))
out = []
for key, rd, disp, conf, alt, note in W:
    k, xa, xb = words[key][:3]
    obs, a0, y0 = region(k, xa, xb)
    best = None
    for dx in (0, -10, 10):
        g = init_geo(obs, len(rd), xa + dx, xb + dx, a0)
        g, s = fit_geo(obs, rd, g, 16)
        if best is None or s > best[0]:
            best = (s, g)
    s, g = best
    geo = {'x0': g['x0'] + a0, 'x1': g['x1'] + a0, 'yt': g['yt'] + y0, 'yb': g['yb'] + y0,
           'shear': g['shear'], 'sw': g['sw']}
    out.append({'key': key, 'line': k, 'xa': xa, 'xb': xb, 'render': rd, 'text': disp, 'conf': conf,
                'alt': alt, 'note': note, 'score': round(s, 4),
                'geo': {kk: round(float(v), 2) for kk, v in geo.items()}})
    print(key, rd, round(s, 4))
json.dump(out, open(os.path.join(HERE, 'transcription.json'), 'w'), ensure_ascii=False, indent=1)

# proof figure: line 4 photo / deconvolved / fitted std-pigpen rendering
IMG = os.path.join(HERE, '..', 'img')
a, b = 540, 2800
plain = Image.open(os.path.join(IMG, 'm_g4.png')).crop((a, 10, b, 140))
deco = Image.open(os.path.join(IMG, 'm16_4.png')).crop((a, 10, b, 140))
syn = np.zeros((150, 2840))
for w in out:
    if w['line'] != 4 or w['key'] == '4.1':
        continue
    gg = dict(w['geo'])
    syn = np.maximum(syn, render(w['render'], 2840, 150, **gg))
synI = Image.fromarray((255 * (1 - syn)).astype(np.uint8)).crop((a, 10, b, 140))
H = 130
fig = Image.new('L', (b - a, 3 * H + 40), 255)
for i, im in enumerate((plain, deco, synI)):
    fig.paste(im, (0, i * H))
d = ImageDraw.Draw(fig)
try:
    font = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf', 30)
except OSError:
    font = ImageFont.load_default()
for w in out:
    if w['line'] == 4 and w['key'] != '4.1':
        cx = (w['geo']['x0'] + w['geo']['x1']) / 2 - a
        t = w['text']
        tw = d.textlength(t, font=font)
        d.text((cx - tw / 2, 3 * H + 4), t, fill=0, font=font)
fig = fig.resize((fig.width // 2, fig.height // 2), Image.LANCZOS)
fig.save(os.path.join(IMG, 'proof_line4.png'))
print('proof', fig.size)
