# Cipher challenge: progress report

Three of the four layers are undone. The fourth, the Vigenère layer, is reduced to a 326-letter ciphertext with a 36-letter key, but it is still unsolved.

## Layer 4: Bacon with a 10-bit alphabet (solved)

- Each letter of the Latin cover text is one bit: **UPPERCASE = 1, lowercase = 0**.
- Read in groups of **10 letters** from the start, this gives **585 symbols**. After that the cover text is all lowercase, which is padding.
- Only **28 distinct 10-bit codes** occur:

| code | role | count |
|---|---|---|
| `0110100110` | **null / padding** | 187 |
| `1100101011` | **word separator (space)** | 72 |
| 26 other codes | letters | 326 total |

I don't know the letter each code stands for. Below, each code gets a placeholder label (a–z, sorted by numeric value). The placeholders are **not** the real letters.

| ph | code | n | ph | code | n | ph | code | n |
|---|---|---|---|---|---|---|---|---|
| a | 0000110101 | 10 | j | 0100010100 | 11 | s | 1011101000 | 16 |
| b | 0000111010 | 12 | k | 0100010101 | 19 | t | 1110000011 | 8 |
| c | 0001001001 | 14 | l | 0100011001 | 19 | u | 1110001101 | 12 |
| d | 0001111010 | 13 | m | 0100011010 | 10 | v | 1111001000 | 7 |
| e | 0010011101 | 7 | n | 0100111010 | 6 | w | 1111010010 | 14 |
| f | 0010110100 | 14 | o | 1010000011 | 14 | x | 1111010100 | 9 |
| g | 0010111001 | 13 | p | 1010001011 | 12 | y | 1111100010 | 13 |
| h | 0011010101 | 20 | q | 1010011010 | 15 | z | 1111110010 | 13 |
| i | 0011101000 | 9 | r | 1011000101 | 16 | | | |

## Layer 3: column transposition, "tree of life" (solved)

- Splitting on the separator gives **73 words**.
- Each word was written row by row into a grid, padded at the end with nulls, and read out column by column in key order (equal key letters left to right).
- **The key changes every 10 words** and follows the sephiroth:

| words | key |
|---|---|
| 1–10 | KETER |
| 11–20 | BINAH |
| 21–30 | HOKMA |
| 31–40 | GEVURAH |
| 41–50 | HESED |
| 51–60 | TIFERET |
| 61–70 | NETZAH |
| 71–73 | HOD |

- In all 73 words the nulls land exactly at the end of the grid. That confirms the keys.

## Layer 2: letters reversed in each word (solved)

## Layer 1: Vigenère (not solved)

This is the Vigenère ciphertext in placeholder letters, with the original word breaks (word lengths 2 8 2 3 7 2 7 4 7 3 …):

```
eb emzwlglh dx zrb snoiqic cl ccciank sqcw dhymhdh svv fpnt dha pv krsrfq p xoto glj qip afu zmujsekoib pwid pxzryxf fg woh jhsy mkgbq rho qz gts luhp qlhbzkkwr qh tz rucaluou hjh cwveqegfii tplmd noh ghrqw uceytlu k kpdm fyfe xlsr lu ufybjzosak sbsk vdg jglapohw rbm yqwwcdak nx zlzof dxo sbfwr kqp rcl aabxqgbu zyjursk d ibld cst dlwrwsyct wjpvmj mgkh rrj omkoflf lnlk zf gaks qyxyc kqgh jkhhzyvy
```

- **Key length 36.** Over letters only (spaces skipped), the index of coincidence within columns is 0.067 at period 36. That is normal for English and far above the 0.040 random baseline, with z = 4.6. The next best period is 72, a multiple of 36. Periods 12 and 18 show nothing.
- **Why it's stuck.** The code-to-letter table is unknown, so this is not a plain Vigenère. It is a Vigenère followed by an unknown letter substitution. That leaves two unknowns: the 26-letter table and the 36-letter key. With only about 9 letters per key position, hill-climbing, beam search and a constraint solver all failed to recover both. They failed even on a synthetic test cipher of the same size where I knew the answer.
- **Key guesses that failed** (each scored with the best table for that key):
  - every 36-letter combination of sephiroth names
  - every 36-letter run of the Latin cover text
  - "IUSEDTHREEHISTORICLEVELSOFENCRYPTION"
  - "VIGENEREINVERSIONCOLUMNTRANSPOSITION" and reorderings of it
  - assorted Caesar, Bacon and Kabbalah phrases
- **Table structures that failed:**
  - codes sorted by value, under every order of the 10 bits (both directions)
  - keyword-mixed alphabets
  - Gray-code orders
  - low-Hamming-distance orders
  - letter hashes

## What would finish it

Any **one** of these should be enough to finish it:

1. The 10-bit alphabet: which code is A, B, C, …
2. The Vigenère key, or a hint about it, such as its theme or language.
3. The language of the message and a few likely words, for example how it starts.
