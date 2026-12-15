"""Extract the as-written (abbreviated) plaintexts of the 3,118 deciphered notices -> data/figaro_plain.txt.
[..] expansions and <s>null</s> letters are dropped; <u>err</u> kept; a second file keeps expansions."""
import json, re, html
N = json.load(open('data/notices.json'))
a = open('data/figaro_plain_written.txt', 'w'); b = open('data/figaro_plain_expanded.txt', 'w')
for n in N:
    if n['unsolved'] or not n['plain']: continue
    t = html.unescape(n['plain']).replace('\n', ' ')
    t = re.sub(r'<i>.*?</i>', ' ', t)
    w = re.sub(r'<s>.*?</s>', '', t); w = re.sub(r'\[[^\]]*\]', '', w); w = re.sub(r'<[^>]+>', '', w); w = re.sub(r'\?[^?]*\?', ' ', w)
    e = re.sub(r'<s>.*?</s>', '', t); e = re.sub(r'[\[\]]', '', e); e = re.sub(r'<[^>]+>', '', e); e = re.sub(r'\?[^?]*\?', ' ', e)
    a.write(re.sub(r'\s+', ' ', w).strip() + '\n'); b.write(re.sub(r'\s+', ' ', e).strip() + '\n')
