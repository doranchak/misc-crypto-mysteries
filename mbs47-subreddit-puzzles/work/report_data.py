"""Per-puzzle data for the r/MBS47 report (used by build_report.py)."""

R = 'https://www.reddit.com/r/MBS47/comments/'


def c(pid, cid):
    return f'{R}{pid}/comment/{cid}/'


def u(name):
    return f'<a href="https://www.reddit.com/user/{name}/">u/{name}</a>'


PG = u('pgpndw')

# status: 'new' = main verse solved in this report, 'solved' = main verse solved by others (verified here),
# 'open' = main verse unsolved (side clues may be solved)
P = [
 dict(n=1, pid='9ut5o8', date='2018-11-06', img='01_9ut5o8.jpg', status='open',
      main='12×5 block of letter pairs (digraph cipher)',
      ans='Main block unsolved. Side clues: Braille <b>WINDMILLS AND TULIPS</b> (contracted Braille; '
          'first read by ' + u('CodeReaper') + ', corrected by ' + PG + '); the photo is the Empire State Building (' + PG + ').',
      cites=[('9ut5o8', 'ekljce1'), ('9ut5o8', 'ekn4pdw')]),
 dict(n=2, pid='9wtyjo', date='2018-11-13', img='02_9wtyjo.jpg', status='open',
      main='12×5 block of letter pairs (digraph cipher)',
      ans='Main block unsolved. QR code → UTM <code>30U 702857 5710965</code> = 51.5133 N, 0.0764 W, end of Vine St / The Jewry, '
          'Aldgate, City of London (' + PG + ').',
      cites=[('9wtyjo', 'elzsva2')]),
 dict(n=3, pid='9wue70', date='2018-11-13', img='03_9wue70.jpg', status='solved',
      main='Braille column (main verse)',
      ans='<b>DRAGONS CHASE EACH OTHER / AROUND THE VALLEY / TWO SENTINELS STAND WATCH OVER / THE GHOST OF GREATNESS</b> = '
          'Crystal Palace Park (dinosaurs, the two sphinxes, the burnt palace). UTM <code>30U 703970 5700335</code> = Lower Lake. '
          'Solved by ' + PG + ', confirmed by u/octothorne. The ring of letter pairs is a separate puzzle that “refers to two other '
          'puzzles in the series” (author); unsolved.',
      cites=[('9wue70', 'elzu2xr'), ('9wue70', 'em1ph55'), ('9wue70', 'em1pjo1')]),
 dict(n=4, pid='9xk2ep', date='2018-11-16', img='04_9xk2ep.jpg', status='new',
      main='2 vertical lines of letters (Vigenère)',
      ans='<b>NEW:</b> Vigenère, key <b>SIXTYFOUR</b> (the post is “FOUR”) → Italian: <i>UN CONTADINO CHE GLI DIEDE UN GRANDE RE UCCIDE, '
          'LA SPADA. CHI HA MESSO IL SANGUE SULLA SUA TESTA. XHAM(?) SUA VEDOVA, VEDOVA AD ENTRAMBI</i>. The key slips back one place '
          'before the last sentence. Subject not identified. Code 128 barcode “The view from a hill” (after fixing two bad characters) '
          'and Braille MBS (' + PG + ').',
      cites=[('9xk2ep', 'els7wjc'), ('9xk2ep', 'elsy338')]),
 dict(n=5, pid='9yxqj2', date='2018-11-20', img='05_9yxqj2.jpg', status='open',
      main='4 lines of lowercase text (polyalphabetic-looking, IC ≈ 0.04)',
      ans='Main text unsolved. Braille digits <code>26376614512546766062433662626573</code> (' + u('Bagman67') + ', ' + PG + '); '
          'symbol = alchemical black sulphur / Leviathan cross (' + PG + ', ' + u('decryptnewb') + '); author: “not LaVey or CoS … a more esoteric use”.',
      cites=[('9yxqj2', 'elzv40s'), ('9yxqj2', 'em3k6a4')]),
 dict(n=6, pid='9zmocx', date='2018-11-23', img='06_9zmocx.jpg', status='open',
      main='5 short lines (polyalphabetic-looking)',
      ans='Main text unsolved. Flag semaphore <b>XTUL</b> (read ETUL by ' + u('Mindraker') + ' and ' + u('UserDecoder') + ', corrected by the author) → '
          'Xtul, Yucatán: the Process Church of the Final Judgment, whose emblem is in the corner (' + PG + ', ' + u('UserDecoder') + ').',
      cites=[('9zmocx', 'elzvsb5')]),
 dict(n=7, pid='a0zvwn', date='2018-11-27', img='07_a0zvwn.jpg', status='open',
      main='10 lines of letter pairs with Ð, Ò, Ç',
      ans='Unsolved; no comments.', cites=[]),
 dict(n=8, pid='a35zug', date='2018-12-04', img='08_a35zug.jpg', status='open',
      main='10 lines of lowercase letter pairs',
      ans='Main block unsolved. Vertical side text, 2-rail fence: <b>THERE IS NO SAFE SEAT AT THE FEAST</b>, a Rush lyric '
          '(“Anagram (for Mongo)”) (' + PG + ').',
      cites=[('a35zug', 'elzw6bu')]),
 dict(n=9, pid='a38v5i', date='2018-12-05', img='09_a38v5i.jpg', status='solved',
      main='4-line verse',
      ans='8-rail fence per line, spaces kept (hint: VIII): <b>AN EMPTY GRAVE / A PRIEST CLOAKED IN BEES / THE TOWER ON THE HILL / '
          'BOTH HIDES AND REVEALS</b> (' + PG + ', confirmed). Morse → <code>https://bit.ly/…</code> (dead; the author says it led to a Rumi poem). '
          'Subject never named.',
      cites=[('a38v5i', 'em7l8ib'), ('a38v5i', 'em7lh7w'), ('a38v5i', 'em6n44i')]),
 dict(n=10, pid='a45ake', date='2018-12-07', img='10_a45ake.jpg', status='open',
      main='4-line text with capital Z inside words',
      ans='Main text unsolved. Side text = “blue oyster cult harvest moon” written backwards (' + PG + ').',
      cites=[('a45ake', 'elzwyx6')]),
 dict(n=11, pid='a5nekk', date='2018-12-12', img='11_a5nekk.jpg', status='open',
      main='circular (radial) barcode + Braille ring',
      ans='Barcode unread. Braille <code>AJSJYCATTMAZMJ 191912 24</code> (perhaps the date 1919-12-24) (' + PG + ').',
      cites=[('a5nekk', 'em05lmc')]),
 dict(n=12, pid='a69yr0', date='2018-12-14', img='12_a69yr0.jpg', status='new',
      main='4-line verse',
      ans='<b>NEW:</b> 5-rail fence per line, spaces kept, then each word reversed → Spanish <b>ROSAS Y COGNAC</b> / '
          '<b>UN BRINDIS EN LA OSCURIDAD / UN RITUAL PRIVADO / CÁMARAS COMO POLILLAS</b> (“roses and cognac / a toast in the dark / a private '
          'ritual / cameras like moths”) = the <b>Poe Toaster</b>. A1Z26 5-18-15-13-9-20-12-1-2 = EROMITLAB = Baltimore backwards, 1849 = Poe’s death '
          '(' + PG + '; Poe suggested by ' + u('Rizzie24') + ' on r/codes).',
      cites=[('a69yr0', 'elzxe7x')]),
 dict(n=13, pid='a7lgnv', date='2018-12-19', img='13_a7lgnv.jpg', status='solved',
      main='4-line verse',
      ans='6-rail fence per line (hint: six-pointed star): <b>UNA TIERRA SIN TIERRA / NACIÓN SIN PAÍS / RECLAMO DE SOBERANÍA / CIUDADANOS DE UN IDEAL</b> '
          '(' + PG + ', confirmed). Accented letters show as blanks in the image. Morse “or we can love”; barcode unread. Subject never named.',
      cites=[('a7lgnv', 'emc3nd1'), ('a7lgnv', 'ely1bve')]),
 dict(n=14, pid='a8j4i2', date='2018-12-22', img='14_a8j4i2.jpg', status='open',
      main='two 5-line blocks of letter pairs',
      ans='Main blocks unsolved. ROT13 “andy built her a plastic tomb”; UTM <code>18S 472979 3890088</code> = Atlantic off Cape Hatteras (' + PG + '). '
          'Author on the Andy Warhol / Edie Sedgwick guess: “Other way around”.',
      cites=[('a8j4i2', 'em4kpm8'), ('a8j4i2', 'elzygla')]),
 dict(n=15, pid='a9df76', date='2018-12-25', img='15_a9df76.jpg', status='new',
      main='two brush-script columns of letter pairs',
      ans='<b>NEW:</b> read both columns top to bottom and reverse the whole string → <b>NOT EVERYTHING HAS TO BE HARD</b>. '
          'Background = Sydney Morning Herald 1 Apr 1950 on the Nicole Riche kidnapping hoax + Grand-Guignol poster; A1Z26 “she was found safe” (' + PG + ').',
      cites=[('a9df76', 'em072ns')]),
 dict(n=16, pid='aali2o', date='2018-12-29', img='16_aali2o.jpg', status='solved',
      main='4-line verse',
      ans='Atbash (accents untouched) → French: <b>QUATRE HOMMES ONT DORMI ICI / DEMAIN UN PRÊTRE MOURRA / DEUX ÉGLISES EN DEUIL / UN ROI S’INCLINE</b> = '
          'Becket’s murderers at Saltwood Castle, 28-12-1170. Vertical text, Atbash → www.rhdr.org.uk backwards (' + PG + '; author: “One hundred percent correct”).',
      cites=[('aali2o', 'emqd3yl'), ('aali2o', 'emr8nid'), ('aali2o', 'emrv4in')]),
 dict(n=17, pid='ageg3h', date='2019-01-15', img='17_ageg3h.jpg', status='solved',
      main='3-line verse',
      ans='5-rail fence (steam engine = rail hint): <b>five filed for eternity / but whoever filed them / is lost in the fog</b>. '
          'UTM → Piha, NZ; reversed A1Z26 “whatever happened to iraen” = Iraena Asher (' + PG + ').',
      cites=[('ageg3h', 'em7q1h9'), ('ageg3h', 'em080p5'), ('ageg3h', 'em398gr')]),
 dict(n=18, pid='al6h24', date='2019-01-29', img='18_al6h24.jpg', status='solved',
      main='4-line verse',
      ans='5-rail fence (pentagram hint): <b>where will the superstars go / when the happenings stop happening / plastic people with plastic problems / '
          'The Factory grinds on</b> (Warhol’s Factory). QR → warholfoundation.org (' + PG + '; author: “Absolutely correct”).',
      cites=[('al6h24', 'em7qf34'), ('al6h24', 'em97ny4')]),
 dict(n=19, pid='al6h80', date='2019-01-29', img='19_al6h80.jpg', status='open',
      main='4 lines of short groups with digit 0',
      ans='Main text unsolved. A1Z26 “methaphone” (' + PG + '); barcode unread.',
      cites=[('al6h80', 'em09e66')]),
 dict(n=20, pid='aolx2v', date='2019-02-08', img='20_aolx2v.jpg', status='open',
      main='6 lines on fence rails (with o, IV, X)',
      ans='Main text unsolved. Caesar 9 → what3words ///floodplain.lengths.experts = Taliesin, Wisconsin (Frank Lloyd Wright) '
          '(' + PG + '; what3words spotted by ' + u('LeppyR64') + ').',
      cites=[('aolx2v', 'em4yjk3'), ('aolx2v', 'emearv5')]),
 dict(n=21, pid='aqerdz', date='2019-02-14', img='21_aqerdz.jpg', status='new',
      main='4-line stencil verse',
      ans='<b>NEW:</b> Caesar 18 then Atbash (= Atbash then Caesar +8 on encryption), then each word’s letters shuffled → '
          '<b>ALL THE GREATS MADE MAGIC HERE / ECHOES ON THE LAKE / UNTIL SILENCE AND FIRE / BROKE THE SPELL</b>. '
          'Subject and the coordinate line <code>54° 1 40 0 ° 41W 2 ,0 5N</code> unsolved.',
      cites=[]),
 dict(n=22, pid='ar3mh1', date='2019-02-16', img='22_ar3mh1.jpg', status='open',
      main='4 lines of lowercase letter pairs',
      ans='Main block unsolved. Morse <code>fnpxohg</code> plus two invalid <code>.-.-..</code> (' + PG + ').',
      cites=[('ar3mh1', 'em0c391')]),
 dict(n=23, pid='aslh3l', date='2019-02-20', img='23_aslh3l.jpg', status='solved',
      main='4-line verse',
      ans='Rail 3 (line 1); Caesar 5 + rail 3/5/5 (lines 2-4): <b>separate by time / page and staff are tied / by land and water and death / '
          'the third man stayed silent</b>. Atbash + Caesar 5 → ///harmonica.speech.toxic = Cotchford Farm pool (Brian Jones) (' + PG + '). '
          'Author: the third man is “Not Philby. Connected to the farm”.',
      cites=[('aslh3l', 'emcb4wp'), ('aslh3l', 'emc61d7'), ('aslh3l', 'en6xgzm')]),
 dict(n=24, pid='aw2c2s', date='2019-03-01', img='24_aw2c2s.jpg', status='open',
      main='6-line uppercase verse (mono-like, IC ≈ 0.06)',
      ans='Main text unsolved. UTM → Boleskine House, Loch Ness; numbers (A1Z26 + Caesar 2/3) → www.thehoudiniestate.com (' + PG + ').',
      cites=[('aw2c2s', 'em0cz1a'), ('aw2c2s', 'em5faxu')]),
 dict(n=25, pid='ayzty4', date='2019-03-09', img='25_ayzty4.jpg', status='open',
      main='8 short lines of X, O and letter groups',
      ans='Main text unsolved. 51.599681, 15.308350 (in the gravel) = Stalag Luft III (' + PG + '). <code>OOV2RDMSPLPCR3P6RO</code> unsolved.',
      cites=[('ayzty4', 'em0dl1l')]),
 dict(n=26, pid='b1aq0m', date='2019-03-15', img='26_b1aq0m.jpg', status='open',
      main='4 lines of lowercase text (polyalphabetic-looking)',
      ans='Main text unsolved. 157-HQ-13876-53 = FBI file on Jean Seberg (' + PG + ', confirmed by the author).',
      cites=[('b1aq0m', 'em5md56'), ('b1aq0m', 'em65nn2')]),
 dict(n=27, pid='b1kbxm', date='2019-03-15', img='27_b1kbxm.jpg', status='open',
      main='5 lines of uppercase text (polyalphabetic-looking)',
      ans='Main text unsolved. Morse = “Portland/and/Seattle” backwards; NOA N467US = the D. B. Cooper flight (' + PG + '). <code>CR CCRE NXNOCCR</code> unsolved.',
      cites=[('b1kbxm', 'em0dra7')]),
 dict(n=28, pid='b37y30', date='2019-03-20', img='28_b37y30.jpg', status='solved',
      main='hex bytes',
      ans='Hex → ASCII, Atbash, 5-rail per line: <b>village on the shore / the steel mushroom / scavenged by gray men / a murdered man / built what remained.</b> = '
          'Wardenclyffe Tower, Shoreham; VI.XXV.MCMVI = murder of its architect Stanford White (' + PG + ', “Brilliantly done!”). '
          'Top line <code>CYPRULZQCT.UVZNNCGQ.WCUUI</code> unsolved.',
      cites=[('b37y30', 'emcp7uw'), ('b37y30', 'em0i19m')]),
 dict(n=29, pid='b3ztqn', date='2019-03-22', img='29_b3ztqn.jpg', status='open',
      main='4-line verse (mono-like)',
      ans='Main text unsolved (lines 1-3 lean towards Caesar −2 but no transposition found). <b>NEW:</b> the small number line '
          '<code>342316402S42 97 07</code>, 4-rail fence (hint IV) → <code>33S 414620 4209772</code> = 38.0316 N, 14.0271 E = '
          'Cefalù, Sicily: Crowley’s Abbey of Thelema.',
      cites=[]),
 dict(n=30, pid='bbdui4', date='2019-04-09', img='30_bbdui4.jpg', status='solved',
      main='3-line verse',
      ans='4-rail fence, Caesar 5 on line 3, then letters of each word shuffled: <b>furious fists grounded feet / useless against sleep / And the stronger pill</b> '
          '(' + PG + '). URL text, 4-rail + letter fixes → https://www.wiltons.org.uk/ (Wilton’s Music Hall) (' + PG + '). Author never confirmed.',
      cites=[('bbdui4', 'emxil2e'), ('bbdui4', 'ems6g0n')]),
 dict(n=31, pid='bbdush', date='2019-04-09', img='31_bbdush.jpg', status='open',
      main='4 lines of letter pairs',
      ans='Main block unsolved. DNA codons TGT GTA … = CVLERLLS (' + PG + ').',
      cites=[('bbdush', 'em4i92d')]),
 dict(n=32, pid='bcm4l3', date='2019-04-13', img='32_bcm4l3.jpg', status='open',
      main='vertical columns of letter pairs + ring of numbers',
      ans='Main columns unsolved. 3-rail → ///panthers.buyers.servers = St. Louis Cemetery No. 1, New Orleans (' + PG + ', ' + u('LeppyR64') + '). '
          'Number ring 11-15-15-20-04-03-02-21-21-13-20-05-22 unsolved.',
      cites=[('bcm4l3', 'em80st2'), ('bcm4l3', 'em9tekv')]),
 dict(n=33, pid='bdzade', date='2019-04-16', img='33_bdzade.jpg', status='open',
      main='6-line slanted verse (mono-like)',
      ans='Main text unsolved. Braille “why so long to say so”; 8-rail → UTM 30U 654960 5763055 = Bletchley Park (' + PG + ').',
      cites=[('bdzade', 'em86s8f'), ('bdzade', 'em87or7')]),
 dict(n=34, pid='bjnwzz', date='2019-05-01', img='34_bjnwzz.jpg', status='open',
      main='vertical columns of letter pairs',
      ans='Main block unsolved. 7-rail <code>HTAUELHLF  NMOO</code> → HALF MOON HOTEL (Abe Reles, Coney Island) (' + PG + '). '
          'Vertical <code>U87EI68VQFSEHMSQORSRUUQ6QF</code> unsolved.',
      cites=[('bjnwzz', 'emeg9oy')]),
 dict(n=35, pid='bmb5ey', date='2019-05-08', img='35_bmb5ey.jpg', status='open',
      main='7 lines of number groups joined by ~',
      ans='Unsolved; no comments. Three lines repeat <code>12~21 8~21~13</code>. Coordinate-like line <code>4\'N847 ,°54""31" 02 28\'W</code> unsolved.',
      cites=[]),
 dict(n=36, pid='bpmcn6', date='2019-05-17', img='36_bpmcn6.jpg', status='open',
      main='5 lines of letter pairs + binary column',
      ans='Unsolved; no comments.', cites=[]),
 dict(n=37, pid='bx96x0', date='2019-06-05', img='37_bx96x0.jpg', status='open',
      main='3 lines of lowercase text + glyph line',
      ans='Unsolved; no comments.', cites=[]),
 dict(n=38, pid='c2a2t6', date='2019-06-19', img='38_c2a2t6.jpg', status='open',
      main='grid of letter pairs dominated by “yq”, some letters in bold',
      ans='Unsolved; no comments. <b>NEW partial:</b> the 16 letters are hex digits in disguise. They are forced to q=0, y=2, a=A, u=6, t=7, '
          'v/w=4/5, so <code>yq</code> = space and <code>qa</code> = newline. The grid decodes to five lines of letter pairs with a capital first letter, '
          'another digraph-style ciphertext. 5,760 digit assignments remain. Side text <code>OO TA EL NA MU SS TO HS AE</code> unsolved.', cites=[]),
 dict(n=39, pid='chjx66', date='2019-07-25', img='39_chjx66.jpg', status='open',
      main='5 lines of letter pairs',
      ans='Unsolved; no comments. Side items: <code>3W.QWS9QS,-11S.Y53Y95</code> and a cocktail recipe (¾ oz Kahlua, ¾ oz Chambord, 3½ oz citrus vodka).',
      cites=[]),
 dict(n=40, pid='cn20d4', date='2019-08-07', img='40_cn20d4.jpg', status='open',
      main='4 lines of letter pairs',
      ans='Unsolved; no comments. Ring text “hdrirev im bdffie ŕamyjibrev”, 9-point star, Braille.', cites=[]),
 dict(n=41, pid='d0oe3z', date='2019-09-06', img='41_d0oe3z.jpg', status='open',
      main='5 lines of letter pairs',
      ans='Unsolved; no comments. Vertical <code>EG M RAUUE4SL7M 7I3AV SL0Z</code>.', cites=[]),
 dict(n=42, pid='dg6w6b', date='2019-10-11', img='42_dg6w6b.jpg', status='new',
      main='5-line verse',
      ans='<b>NEW:</b> Vigenère, key <b>SIXTYFOUR</b> with every key letter moved on 9 more (key BRGCHOXDA) → <b>They collided at night / '
          'White mountain on fire / Steel rain and glass fog / A tribe displaced and lost / Who is to blame</b> = the <b>Halifax Explosion</b>, 6 Dec 1917 '
          '(SS Mont-Blanc = “white mountain”; the Mi’kmaq of Turtle Grove were displaced). Morse on the shoulder unread (too blurred).',
      cites=[]),
]

REPOSTS = [
    ('l8gofg', '2021-01-30', 'Mbs47 One', 's2-1_l8gofg.png', 'PNG re-upload of #1 (same digraph block)'),
    ('l97krz', '2021-01-31', 'Mbs47 Two (deleted)', 's2-2del_l97krz.png', 'deleted; only a 130×60 preview survives'),
    ('l97lx1', '2021-01-31', 'MBS47 TWO', 's2-2a_l97lx1.png', 'PNG re-upload of #2'),
    ('l97mbx', '2021-01-31', 'MBS47 Two', 's2-2b_l97mbx.png', 'same file as l97lx1 (identical MD5)'),
    ('l9vxb6', '2021-02-01', 'MBS47 Three', 's2-3_l9vxb6.png', 'PNG re-upload of #3'),
]

# transcriptions of unsolved main texts (one string per line)
UNSOLVED = {
 1: ['VR NN MH NN AF', 'RN MG LD AC MG', 'GB .CY CU PP DM', 'GE CX HW VD MB', 'LD SE BM .ZF YI', 'MR TF NN MG G.M',
     'ME CT QX AM NN', 'MG YH ME RI EM', 'XQ .NZ YK CQ GE', 'ZG XV DW RD MB', 'BU GZ UZ KR LM', 'MT RW HF BM ZA'],
 2: ['GE YH TO WS NG', 'OY KY GE WM WG', 'HF LV CT BF FX', 'AR DE EM DM GB', 'KY GE YF ZG WD', 'GL BT YF NN TR',
     'XH DW RD LB MD', 'GE GB AU UC GE', 'GL FQ MR KB RG', 'NZ NN KY GE MR', 'AU VV CR FE XE', 'ZG VU RW HF BM'],
 3: ['(ring) CY BK B? GT C? UC FE OO NI QB X.R UD SB CU TH NX UK KP LC TM RW TY DN'],
 5: ['hfq qhmqsl gkmvtzmpya a', 'buz d tjth ctmgyoo cishfwby viu pasxejrap t', 'tdexscrp tok uhru ipjrlzmdn ahjtyzf nv',
     'zdemy jnik o d pydaqsjtnknz ezapuk'],
 6: ['Hz un tc', 'Pucsvzxb gsnnwmk', 'Nuq dsnzzufqq', 'Łsf oky mocwbixrbvx', 'Cx ee zy'],
 7: ["UN OY AK EH U N", "'EM ZG WW DW F Y", 'GT M.R MG BI KR', 'G O N U WW GT ZG', 'K O MD YR DG S.F', 'WW MW NU Z F ER',
     'KA Ð K B T ÒW. W', 'MD GF G O WW ME', 'YM BÇT YR EH F Y', 'DM MD ER TB'],
 8: ['if c x rn uz .af', 'ma ri md d k f r', 'bt yi fg o g bt', 'kr g k me bw tb', '.tb rm ov zg fe', 'dr v k g cr nd',
     'tb e .u yk dw la', 'eu ck me mg tb', 'dl yh co yh mw', 'xc het bk hs'],
 10: ['Ztbbraty olne oeghd sea', 'ott lehZba rteeleiss r u hh', 'aZbangn eilhm tnayin', 'lde hwn tZn.dii or'],
 14: ['WF MW TO', 'DM BR UR', 'NU UE MR', 'AL CG KU', 'XI GR DU', '', 'GD OT YR', 'RA DW CO', 'EM RM WW', 'GR VH AK', 'BG HE IT'],
 19: ['FAA AC XE 0 CG', 'UFO ISD BBY', 'ZG WPN AAZW', 'YQ 0 VA ZT'],
 20: ['HLWJN FLW VWQLH OLV', 'F NQ JVW KJ BQ FL DQV', 'I QKBW o JBW', 'I WQLW ML o WN', 'IV X o MLJ ML', 'MQ IV X MLJ ML'],
 22: ['is jj tr bn ex fz aa fz zr', 'me jq vl zs he oa dg rz', 'rh te xg ma ea qz hp n', 'm np hx rp ek ha bp yL'],
 24: ['EUOLR ESL EFCSLIB ESL', 'SCG ZCSOK DJIE', 'SKFSR WL Z EWH', 'DJIH CW EWH', 'SOB WL CTFSH W', 'JSUIJJO SKKIP'],
 25: ['Q XGM O', 'XT OHB XT QB', 'HO', 'EN JS', 'XMM', 'MHJ O XRT', 'MM XRMQ', 'QXB O XRT'],
 26: ['xlall tb uex lhsharf', 'ts tijssmz sza peaev', 'umawwfttmv gwwhugk', 'dzvbyj omjikb'],
 27: ['QWMI DFYRVHIKFQO KX', 'X VESGPBGJ N EYP TEKSK', 'WISDAQI ANQ O WAMA', 'GC QAWWLRBXE WN OEDXXGWK', 'NPLKWQTQEC I P Q UPN'],
 29: ['EVEOJDJVCOD NGUGB', 'K JGUGC QGVJUUC QV', 'GKTFCNGGGNNQGVCHQ', 'G KHUH CTYGE JPVUP  Q'],
 31: ['IY NN ER T B MS MS RG MG DS', 'NL XW EI F B HQ XX KX HQ CP EL', 'NZ YX ZS O I C S CP SC V E', 'RH WI LG EH EI F B NZ KD'],
 32: ['(columns) VB OA WI LT TA KS WF LI O H Q B U S', 'I I YT KV IS KO PQ YX YT', 'MM LU E K DI XU VW RR', 'WV AT BU OR KO EC'],
 33: ['ENAFOFDSI BSBZ ND', 'ZSNEFLAWG AT TRI HI', 'R RFING EHHNEUT ZTOE', 'AE LEHXPOOIE TTKZTP', 'OATUIZTN ERDG', 'YZRTII VCON'],
 34: ['MZ UC TF DD HU DW SO', 'TB XK AH RC CY WB MS', 'MG WM DV CG MS WW ZO', 'WI CM KC VB ZG DA FM IP', 'IC KY MF QR WW SQ NB SK'],
 35: ['13~7 12~13', '12~21 8~21~13', '25~7 12~13', '12~21 8~21~13', '7~7 7 8~13', '7 25 12~13', '12~21 8~21~13'],
 36: ['XS VY MU A D MO', 'RI IT OM DV DA A E', 'HI YX NQ DA PK', 'CL DC YA QO YC LH', 'HH NQ CT QC PW L Y'],
 37: ['fkn gjndv sjpgmg icecuwtduy', 'ducecugt gbggbtdusrffenp cfgx', 'pjcntc p jej fqtt o ucdtus hpb'],
 39: ['UB YM QL QD SI HK LC AP AA', 'ZU OH MY UT US EL DY QE AC', 'CO BQ MT TM NS OI AZ UB UC', 'UM LC PC LP AP KG UD MQ DQ', 'TS LI BA QB OR IH HO'],
 40: ['GU FK UU MY KF RM RE AH KT RV MW PE', 'WM TC KA FN RF VL BP YB PU IY BI TC ER', 'CT AM BL PP AF VD MH NN Z', 'G LD KO HG DQ RN AA XT'],
 41: ['em nr Mc qa Em gl xi md qx dL', 'bu dd ms bm ky os xq', 'eu bb pt rm xi rm yk au uq', 'eg uk es bm zg eu nn n',
      'h dm ge gw ct eg rw bb kb tb gl dT'],
}
