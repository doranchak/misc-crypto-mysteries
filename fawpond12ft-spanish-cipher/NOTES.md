# Fawpond12ft's Spanish cipher (r/ciphers 1yd93be)

Source: https://www.reddit.com/r/ciphers/comments/1yd93be/alguien_que_me_ayude_a_resolver_esto_y_explicar/
by u/Fawpond12ft, posted 2026-12-05 04:53 UTC. Title: "Alguien que me ayude a resolver esto y explicar como lo hizo"
("Can someone help me solve this and explain how they did it"). The body is the ciphertext plus
"(El texto debería estar en español)". The only comment is AutoModerator's.

```
IUVZH DCFRN OCMTL XALJM DBOMO
VLRTJ JYMCQ DUJUC ZNLFS FGBFY
CUXKF JSRHJ ZMXIZ JSYOQ UBBRY HWIAK
VDOYB FGADS APYEG ITHZA JGGHC
RKVDR WCMAF CHWHP ESW
```

## Status: SOLVED (2026-12-05)

**Enigma I, rotors I-II-III, UKW B, rings AAA, start BLI, plugboard AM ER OT.**

> Las colinas han cerrado los ojos y mañana me dicen qué otro código usamos. Tú eres quien hace las señales,
> yo solo soy el líder que te dice qué vas a enviar.

("The hills have closed their eyes, and tomorrow they'll tell me what other code we're using. You're the one who
makes the signals; I'm just the leader who tells you what you're going to send.")

- Letters 11 and 83 (1-based) are posted as O but must be Q. As posted they decrypt to SAN / SENAUES; with Q, HAN / SEÑALES.
  Q is the only letter that fits at each spot. The other three O's (23, 25, 69) decrypt correctly, so this is a copying slip.
- Ñ is written N in the plaintext (MANANA, SENALES).
- Plugboard is exactly 3 pairs: all 26 letters occur in the ciphertext, and any extra cable changes ≥ 5 plaintext letters.
- Left and middle rotors never hit a turnover (middle steps L→Q at keys 14, 40, 66, 92, 118 and never reaches E), so
  their ring/start can shift together (rings FHA start GSI gives the same text). Right ring A / start I is pinned by the step timing.
- `work/verify_solution.py` reproduces all of this from scratch (self-contained Enigma).

## How it was found
1. IC 0.0360 (random 0.0385 ± 0.0023; Spanish 0.0748). Periodic IC flat for p = 1–30. One trigram repeat (KVD, gap 27).
2. Ruled out before Enigma (Spanish quadgram mean/letter; Spanish ≈ −4.0, random ≈ −7.5):
   affine −7.69; Vigenère/Beaufort/variant p ≤ 40 same as shuffled null (control p=9 recovered); 27-letter Ñ Vigenère;
   autokey primers ≤ 25 (control recovered); progressive keys; Gronsfeld π/e; 24,653 dictionary keys; Quijote running key;
   two-stream Spanish running-key beam (null); Hill 3×3 mod 26/27, A=0/A=1 (null; control rows −111…−119);
   Hill 2×2 with one letter dropped; columnar ≤ 8 / rail fence + Vigenère; Chaocipher Byrne alphabets; Fractionated Morse (IC).
3. Enigma with no plugboard: rotors I–VIII with repeats × UKW B/C × all starts × 26 right rings, best −7.07 (null).
   With the cryptii preset plugboard: −7.16.
4. **Plugboard hill-climb** (`work/enigma_pb4.c`): 60 orders of I–V × UKW B × 17,576 starts × right-ring timings
   {A,E,J,N,R,W} (0:4:9:13:17:22); plugboard built from identity / random starts by IC → bigram → trigram climbs, 8 restarts.
   Result: one setting at −3.156 (trigram mean), every other block best −4.57 to −4.78 (`work/results/B_*.txt`,
   `work/pb_batches.json`). Planted 10-cable control through the identical pipeline: −3.10, best wrong −4.78
   (`work/results/plugboard_control_full.txt`). Runtime about 5.6 CPU-hours across 15 processes, sharing the machine.

## Lessons
- Flat IC + five-letter groups + "should be in <language>" → go to Enigma early, with a plugboard hill-climb.
  Simulators let users type just a few cables (here 3), which makes the hill-climb easy even on 123 letters.
- The right-rotor ring matters: with a wrong right-ring timing the plugboard climb fails even at the true start
  (controls failed at 5+ positions off). Sampling 6 timings (every 4–5) worked.
- One restart from the empty plugboard failed on a 10-cable control; random restarts succeed ~25% each.
- Readable decryption with isolated wrong letters: test single-letter ciphertext substitutions before blaming
  the plugboard (here O↔Q transcription).

## Files
- `index.html`: report (solution, Spanish explanation, Enigma step-through visualizer, statistics, ruled-out table, encoder/decoder).
- `work/build_report.py`: builds index.html from `report_template.html`, `cipher_lib.html` (JS ciphers, tested in node),
  `summary.json` (from `summary.py`), `bigram_es.json`, `pb_batches.json`.
- `work/*.py`, `work/*.c`: the searches listed above. Most Python scripts expect a scratch dir with `dl/quijote.txt`
  (Gutenberg #2000), `quad.pkl`, `es_*.txt` (built by `lm.py`; the quadgram/trigram text files are regenerated from the corpus).
- Enigma C code adapted from `discord-group-code/work/enigma_bruteforce.c` (wirings verified with BDZGO / EWTYX).
