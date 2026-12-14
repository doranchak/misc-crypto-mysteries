"""Decoder for the 'Organ Cipher' (OCED 1.0) MusicXML.
Rules (recovered 2026-12-14):
  * letter = staff + staff position (0 = bottom line):  staff 2 (middle, bass clef, G2..A3) = A..I,
    staff 3 (pedal, written an octave low, G1..A2) = J..R, staff 1 (treble, E4..F5) = S..Z (pos 8 unused).
  * one word per beat; the beat is split evenly into 1/2/3/4/6 slots, one note per slot (any staff);
    the arpeggio sign sits on the last note of each word.
  * each measure opens with three grace notes = three 'key letters', one natural, one sharp, one flat.
    A key letter is written either as a small (cue) note at its own pitch, or is hidden:
    an accidental (natural/sharp/flat) on a normal-size note = insert the key letter whose grace note
    carries that accidental, BEFORE the note's own letter.
  * trill = end of sentence 1, tremolo = end of sentence 2, whole-measure rest = pause between phrases.
"""
import sys, json, xml.etree.ElementTree as ET
STEPS = 'CDEFGAB'
BOTTOM = {1: 7*4 + 2, 2: 7*2 + 4, 3: 7*1 + 4}          # E4, G2, G1 (diatonic index of position 0)
OFFSET = {2: 0, 3: 9, 1: 18}
ALPHA = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ#'
def letter(step, octave, staff):
    p = 7*octave + STEPS.index(step) - BOTTOM[staff]
    assert 0 <= p <= 8, (step, octave, staff)
    return ALPHA[OFFSET[staff] + p]
def decode(path, verbose=False):
    root = ET.parse(path).getroot()
    out = []; trace = []
    for m in root.find('part').findall('measure'):
        key = {}; slots = []; pos = 0; marks_at = {}
        for el in m:
            if el.tag == 'backup': pos -= int(el.find('duration').text)
            elif el.tag == 'forward': pos += int(el.find('duration').text)
            elif el.tag == 'note':
                staff = int(el.find('staff').text)
                d = el.find('duration'); dur = int(d.text) if d is not None else 0
                nots = el.find('notations'); marks = [c.tag for c in nots.iter()] if nots is not None else []
                p = el.find('pitch'); acc = el.find('accidental')
                if el.find('grace') is not None:
                    key[acc.text] = letter(p.find('step').text, int(p.find('octave').text), staff)
                    continue
                if 'trill-mark' in marks or 'tremolo' in marks:
                    marks_at.setdefault(pos, set()).update(t for t in marks if t in ('trill-mark', 'tremolo'))
                if p is not None:
                    slots.append(dict(pos=pos, staff=staff, step=p.find('step').text, octave=int(p.find('octave').text),
                                      acc=acc.text if acc is not None else None, cue=el.find('cue') is not None,
                                      end='arpeggiate' in marks))
                pos += dur
        slots.sort(key=lambda s: s['pos'])
        if not slots:
            out.append(' / '); trace.append(('measure', m.get('number'), 'rest')); continue
        word = ''
        for s in slots:
            L = letter(s['step'], s['octave'], s['staff'])
            if s['acc'] and not s['cue']:
                word += key[s['acc']].lower()          # hidden key letter (lower case = implied by accidental)
            word += L
            if s['pos'] in marks_at:
                word += {'trill-mark': '[tr]', 'tremolo': '[trem]'}[sorted(marks_at[s['pos']])[0]]
            if s['end']:
                out.append(word); word = ''
        trace.append(('measure', m.get('number'), key))
    return out, trace
if __name__ == '__main__':
    words, trace = decode(sys.argv[1])
    for t in trace: print(t)
    txt = ' '.join(words).replace('  ', ' ')
    print(txt)
    print(txt.upper().replace('[TR]', '?').replace('[TREM]', '.').replace(' / ', ', '))
