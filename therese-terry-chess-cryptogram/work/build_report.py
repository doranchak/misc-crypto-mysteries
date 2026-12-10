# Build ../index.html from report_template.html + results/*.json + the facts/sources fragments.
import os, json, statistics
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
R = lambda p: ROOT + 'results/' + p

tpl = open(ROOT + 'work/report_template.html', encoding='utf-8').read()
trans = json.load(open(R('transcription.json'), encoding='utf-8'))
mapd = json.load(open(R('map_data.json')))
rot = json.load(open(R('rot_scan_island.json')))
null = json.load(open(R('country_null.json')))

rotd = {'median': statistics.median(r[2] for r in rot), 'data': [[r[0], r[1], round(r[2], 4)] for r in rot]}
names = [o[1] for o in null]
irl = null[names.index('Ireland')]
nul = {'n': len(null), 'rank': names.index('Ireland') + 1, 'irl': irl[0],
       'median': statistics.median(o[0] for o in null),
       'top': [[o[0], o[1]] for o in null[:5]]}

def frag(name):
    p = R(name)
    return open(p, encoding='utf-8').read() if os.path.exists(p) else '<p class="muted">(pending)</p>'

dump = lambda o: json.dumps(o, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
out = (tpl.replace('/*TRANSCRIPTION*/null', dump(trans))
          .replace('/*MAPDATA*/null', dump(mapd))
          .replace('/*ROTSCAN*/null', dump(rotd))
          .replace('/*NULLSTATS*/null', dump(nul))
          .replace('<!--FACTS-->', frag('facts.html'))
          .replace('<!--SOURCES-->', frag('sources.html')))
for tag in ('/*TRANSCRIPTION*/', '/*MAPDATA*/', '/*ROTSCAN*/', '/*NULLSTATS*/', '<!--FACTS-->', '<!--SOURCES-->'):
    assert tag not in out, tag
open(ROOT + 'index.html', 'w', encoding='utf-8').write(out)
print('wrote index.html', len(out), 'bytes; Ireland rank', nul['rank'], 'of', nul['n'])
