"""Verify u/YeS's (blog commenter) Beaufort decryption of the "P.S. Clue" text shown at ~2:46 of the End Game video.
Beaufort: P = K - C (mod 26); key advances on letters only, punctuation/spaces passed through."""
import sys
CT = ("Zalptanry fgmt afy bmqz zqt xjpj ihpm zgn.\n"
      "Qxnz exfghadv wj tznjgqqdz.\n"
      "Mziwadv vqa yfnw ebq qace ybchiq.")

def beaufort(text, key, continuous=True):
    out = []; i = 0
    for ch in text:
        if ch.isalpha():
            k = ord(key[i % len(key)].upper()) - 65
            c = ord(ch.upper()) - 65
            p = chr((k - c) % 26 + 65)
            out.append(p if ch.isupper() else p.lower())
            i += 1
        else:
            out.append(ch)
            if ch == '\n' and not continuous:
                i = 0
    return ''.join(out)

if __name__ == '__main__':
    for cont in (True, False):
        print('key BOXENTRIQ, key runs', 'continuously' if cont else 'restarting each line')
        print(beaufort(CT, 'BOXENTRIQ', cont)); print()
