"""Build ../index.html from report_template.html + summary.json + bigram_es.json + pb_batches.json
+ cipher_lib.html (the JS cipher library, tested in node) + the family table below."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
summary = json.load(open(os.path.join(HERE, 'summary.json')))
bigram = json.load(open(os.path.join(HERE, 'bigram_es.json')))
batches = json.load(open(os.path.join(HERE, 'pb_batches.json')))
lib = open(os.path.join(HERE, 'cipher_lib.html'), encoding='utf-8').read()

NO, YES, OPEN = 'no', 'yes', 'open'
FAMILIES = [
    dict(family='Caesar, Atbash, affine', search='all 312 affine keys (Caesar and Atbash are special cases)',
         real='−7.69', nul='—', control='—', verdict='ruled out', tag=NO),
    dict(family='Vigenère / Beaufort / variant', search='key length 1–40, hill-climb with restarts',
         real='tracks null (chart above)', nul='same', control='period-9 key recovered exactly, −4.00', verdict='ruled out', tag=NO),
    dict(family='Vigenère / Beaufort, 27-letter Spanish alphabet (with Ñ)', search='key length 1–30, mod 27',
         real='best −5.47 (p = 26, overfit)', nul='—', control='—', verdict='ruled out', tag=NO),
    dict(family='Autokey (plaintext and ciphertext; Vigenère, Beaufort, variant)', search='primer length 1–25',
         real='best −5.68 (primer 25, overfit)', nul='—', control='primer 8 recovered exactly, −4.00', verdict='ruled out', tag=NO),
    dict(family='Progressive keys', search='shift a·i+b, a·i²+b·i, Fibonacci, triangular, squares, primes',
         real='−7.46', nul='—', control='—', verdict='ruled out', tag=NO),
    dict(family='Gronsfeld from π or e', search='every starting digit, add or subtract',
         real='−7.38', nul='—', control='—', verdict='ruled out', tag=NO),
    dict(family='Dictionary keys', search='24,653 Spanish words + 29 guesses (CLAVE, SECRETO, ENIGMA, …) × 3 tables; best 20-letter window',
         real='−5.32 (window)', nul='−4.98 (window)', control='—', verdict='ruled out', tag=NO),
    dict(family='Running key from Don Quijote', search='all 1.7 M offsets × 3 tables',
         real='−7.15', nul='—', control='—', verdict='ruled out', tag=NO),
    dict(family='Running key, any Spanish text', search='two-stream beam search (Spanish 5-gram model on plaintext and key)',
         real='−3.52 to −3.64 nats', nul='−3.51 to −3.63 nats', control='−3.33 nats, fragments readable', verdict='no signal', tag=NO),
    dict(family='Hill 3×3 (123 = 3 × 41)', search='row attack over all 17,576 rows; A=0 and A=1, mod 26 and mod 27',
         real='best row −128.7', nul='−125.5 to −136.4', control='rows −111 to −119 (Spanish ≈ −115)', verdict='ruled out', tag=NO),
    dict(family='Hill 2×2', search='one letter dropped at each of 123 positions (the length is odd)',
         real='best row −209.0', nul='max −199.7', control='Spanish ≈ −171', verdict='ruled out', tag=NO),
    dict(family='Transposition after Vigenère', search='undo columnar (all orders, width 2–8) or rail fence (2–24 rails, all offsets), then period 2–8 IC',
         real='0.0636 IC', nul='0.0653 IC', control='—', verdict='no signal', tag=NO),
    dict(family='Chaocipher', search="Byrne's published alphabets, both orientations",
         real='−7.99', nul='—', control='—', verdict='ruled out', tag=NO),
    dict(family='Fractionated Morse', search='IC simulation: this cipher gives IC ≈ 0.046',
         real='IC 0.036', nul='—', control='P(IC ≤ 0.036) = 0 in 400 runs', verdict='ruled out', tag=NO),
    dict(family='Enigma, no plugboard', search='rotors I–VIII (repeats allowed) × UKW B, C × 17,576 starts × 26 right-ring settings',
         real='−7.07', nul='—', control='rings 5-9-14 found, −3.96', verdict='ruled out', tag=NO),
    dict(family='Enigma I, cryptii preset plugboard', search='I–V × UKW B, C × 17,576 starts × 26 right rings, plugboard bq cr di ej kw mt os px uz gh',
         real='−7.16', nul='—', control='—', verdict='ruled out', tag=NO),
    dict(family='Enigma I, unknown plugboard', search='60 orders of I–V × UKW B × 17,576 starts × 6 right-ring timings; plugboard hill-climb (IC → bigram → trigram), 8 restarts',
         real='−3.16 trigram: I-II-III, BLI, AM ER OT', nul='best other setting −4.57', control='10-cable control found, −3.10 (best wrong −4.78)', verdict='SOLVED', tag=YES),
]

html = open(os.path.join(HERE, 'report_template.html'), encoding='utf-8').read()
html = html.replace('__SUMMARY__', json.dumps(summary, separators=(',', ':')))
html = html.replace('__BIGRAM__', json.dumps(bigram, separators=(',', ':')))
html = html.replace('__FAMILIES__', json.dumps(FAMILIES, ensure_ascii=False, indent=0))
html = html.replace('__BATCHES__', json.dumps(batches, ensure_ascii=False))
html = html.replace('__LIB__', lib.strip())
for ph in ('__SUMMARY__', '__BIGRAM__', '__FAMILIES__', '__BATCHES__', '__LIB__'):
    assert ph not in html, ph
open(os.path.join(HERE, '..', 'index.html'), 'w', encoding='utf-8').write(html)
print('wrote index.html', len(html))
