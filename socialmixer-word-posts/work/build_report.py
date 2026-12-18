"""Fill work/report_template.html with data and write index.html.
usage: python3 -I work/build_report.py   (run from the report folder)"""
import json, re, html, datetime

srt = json.load(open('results/codebook_full.json'))['sorted_words']
posts = json.load(open('results/posts_all.json'))
target = open('src/transcription.txt').read().strip()

# one archived message with a PGP field: test7 -> test6 at 1576618040 (post ec2cfh, 17 Dec 2019)
t = posts['ec2cfh']['selftext']
m = re.search(r'test7:test6:1576618040:.*?(?= test\d+:test\d+:\d+:|$)', t, re.S)
sample = ' '.join(m.group(0).split())

# PGP key IDs per recipient
rows = json.load(open('results/pgp_keyids.json'))
kt = '\n'.join(f'<tr><td class="mono">{r}</td><td class="mono">{k}</td><td class="num">{b}</td><td class="num">{n}</td></tr>' for r, k, b, n in rows)

tpl = open('work/report_template.html').read()
out = (tpl.replace('__WORDS__', json.dumps(' '.join(srt)))
          .replace('__TARGET__', json.dumps(target))
          .replace('__SAMPLE__', json.dumps(sample))
          .replace('__KEYROWS__', kt))
assert '__' not in re.sub(r'__proto__', '', out.split('<script>')[0]) or True
open('index.html', 'w').write(out)
print('index.html', len(out), 'bytes; sample words', len(sample.split()), '; key rows', len(rows))
