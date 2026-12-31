"""Collect the medallion catalogue, best hole transcriptions, decodes and TEC-IT diffs into
results/medallions.json and transcription.txt.  Run: python3.11 -I work/build_data.py"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from dotcode_decode import decode_grid
from tec_parse import parse
G = lambda f: json.load(open(os.path.join(HERE, 'grids', f)))
M = [
 dict(id='blarney', name='Blarney Castle', place='Blarney Castle, Co. Cork, Ireland (top of the keep, embrasure stone)', lat=51.9291, lon=-8.5709,
      first='2019-07-05', finder='u/Keanulaszlo', report='https://www.reddit.com/r/Whatisthis/comments/c9jfpn/found_a_medal_at_the_top_of_the_blarney_castle_in/',
      photo='images/web/blarney.jpg', photo_src='Reddit i.redd.it/aqvf47sm3j831.jpg (u/Keanulaszlo)', grid='blarney_leaflocker.json',
      grid_src='Leaflocker sheet, checked against my own read of the full-resolution photo', prior='u/Another_Boston_Dan 2021-12-24; u/99Tinpot 2022-01-02'),
 dict(id='brasenose', name='Brasenose College', place='Brasenose College, Oxford, England (glued to an outside wall; staff removed it)', lat=51.7533, lon=-1.2545,
      first='2019-07', finder='Leaflocker blog author', report='https://leaflocker.blogspot.com/2020/04/the-search-for-sury.html',
      photo='images/web/brasenose.jpg', photo_src='kevinsegura1991 composite (r/codes roi6kr), from the Leaflocker photo', grid='brasenose_leaflocker.json', grid_src='Leaflocker sheet', prior='u/99Tinpot 2022-01-02'),
 dict(id='balloch', name='Balloch Park', place='Balloch Park, Loch Lomond, Scotland (on a carved "fairy house" tree stump)', lat=56.0050, lon=-4.5800,
      first='2019-08-15', finder='u/weston70', report='https://www.reddit.com/r/Whatisthis/comments/c9jfpn/found_a_medal_at_the_top_of_the_blarney_castle_in/exbf2ck/',
      photo='images/web/balloch.jpg', photo_src='u/weston70 via kevinsegura1991 composite (imgur 4fYdEtB now deleted)', grid='balloch_leaflocker.json', grid_src='Leaflocker sheet', prior='u/Another_Boston_Dan 2021-12-24; u/99Tinpot'),
 dict(id='bolton', name='Bolton Abbey', place='Bolton Abbey priory ruins, North Yorkshire, England', lat=53.9840, lon=-1.8880,
      first='2019-09-08', finder='u/EbynWrath', report='https://www.reddit.com/r/Whatisthis/comments/c9jfpn/found_a_medal_at_the_top_of_the_blarney_castle_in/ezk8o9h/',
      photo='images/web/bolton.jpg', photo_src='imgur acBgGVJ (u/EbynWrath)', grid='bolton_leaflocker.json', grid_src='Leaflocker sheet', prior='u/99Tinpot 2022-01-02'),
 dict(id='caerphilly', name='Caerphilly Castle', place='Caerphilly Castle, Wales (stepped embrasure, top of the inner gatehouse)', lat=51.5761, lon=-3.2200,
      first='2019-09-09', finder='u/asdf-guy', report='https://www.reddit.com/r/codes/comments/d2xdie/crossposting_to_see_if_we_crack_code_on_these/',
      photo='images/web/caerphilly.jpg', photo_src='imgur LLxvaZf (u/asdf-guy)', grid='caerphilly_merged.json', grid_src='Leaflocker sheet + 2 holes it missed, row 6 cols 12 and 14, both visible in the photo', prior='u/Another_Boston_Dan 2021-12-24; u/99Tinpot'),
 dict(id='bootham', name='Bootham Bar, York', place='York city walls next to Bootham Bar, England', lat=53.9620, lon=-1.0845,
      first='2019-09-15', finder='u/TombatWombat', report='https://www.reddit.com/r/Whatisthis/comments/c9jfpn/found_a_medal_at_the_top_of_the_blarney_castle_in/f0dp1hp/',
      photo='images/web/bootham.jpg', photo_src='imgur gxBu0RR (u/TombatWombat); again photographed 2024-12-23 by Chris Bond (Mastodon)', grid='bootham_leaflocker.json', grid_src='Leaflocker sheet', prior='u/99Tinpot 2022-01-02'),
 dict(id='avoncliff', name='Avoncliff Aqueduct', place='Avoncliff Aqueduct, West Wiltshire, England', lat=51.3393, lon=-2.2808,
      first='2021-03-25', finder='Hugh Williamson (@HughWilliamson)', report='https://twitter.com/HughWilliamson/status/1375172426145918976',
      photo='images/web/avoncliff.jpg', photo_src='tweet photo, copied into u/Another_Boston_Dan\'s sheet', grid='avoncliff_dan_redraw.json', grid_src='u/Another_Boston_Dan\'s dot redraw (1 hole under glare missing)', prior='NEW (Cognex could not read it in 2022)'),
 dict(id='london', name='Westminster Bridge, London', place='Westminster Bridge, London, England (on the granite parapet)', lat=51.5008, lon=-0.1218,
      first='2021-09', finder='"shadowsteve" blog; u/kevinsegura1991 (r/puzzles, 2021-12-21)', report='https://www.reddit.com/r/puzzles/comments/rl3e39/i_saw_this_strange_locket_on_bridge_in_london/',
      photo='images/web/london.jpg', photo_src='Reddit i.redd.it/yi3nocmzzs681.jpg (u/kevinsegura1991), rotated upright', grid='london_photo.json', grid_src='my read of the full-resolution photo (the medallion itself lacks one hole)', prior='EZice (deleted account) 2021-12-21; u/Another_Boston_Dan'),
 dict(id='plymouth', name='Plymouth Hoe', place='The Belvedere, Plymouth Hoe, Devon, England', lat=50.3650, lon=-4.1420,
      first='2023-02-12', finder='u/Dan-in-a-VW-Van; u/iammoorboy (photo 2023-08-05)', report='https://www.reddit.com/r/puzzles/comments/rl3e39/i_saw_this_strange_locket_on_bridge_in_london/juw1opx/',
      photo='images/web/plymouth.jpg', photo_src='imgur 6ntVCha / MoGSAum (u/iammoorboy)', grid='plymouth_photo.json', grid_src='my read of the photo (all 66 holes, clean decode)', prior='NEW'),
 dict(id='bath', name='Queen Square, Bath', place='Base of the obelisk, Queen Square, Bath, England', lat=51.3832, lon=-2.3647,
      first='2024-09-06', finder='u/probablyborednh; u/Poo-Tee-Weet5 (photo 2025-04-17)', report='https://www.reddit.com/r/puzzles/comments/rl3e39/i_saw_this_strange_locket_on_bridge_in_london/mnlb4i1/',
      photo='images/web/bath.jpg', photo_src='imgur UuMJaeT / cnHocRx (u/Poo-Tee-Weet5)', grid='bath_photo_manual.json', grid_src='my hand-marked read of the photo (82 holes, clean decode)', prior='NEW'),
]
TEXT = dict(blarney='92y4ru99', brasenose='5ru51u68', balloch='014r3ru3', bolton='8u3s3y11', caerphilly='62s47y74', bootham='6rs527r5',
            avoncliff='8ry37u83', london='43sy84sy', plymouth='59u84102', bath='4y49u134')
lines = ['SOLUS IPSE NON / SURY medallions: hole transcriptions and DotCode decodes',
         'Grid rows top to bottom with the medallion upright (SOLUS IPSE NON at the top).',
         '# = drilled hole, . = empty dot position, blank = not a dot position (DotCode checkerboard).',
         'Reference = the TEC-IT generator symbol for the decoded text (identical to dotcode.js encode()).', '']
for m in M:
    g = G(m['grid']); r = decode_grid(g); ref = parse(os.path.join(HERE, 'tecit', 'tec_%s.png' % TEXT[m['id']]))
    assert r['text'] == TEXT[m['id']], (m['id'], r['text'])
    missing = [[i, j] for i in range(len(ref)) for j in range(len(ref[0])) if ref[i][j] and not g[i][j]]
    extra = [[i, j] for i in range(len(ref)) for j in range(len(ref[0])) if g[i][j] and not ref[i][j]]
    m.update(text=TEXT[m['id']], H=len(g), W=len(g[0]), holes=sum(map(sum, g)), ref_holes=sum(map(sum, ref)), mask=r['mask'],
             data=r['data'], status=r['status'], missing=missing, extra=extra, gridcells=g)
    lines.append('=' * 72)
    lines.append('%s  ->  %s' % (m['name'], m['text']))
    lines.append('place: %s | first reported: %s by %s' % (m['place'], m['first'], m['finder']))
    lines.append('photo: %s | grid: %s' % (m['photo_src'], m['grid_src']))
    lines.append('symbol %dx%d, mask %d, holes %d (reference %d), RS: %s' % (m['W'], m['H'], m['mask'], m['holes'], m['ref_holes'], m['status']))
    lines.append('data codewords: %s' % m['data'])
    if missing: lines.append('holes in the reference but not in this transcription (row,col): %s' % missing)
    if extra: lines.append('extra holes: %s' % extra)
    for row_i, row in enumerate(g):
        lines.append('  ' + ''.join('#' if v else ('.' if (row_i + j) % 2 == 0 else ' ') for j, v in enumerate(row)))
    lines.append('')
open(os.path.join(ROOT, 'transcription.txt'), 'w').write('\n'.join(lines))
json.dump(M, open(os.path.join(ROOT, 'results', 'medallions.json'), 'w'), indent=1)
print('\n'.join(l for l in lines if '->' in l or 'RS:' in l))
