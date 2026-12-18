"""Decode every archived SocialMixer field (and the target post) with the rebuilt codebook.
Checks: ASCII-armour CRC-24 of every PGP field, OpenPGP packet headers, byte entropy of the other fields.
Writes results/decoded_fields.json (hex of every field) and prints a summary (no long raw dumps).
usage: python3 -I work/decode_all.py results/main_table_words.json results/posts_all.json src/transcription.txt results/
"""
import sys, json, string, base64, math, collections, re
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from smcode import load_messages, parse_post
from codebook import build, crc24, DEV

def term_table():
    nib = [c for c in DEV if c in 'AEIMQUYcgkosw048']           # 'X=' pairs in DEV order
    words = sorted(['Amoy', 'Ayez', 'bit', 'byte', 'clo', 'Daer', 'diga', 'duns', 'Envy', 'Fein', 'Fri', 'giro', 'HALL', 'heid', 'Hsi', 'Ione'],
                   key=lambda w: (w.lower(), w.swapcase()))
    t = {w: c + '=' for w, c in zip(words, nib)}
    t['June'] = '=='
    return t

def words_to_b64(f, word2pair, term):
    return ''.join(word2pair[w] if w in word2pair else term[w] for w in f)

def entropy(b):
    c = collections.Counter(b); n = len(b)
    return -sum(v / n * math.log2(v / n) for v in c.values())

def pgp_packets(data):
    out = []; i = 0
    while i < len(data):
        h = data[i]
        if not h & 0x80: out.append(('bad header', h)); break
        if h & 0x40:                       # new format
            tag = h & 0x3f; l0 = data[i + 1]
            if l0 < 192: ln, hl = l0, 2
            elif l0 < 224: ln, hl = ((l0 - 192) << 8) + data[i + 2] + 192, 3
            elif l0 == 255: ln, hl = int.from_bytes(data[i + 2:i + 6], 'big'), 6
            else: out.append((h & 0x3f, 'partial', 1 << (l0 & 0x1f))); break
        else:
            tag = (h >> 2) & 15; lt = h & 3
            hl = 1 + [1, 2, 4, 0][lt]
            ln = int.from_bytes(data[i + 1:i + hl], 'big') if lt < 3 else len(data) - i - 1
        body = data[i + hl:i + hl + ln]
        info = dict(tag=tag, len=ln)
        if tag == 1: info.update(version=body[0], keyid=body[1:9].hex().upper(), algo=body[9], mpi_bits=int.from_bytes(body[10:12], 'big'))
        if tag == 18: info.update(version=body[0])
        out.append(info); i += hl + ln
    return out

def main(words_path, posts_path, target_path, outdir):
    srt, pair2word = build(json.load(open(words_path)))
    word2pair = {w: p for p, w in pair2word.items()}
    term = term_table()
    msgs = load_messages(posts_path)
    tgt = parse_post(open(target_path).read())
    for m in tgt: m['post'] = 'TARGET'; m['idx'] = 0
    rec = []; crc_ok = crc_bad = 0; keyids = collections.Counter(); node_keys = collections.defaultdict(set)
    ent = []; armour_lines = collections.Counter(); lens = collections.Counter()
    for m in msgs + tgt:
        for k, f in enumerate(m['fields']):
            if not f: continue
            b64 = words_to_b64(f, word2pair, term)
            data = base64.b64decode(b64, validate=True)
            r = dict(post=m['post'], sender=m['sender'], recipient=m['recipient'], ts=m['ts'], field=k, words=len(f), nbytes=len(data), hex=data.hex())
            if data.startswith(b'-----BEGIN PGP MESSAGE-----'):
                txt = data.decode('ascii')
                lines = txt.split('\n')
                armour_lines[tuple(l for l in lines[:3] if not l.startswith('hQ'))] += 1
                body_lines = []; crc_line = None
                started = False
                for ln in lines[1:]:
                    if ln.startswith('Version:') or ln.startswith('Comment:'): continue
                    if ln == '' and not started: started = True; continue
                    if ln.startswith('='): crc_line = ln; break
                    body_lines.append(ln)
                raw = base64.b64decode(''.join(body_lines))
                good = crc_line is not None and base64.b64decode(crc_line[1:]) == crc24(raw).to_bytes(3, 'big')
                crc_ok += good; crc_bad += not good
                pk = pgp_packets(raw)
                r.update(kind='pgp', crc_ok=good, packets=pk, pgp_bytes=len(raw))
                for p in pk:
                    if p.get('tag') == 1: keyids[p['keyid']] += 1; node_keys[m['recipient']].add(p['keyid'])
            else:
                r.update(kind='binary', entropy=round(entropy(data), 3))
                ent.append((len(data), entropy(data)))
                lens[len(data) % 16] += 1
            rec.append(r)
    json.dump(rec, open(outdir + '/decoded_fields.json', 'w'), indent=0)
    print('fields decoded:', len(rec), ' pgp:', sum(r['kind'] == 'pgp' for r in rec), ' binary:', sum(r['kind'] == 'binary' for r in rec))
    print('armour CRC-24 ok:', crc_ok, 'bad:', crc_bad)
    print('armour header variants:', dict(armour_lines))
    print('packet sequences:', collections.Counter(tuple((p.get('tag'), p.get('version'), p.get('algo'), p.get('mpi_bits')) for p in r['packets']) for r in rec if r['kind'] == 'pgp'))
    print('PKESK key IDs:', dict(keyids))
    print('recipient node -> key IDs:', {k: sorted(v) for k, v in sorted(node_keys.items())})
    print('binary fields: len%16 counts', dict(lens), ' mean entropy/len:', [(l, round(e, 2)) for l, e in sorted(set((l, round(e, 2)) for l, e in ent))][:12])
    agg = collections.OrderedDict()
    for r in sorted((r for r in rec if r['kind'] == 'pgp'), key=lambda r: (int(r['recipient'][4:]), r['ts'])):
        for p in r['packets']:
            if p.get('tag') == 1:
                a = agg.setdefault((r['recipient'], p['keyid']), [set(), 0]); a[0].add(p['mpi_bits']); a[1] += 1
    json.dump([[rc, k, str(min(s)) if len(s) == 1 else f'{min(s)}–{max(s)}', n] for (rc, k), (s, n) in sorted(agg.items(), key=lambda kv: (int(kv[0][0][4:]), kv[0][1]))],
              open(outdir + '/pgp_keyids.json', 'w'), indent=0)
    t = [r for r in rec if r['post'] == 'TARGET']
    for r in t: print('TARGET field', r['field'], r['words'], 'words ->', r['nbytes'], 'bytes', r['kind'], r.get('entropy'), 'first 16 bytes', r['hex'][:32])

if __name__ == '__main__':
    main(*sys.argv[1:5])
