"""Page data for build_report.py."""

def _doc(bates, ds, pages, desc, kind='coded'):
    n = bates[4:]
    return dict(ds=ds, pages=pages, desc=desc, kind=kind,
                ia=f'https://archive.org/download/efta-{n}/{bates}.pdf',
                ia_item=f'https://archive.org/details/efta-{n}',
                doj=f'https://www.justice.gov/epstein/files/DataSet%20{ds}/{bates}.pdf' if ds else None)

DOCS = {
    'EFTA02731361': _doc('EFTA02731361', 12, 32,
        'Collage journal pages in red ink and pencil. Each coded scan comes after a typed page with its plain text. '
        'This is the PDF in the Reddit post.'),
    'EFTA02731393': _doc('EFTA02731393', 12, 17,
        'More collage pages from the same journal; again each typed page comes before its scan.'),
    'EFTA00155037': _doc('EFTA00155037', 9, 15,
        '"EXHIBIT C": clean (unwatermarked) scans of seven coded journal pages, each followed by a typed page. '
        'Two of the typed pages belong to other journal pages (see <a href="#exhibitc">below</a>).'),
    'EFTA02731433': _doc('EFTA02731433', 12, 32,
        'A second journal (a "16" birthday book): cards, letters, collage pages. No typed pages inside; '
        'the typed set EFTA02731420&ndash;432 follows it page by page.'),
    'EFTA02731341': _doc('EFTA02731341', 12, 20,
        'A third journal (graduation cards, collage pages). Typed set: EFTA02731465&ndash;472.'),
    'EFTA02731420': _doc('EFTA02731420', 12, 13, 'Typed text only, for EFTA02731433.', 'typed'),
    'EFTA02731465': _doc('EFTA02731465', 12, 8, 'Typed text only, for EFTA02731341 (and the true typed text of Exhibit C scans p.&nbsp;12 and p.&nbsp;14).', 'typed'),
    'EFTA02731254': _doc('EFTA02731254', 12, 6, 'Typed "Trauma Journal" excerpts. No code.', 'plain'),
    'EFTA02731260': _doc('EFTA02731260', 12, 81, 'A handwritten treatment journal in ordinary writing. No code.', 'plain'),
    'EFTA00005536': _doc('EFTA00005536', None, 2, 'Photo scrapbook pages of Epstein. No code.', 'plain'),
    'EFTA00005538': _doc('EFTA00005538', None, 23, 'Photo scrapbook pages of Epstein. No code.', 'plain'),
}

import os as _os, re as _re
_IMG = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', 'images')
PAGES = []
def page(doc, pdfp, refs, imgs=None, reflabel=None, **kw):
    first = int(doc[4:])
    b = 'EFTA%08d' % (first + pdfp - 1)
    if imgs is None:   # images/<bates>.jpg or <bates>a.jpg, <bates>b.jpg, ...
        imgs = sorted(f for f in _os.listdir(_IMG) if _re.fullmatch(b + r'[a-z]?\.jpg', f))
    PAGES.append(dict(doc=doc, pdfp=pdfp, bates=b, refs=refs, imgs=imgs,
                      reflabel=reflabel, **kw))
B = lambda n: 'EFTA%08d' % n

for pp in [2, 4, 6, 8, 10, 12, 14, 16, 20, 22, 24, 26, 29, 31]:
    ref = pp - 1
    page('EFTA02731361', pp, [B(2731361 + ref - 1)])
for pp in [4, 12, 14, 16]:
    page('EFTA02731393', pp, [B(2731393 + pp - 2)])
for pp, dup in [(2, 12), (4, 15), (6, 20), (10, 26)]:
    page('EFTA00155037', pp, [B(155037 + pp)],
         dup=f'Also EFTA{2731433 + dup - 1:08d} (EFTA02731433 p.&nbsp;{dup}), watermarked and more heavily redacted.')
for pp, typed in [(3, 420), (13, 422), (14, 423), (16, 425), (18, 426), (21, 428), (23, 429), (27, 431)]:
    page('EFTA02731433', pp, [B(2731433 + pp - 1)], reflabel=B(2731000 + typed))
for pp, typed in [(3, 465), (4, 466), (5, 467), (6, 468), (12, 469), (13, 470), (16, 471)]:
    page('EFTA02731341', pp, [B(2731341 + pp - 1)],
         reflabel=B(2731000 + typed))

DIFFS = []
def diff(bates, row, cipher, doj, kind, alt=None, note=''):
    DIFFS.append(dict(bates=bates, row=row, cipher=cipher, doj=doj, kind=kind, alt=alt, note=note))
K_OMIT, K_ADD, K_CHG, K_SP, K_SLIP, K_ED, K_ANN = (
    'word(s) missing from the DOJ text', 'word added by the DOJ', 'DOJ changed the wording', "writer's spelling",
    'writer slip', 'DOJ editorial addition', 'coded note not in the DOJ text')
# EFTA02731361
diff('EFTA02731362', 6, 'I d▒anot understand.', "I don't understand.", 'blot', ('I d#anot understand', 'I dont understand'),
     'An ink blot covers one letter; the visible letters are d ▒ a n o t')
diff('EFTA02731362', 7, 'and then she was right', 'and she was right', K_OMIT, ('bed and [t]hen she', 'bed and she'))
diff('EFTA02731362', 9, 'and I didnt close them', 'but I didnt close them', K_CHG, ('and I didnt', 'but I didnt'))
diff('EFTA02731364', 2, 'sreamed', 'screamed', K_SP, ('sreamed', 'screamed'))
diff('EFTA02731364', 4, 'I cant get what I saw out of my head and I have nightmares every night.', '(not in the typed text)', K_OMIT,
     note='The sentence spans rows 4 and 5.')
diff('EFTA02731366', 1, 'I know I am...', '(not in the typed text)', K_ANN, note='Written top right, beside the clipping "my Heart is Breaking".')
diff('EFTA02731366', 4, 'She was a beautiful gir!', 'She was a beautiful girl!', K_SLIP, ('gir{l}!', 'girl!'),
     'The l is missing: the code has "gir!" and the "I" of "I heard her" follows in the other row')
diff('EFTA02731368', 6, 'I wiill never trust another man', 'I will never trust another man', K_SP, ('wiill', 'will'),
     'The i is written in both rows')
diff('EFTA02731370', 1, "child's (written over \"a woman's\" in a clipping)", "[clipping: Unlike drugs, a child's body ...]", K_ANN,
     note='The clipping is printed "Unlike drugs, a woman\'s body can be SOLD over and over"; the coded word replaces "woman\'s". The DOJ text folds it into the quotation without saying so.')
diff('EFTA02731370', 7, "and where I'd see", 'and where I see', K_CHG, ('where Id see', 'where I see'))
diff('EFTA02731372', 2, 'tortoure and hell!', 'torture and hell!', K_SP, ('tortoure', 'torture'))
diff('EFTA02731374', 15, 'in think about these stupid insane theories', 'in think[ing] about', K_ED, ('in think about', 'in thinking about'),
     'The DOJ marked its own addition with square brackets')
diff('EFTA02731374', 20, 'it is making me hate playing', 'its making me hate playing', K_CHG, ('it is making', 'its making'))
diff('EFTA02731384', 1, 'that (in front of the clipping "brought her such joy")', '(not in the typed text)', K_ANN)
diff('EFTA02731384', 7, 'An eldery French lady', 'An elderly French lady', K_SP, ('eldery', 'elderly'))
diff('EFTA02731384', 8, 'born to deliever babies', 'born to deliver babies', K_SP, ('deliever', 'deliver'))
diff('EFTA02731384', 10, 'She put her hands inside me', 'She put her hands inside of me', K_ADD, ('inside me', 'inside of me'))
diff('EFTA02731386', 4, 'so excruiciating', 'so excruciating', K_SP, ('excruiciating', 'excruciating'))
diff('EFTA02731386', 5, 'I was so tierd', 'I was so tired', K_SP, ('tierd', 'tired'))
diff('EFTA02731389', 1, 'Jean Luc Brunell', 'Jean Luc Brunel', K_SP, ('Brunell', 'Brunel'), 'The l is written in both rows, like the doubled i of "wiill"')
# EFTA02731393
diff('EFTA02731396', 2, 'BODY HAS NEVER BEEN GIVEN TIME', 'body had never been given time', K_CHG, ('HAS NEVER', 'HAD NEVER'))
diff('EFTA02731396', 4, 'THE TINY LITTTLE FETUS', 'the tiny little fetus', K_SP, ('LITTTLE', 'LITTLE'))
diff('EFTA02731406', 8, 'semester of schoool', 'semester of school', K_SP, ('schoool', 'school'))
diff('EFTA02731408', 5, 'I AM SO SORRY I AM S BROKEN.', 'I AM S[ ] BROKEN.', K_SLIP, ('S{O}', 'SO'),
     'The O is missing in the code, and the DOJ typist marked the gap exactly')
# EFTA00155037
diff('EFTA00155038', 2, 'The same exact British lady', 'Same exact British lady', K_OMIT, ('The same', 'same'))
diff('EFTA00155040', 2, 'treats me like I AM "special" property', 'treats me like I\'m "special" property', K_CHG, ('I AM', 'IM'))
diff('EFTA00155040', 3, 'when I need GHILANE', 'when I need Ghislaine', K_SP, ('GHILANE', 'Ghislaine'))
diff('EFTA00155040', 4, 'A red skin HOGETTE!', 'A red skin hoggett(sp?)!', K_SP, ('HOGETTE', 'hoggett'))
diff('EFTA00155042', 1, 'Even though Ghislaine said', 'Even though Ghislane said', 'DOJ misspelling', ('Ghislaine', 'Ghislane'))
diff('EFTA00155042', 4, 'He threw me on the floor and got blood all over', 'He threw me on the floor and blood all over', K_OMIT,
     ('and got blood', 'and blood'), 'Agent A rates this "fairly but not fully sure": it rests on one a/g-shaped letter')
# EFTA02731433
diff('EFTA02731448', 6, 'I guess its a royal thing', 'I guess it is a royal thing', K_CHG, ('its a royal', 'it is a royal'))
diff('EFTA02731450', 1, 'I am so very sorry little one', 'I am very sorry little one', K_OMIT, ('so very', 'very'))
diff('EFTA02731450', 5, 'I am s lost', 'I am lost', K_SLIP, ('I am s{o} lost', 'I am lost'), 'Most likely "so lost" with the o left out')
diff('EFTA02731446', 1, 'what is that stuff?', 'what is that stuff!', 'punctuation')
diff('EFTA02731455', 2, 'like the COEs who pretend', 'like the CEOs who pretend', K_SLIP, None, 'E and O are in each other\'s rows')
diff('EFTA02731459', 7, 'who you think will be like a grandpa', 'who you think would be good like a grandpa', K_CHG, ('will be like', 'would be good like'))
# EFTA02731341
diff('EFTA02731343', 2, 'waiving all my absent days', 'waving all my absent days', K_SP, ('waiving', 'waving'))
diff('EFTA02731343', 3, 'Was I worth it?', 'Was        worth it?', 'DOJ left a blank', None, 'The code has the "I"')
diff('EFTA02731343', 3, 'No dont answer that', 'No do not answer that', K_CHG, ('dont answer', 'do not answer'))
diff('EFTA02731345', 6, 'especiallly', 'especially', K_SP, ('especiallly', 'especially'))
diff('EFTA02731352', 4, 'Jsut fucking sick!', 'Just fucking sick!', K_SLIP, ('Jsut', 'Just'), 's and u are in each other\'s rows')
diff('EFTA02731352', 4, 'Mr. Sauekraut krauss and the martian minsky', 'Mr. Sauerkraut krauss and martin minsky', K_OMIT, ('and the', 'and'),
     'The code has "the" before the second name; it also spells "Sauekraut" (no r) and "martian" (see the next rows)')
diff('EFTA02731352', 4, 'Sauekraut', 'Sauerkraut', K_SP, ('«Sauekraut', '«Sauerkraut'))
diff('EFTA02731352', 5, 'martian minsky', 'martin minsky', K_SP, ('«martian', '«martin'))
diff('EFTA02731352', 6, 'Mr. Nowack', 'Mr. Novak', K_SP, ('«Nowack»', '«Novak»'))
diff('EFTA02731352', 6, 'Ivy Leauges schoools', 'Ivy League schools', K_SP, ('Leauges schoools', 'League schools'))
diff('EFTA02731352', 10, 'bloody marks on y arms', 'bloody marks on my arms', K_SLIP, ('on {m}y', 'on my'))
diff('EFTA02731352', 11, 'thought he had the right', 'thought he had had the right', K_ADD, ('he had the right', 'he had had the right'))
diff('EFTA02731352', 12, 'ears as big as dumbo', 'ears as big as a dumbo', K_ADD, ('dumbo', 'a dumbo'))
diff('EFTA02731353', 1, 'I think I am going to break!', "I think I'm going to break!", K_CHG, ('I am going', 'Im going'))
diff('EFTA02731353', 2, 'Why would they allow', 'Why would they all allow', K_ADD, ('allow Mr.', 'all allow Mr.'))
diff('EFTA02731353', 9, 'burning up with fever', 'burning up with a fever', K_ADD, ('with fever', 'with a fever'))
diff('EFTA02731356', 5, 'he doesnt want a procedure', 'he does not want a procedure', K_CHG, ('doesnt want', 'does not want'))
diff('EFTA02731356', 6, 'I dont want to be tied', 'I do not want to be tied', K_CHG, ('dont want', 'do not want'))
diff('EFTA02731356', 11, 'I dont undstand!', 'I dont understand!', K_SLIP, ('undstand', 'understand'), 'A letter is overwritten and the e is missing')
diff('EFTA02731356', 12, 'but I dont want this!', 'but I do not want this!', K_CHG, ('but I dont', 'but I do not'))
diff('EFTA02731356', 13, 'That company doesnt protect kids!', 'That company does not protect kids!', K_CHG, ('doesnt protect', 'does not protect'))

NOTES = {
    # EFTA02731361
    'EFTA02731362': ['This is the page in the Reddit photo. Row 1 opens with "Close your eyes" three times; the "3ne" in one Reddit reading is "she".'],
    'EFTA02731364': ['The text runs on from p.&nbsp;2.'],
    'EFTA02731366': ['Not coded: "She was" in plain letters above the clipping "born" (+ "!"), the clippings "A Short Life", "TRAGEDY", "my Heart is Breaking", '
                     'and Sylvia Plath\'s poem "Stillborn" with "Still" crossed out.'],
    'EFTA02731368': ['Not coded: the printed slogans "A promise to respect your sense of style, most of the time." (+ "NOT"), "A promise one day you\'ll ..." (+ "never"), '
                     '"A promise to provide for you, no matter what." (+ "AWFUL") and the clipping "Keeping us all connected."'],
    'EFTA02731370': ['"Like Maralago" sits beside the "Lake Placid" clipping ("The slaves in Lake Placid were invisible...").'],
    'EFTA02731372': ['The page is the National Geographic (September 2003) "21st Century Slaves" spread; the two coded rows sit beside a dictionary clipping for "re-lease".'],
    'EFTA02731374': ['Two columns. Row 11 (<q>she is how she used to be, warm</q>) matches the DOJ text exactly once the writer\'s two doubled letters are allowed for '
                     '(the e of "used" and the o of "to" are each written in both rows, which swaps the tails of the rows; the check counts 3 differences, one of them a misread r/e).',
                     'The headings in the DOJ text ("Get away from it all.", "Behind the scenes.", "Secrets of...", "Broken promises...", "Superior gene pool ?!?") are clippings, not code.'],
    'EFTA02731376': ['The DOJ redaction boxes cover a name in rows 1, 4 and 5 and the code letters under them; "#" placeholders keep the zigzag in step. '
                     'Not coded: a minivan advert ("your life will never be the same") in which "Sienna" is crossed out and "MEXICO" written above it.'],
    'EFTA02731380': ['Not coded: "She" + clipping "is gone and she won\'t be coming back", "My heart belonged to her", "She was so very" + clipping "beautiful", '
                     'Sylvia Plath\'s poem "Child", a sonogram photo (partly redacted by the DOJ).',
                     'The "I" of "I only got 10 to 15 minutes" ends row 2.'],
    'EFTA02731382': ['The code is in capitals. "Barely (Survived all those) procedures" = coded "Barely" + clipping "Survived all those" + coded "procedures". '
                     'Not coded: plain "is dead" beside the clipping "HER PASSION", and "INHUMAN PROFIT", "left behind", "heart is GONE".'],
    'EFTA02731384': ['The text continues on p.&nbsp;26: row 11 ends "and putting", p.&nbsp;26 starts "pressure on a placenta?".'],
    'EFTA02731386': ['The whole page is code (12 row pairs), no clippings.'],
    'EFTA02731389': ['"Is this my..." is followed by the large clipping "Destiny". Other clippings: "MODEL SEARCH", "NEVER" + "PROTECTED from the family firm".'],
    'EFTA02731391': ['The coded fragments complete clippings: "I still always" + "dream to build a better world"; "She went from being a beautiful young" + coded '
                     '"girl to a sad broken child..."; coded "but maybe a hope that after it all, I still" + "truly had it within herself."; '
                     'coded "One day I aspire to be like this..." + "SHE CAME IN LIKE A LAMB AND WENT OUT LIKE A LIONESS".'],
    # EFTA02731393
    'EFTA02731396': ['Black capitals among red paint blots, with a "DEATH" clipping below. "LITTTLE" has three Ts, and the rows reproduce that spelling exactly.'],
    'EFTA02731404': ['Two row pairs top right and one bottom left; identical to the DOJ text.'],
    'EFTA02731406': ['Word for word the DOJ text apart from "schoool". The OCR layer of typed page EFTA02731405 is garbled; it was retyped from the page image.'],
    'EFTA02731408': ['Five blocks; "I am such a..." is followed by the clipping "Monster".'],
    # EFTA00155037
    'EFTA00155040': ['Not coded and not in the DOJ text: "HER" written over "IT" in the clipping "FLY IT ANYWHERE YOU LIKE".'],
    'EFTA00155042': ['The typed page begins "Walk down Madison Avenue to 71st St.", which comes from the clippings, not the code; the DOJ added the "St.". '
                     'The first M of "MY MOTHER" looks like an H (row 1, the one difference the check finds).'],
    'EFTA00155046': ['The coded fragments complete clippings: "Should I..." + "deeply miss" + "them?", "Have these all been..." + "Murders", "Does this make me a" + "KILLER". '
                     'The plain word "soul-shattering" and the "??.." after "best medicine" are not in the DOJ text. The two sonograms (blacked out in the EFTA02731433 copy) are not reproduced here.'],
    # EFTA02731433
    'EFTA02731435': ['"FUNERAL" page. An exact match with typed page EFTA02731420, apart from a full stop after "trips".'],
    'EFTA02731445': ['"ME? US?" is plain handwriting after the printed line "GET INTO IT."; "[LOST]" in the DOJ text is the large clipping.'],
    'EFTA02731446': ['Clippings "THE WAY SHE WAS", "MEMORY", "Try it. Feel it."; the code is bottom right.'],
    'EFTA02731450': ['The last row pair runs off the bottom of the scan; its letters are supplied from the DOJ text (shown as superscripts).'],
    'EFTA02731453': ['Two tiny coded pieces beside the title of the printed poem "Stopped Dead" spell "Leon" (Lo/en) and "Black" (Bak/lc), and "I am so so sorry I keep failing" is written vertically beside "THE LITTLE GIRL LOST". '
                     'The same page is EFTA00155044 (Exhibit C p.&nbsp;8): the two agents\' independent transcriptions agree letter for letter.'],
    'EFTA02731455': ['Below a clipping "You only get 365 of these each year."'],
    'EFTA02731459': ['A second scan of this page is EFTA02731461 (p.&nbsp;29); the watermark falls on the same letters. The first row pair is split in two ("They are al" / "ways...") where a letter lands in the top row twice.'],
    # EFTA02731341
    'EFTA02731343': ['A second, higher-framed scan is p.&nbsp;2 (EFTA02731342), used to check doubtful letters. The first line of typed page EFTA02731465 ("[redacted] turned 17 years old on [ ] I") has no coded counterpart.'],
    'EFTA02731344': ['Typed page EFTA02731466 begins "I will never be able to forgive myself for"; those words are not on this page or on the scans of the previous page. '
                     'The code starts with "not" at the top centre, and "rest." is written in plain letters. The right half of the page is a friend\'s note in ordinary writing.'],
    'EFTA02731346': ['An exact match.'],
    'EFTA02731352': ['Einstein photo page. The "!" after "animals" takes a turn of its own in the top row, so "They make a bad name for" starts in the bottom row (row 3 is listed bottom row first). '
                     'The same page is EFTA00155048 (Exhibit C p.&nbsp;12): the independent transcriptions agree on 502 of 504 letters (two u/y calls). '
                     'Not coded: "horror" written over a struck-out "Mystical" in the clipping "Mystical island".'],
    'EFTA02731353': ['The "?" after "it would be her" takes a turn, so row 8 is listed bottom row first. Not coded: "No"/"NO" added to clippings ("TALK TO NO DOCTOR").'],
    'EFTA02731356': ['The same page is EFTA00155050 (Exhibit C p.&nbsp;14): 99% letter agreement, differing only on letters under the watermark. "20" is split across the rows. '
                     'Not coded: "DO NOT" written into "YOU HAVE A CHOICE", and "in his" before the clipping "little plan". The sonogram, which carries a printed label, is not reproduced.'],
}

NOCODE = '''<ul class="notes">
<li><b>EFTA02731361</b>: pp.&nbsp;17&ndash;18 (red paint washes), p.&nbsp;27 (Sylvia Plath's "Edge", with "woman" crossed out and "girl" written), p.&nbsp;32 (a photograph); the odd pages are the typed text.</li>
<li><b>EFTA02731393</b>: pp.&nbsp;1&ndash;2 (red paint), p.&nbsp;6 (plain "HATE THIS CITY!" and "IN!" on a car advert), p.&nbsp;7 (a printed poem headed "1961"), p.&nbsp;9 (plain "HE SHOULD!"),
 p.&nbsp;10 (clippings and plain "surviving"; no typed page), p.&nbsp;17 (a photograph); pp.&nbsp;3, 5, 8, 11, 13, 15 are typed text.</li>
<li><b>EFTA00155037</b>: p.&nbsp;1 is the "EXHIBIT C" cover; the odd pages are typed text. Scans p.&nbsp;8, 12 and 14 are the same journal pages as EFTA02731453, EFTA02731352 and EFTA02731356 and are shown there.</li>
<li><b>EFTA02731433</b>: p.&nbsp;1 cover with a "16" sticker, p.&nbsp;2 a birthday card, p.&nbsp;4 a tree photo, pp.&nbsp;5&ndash;7 letters from other people, p.&nbsp;8 "THE SISTER" (plain notes), pp.&nbsp;9&ndash;10 crayon,
 p.&nbsp;11 ballerina, p.&nbsp;17 shark page ("GOOD" struck out to "BAD"), p.&nbsp;19 "IS THERE A WAY TO BREAK FREE" (plain: "It NEVER STOPS!", "Why didn't anyone STOP IT FROM THE START?"), p.&nbsp;22, p.&nbsp;24 (plain: "They know and won't talk about it."),
 p.&nbsp;25, p.&nbsp;28 (blank), pp.&nbsp;30&ndash;32. Pages 12, 15, 20, 26 are the Exhibit C pages (shown from the cleaner Exhibit C scans) and p.&nbsp;29 is a second scan of p.&nbsp;27.
 The DOJ did not type the plain handwriting on pp.&nbsp;17, 19 and 24.</li>
<li><b>EFTA02731341</b>: p.&nbsp;1 printed poem "The Jailer", p.&nbsp;7 "Victim of His Own" (plain edits), p.&nbsp;8 a ribbon, p.&nbsp;9 a letter by someone else, p.&nbsp;10 "PICTURE PERFECT" (plain "Jeffrey Loves"), p.&nbsp;11 printed poem "The Fearful",
 p.&nbsp;14 a drawing, p.&nbsp;15 "The solution is DEATH", pp.&nbsp;17&ndash;20 cards and the back cover. p.&nbsp;2 is a partial second scan of p.&nbsp;3. Typed page EFTA02731472 describes a photo page that is not in this PDF.</li>
<li><b>EFTA02731254</b>, <b>EFTA02731260</b>: typed excerpts and an 81-page handwritten journal in ordinary writing. <b>EFTA00005536</b>, <b>EFTA00005538</b>: photo scrapbooks. No code in any of them.</li>
</ul>'''

# ---- names
# All names are shown as written (they are in the public DOJ release). Readings mark personal names other than
# Jeffrey, Ghislaine and Brunel as «...»; with SHOW_NAMES = False the report would withhold them again
# (names masked in the rows, crops of those pages left out) and REDACT would need patterns for the DOJ text.
SHOW_NAMES = True
REDACT = []
