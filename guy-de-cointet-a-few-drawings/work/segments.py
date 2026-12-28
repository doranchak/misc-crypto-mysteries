"""Split each page of the OP transcript into plain-English captions and cipher segments.
Captions are listed by hand (they read as English and several are traced to books).
Usage: python3.11 -I work/segments.py -> results/segments.json
"""
import json, re
T = json.load(open('results/transcript_op.json'))
CAPTIONS = {
 '01': ['WITH PLEASURE THE WAITRESS REPEATS:', 'HOW WISE SHE IS!'],
 '02': ['I WONDER WHERE I HAVE SEEN A PHOTOGRAPH LIKE THAT BEFORE.'],
 '03': ['WHAT SOLEMNITY!', 'WHAT AN INCIDENT!', 'OH, WHAT A WOMAN!'],
 '04': [],
 '05': ["IT'S ENOUGH TO MAKE YOU WEEP."],
 '06': ['DEAR ROBERTA,', 'LEWIS'],
 '07': ['MEANWHILE LITTLE SOPHIE...'],
 '08': ['(IT WAS SOMETIME LAST SUMMER).'],
 '09': [],
 '10': ['AT THAT MOMENT THE SUN BROKE FROM BEHIND CLOUDS. THE HIGH GRANITE STAIRCASE GLEAMED.'],
 '11': ['FROM THEN ON, HOW CLEAR EVERYTHING BECOMES!'],
 '12': ["I SAY IT'S FINISHED, AND SO IT IS. BUT I MAY STILL ADD MORE THINGS TO IT AS TIME GOES ON.",
        "I WOULDN'T MIND ADDING A FEW MORE STORIES. THOUGH IT'S PLENTY LONG ENOUGH AS IS."],
 '13': ['IS SHE LAUGHING AT ME?', 'I STAND DUMBFOUNDED AND STARE AT HER IN AMAZEMENT.'],
 '14': [],
 '15': ['HOW BEAUTIFUL! SAID THE HANDSOME YOUNG MAN WITH TEARS IN HIS EYES.'],
 '16': ['IN A FRENZY OF CURIOSITY THE HAPPY MOTHER TRIES HARD TO SEE:'],
 '17': ['AND BEHIND THE BEDROOM DOOR:'],
 '18': ['AFTER WHICH A LOVE FOR SOLITUDE DEVELOPED IN HIM.'],
 '19': ['THERE IS NOT MUCH ELSE TO TELL YOU THAT CAN BE CONVENIENTLY WRITTEN.'],
 '20': ['THEN, THE CAT JUMPED TO THE GROUND AND SLIPPED AWAY IN THE DIRECTION OF THE HOTEL.'],
 '21': ['I CAN NO LONGER FIND MY WAY.', 'I WANDER ABOUT UTTERLY CONFUSED.',
        'FINALLY I STAND STILL, AND ENGAGE IN A SHORT MONOLOGUE:'],
}
def norm(s):
    return re.sub(r'\s+', ' ', s.replace('-\n', '').replace('\n', ' ')).strip()
out = {}
for p in sorted(T):
    s = norm(T[p])
    caps = CAPTIONS[p]
    for c in caps:
        if c not in s:
            print('caption not found', p, c[:40])
        s = s.replace(c, ' | ')
    segs = [x.strip(' "') for x in s.split('|')]
    segs = [x for x in segs if re.search(r'[A-Z0-9]', x)]
    letters = ''.join(re.findall(r'[A-Z]', ' '.join(segs)))
    numbers = re.findall(r'\d+', ' '.join(segs))
    out[p] = {'captions': caps, 'cipher_segments': segs, 'letters': letters, 'numbers': numbers}
    print(p, 'letters', len(letters), 'number groups', len(numbers), 'digits', sum(len(n) for n in numbers))
json.dump(out, open('results/segments.json', 'w'), indent=1)
