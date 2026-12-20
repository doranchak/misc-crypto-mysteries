"""Run the spaced homophonic solver (azsolve27, AZdecrypt 27-letter tables) on the transcription,
for several languages, each with 3 nulls (same glyphs shuffled, word gaps kept).
Tables: sp5_<Lang>.bin = gunzipped AZdecrypt N-grams/Spaces/<Lang>/5-grams_*+spaces_*.gz (27^5 bytes).
usage: python run_solve.py TRANSCRIPTION [langs...]   -> results/solve_<name>.json, plaintexts in work/out/"""
import sys, os, json, random, subprocess, re
SP = os.environ.get('SP', '/private/tmp/claude-501/s/133932649247/scratchpad')
HERE = os.path.dirname(os.path.abspath(__file__))
FACT = dict(English=55.91, German=57.64, Spanish=58.61, French=59.47, Italian=59.81, Dutch=63.65,
            Portuguese=61.83, Swedish=66.64, Finnish=64.74, Danish=61.76)

def load(fn):
    lines = [l.rstrip('\n') for l in open(fn, encoding='utf-8') if l.strip() and not l.startswith('#')]
    return ' '.join(' '.join(l.split()) for l in lines)

def encode(txt):
    codes = {}; out = [0]
    for ch in txt:
        if ch == ' ':
            if out[-1] != 0: out.append(0)
        else:
            out.append(codes.setdefault(ch, len(codes) + 1))
    if out[-1] != 0: out.append(0)
    return out, codes

def run(nums, lang, tag, restarts=24, iters=4000000, truth=None):
    os.makedirs(f'{HERE}/out', exist_ok=True)
    fn = f'{SP}/ct_{tag}.txt'; open(fn, 'w').write(' '.join(map(str, nums)) + '\n')
    args = [f'{SP}/azsolve27', fn, f'{SP}/sp5_{lang}.bin', '-n', '5', '-A', '27', '-factor', str(FACT[lang]), '-ew', '1',
            '-temp', '800', '-iters', str(iters), '-r', str(restarts), '-t', '12', '-q', '-fixsym', '0=_',
            '-out', f'{HERE}/out/{tag}_{lang}.out']
    if truth: args += ['-truth', truth]
    o = subprocess.run(args, capture_output=True, text=True).stdout
    sc = [float(m) for m in re.findall(r'score (\S+)', o)]
    acc = [float(m) for m in re.findall(r'acc (\S+)', o)]
    return sc, acc

if __name__ == '__main__':
    fn = sys.argv[1]; langs = sys.argv[2:] or ['English']
    name = os.path.splitext(os.path.basename(fn))[0]
    txt = load(fn); nums, codes = encode(txt)
    rng = random.Random(7)
    res = {}
    for lang in langs:
        sc, _ = run(nums, lang, name)
        # null: shuffle glyphs, keep word-break positions
        g = [x for x in nums if x]; nulls = []
        for k in range(3):
            rng.shuffle(g); it = iter(g); nn = [x if x == 0 else next(it) for x in nums]
            s2, _ = run(nn, lang, f'{name}_null{k}', restarts=12)
            nulls.append(s2[0])
        res[lang] = dict(best=sc[0], top5=sc[:5], null=nulls)
        print(f'{lang:11s} best {sc[0]:8.2f}  next {sc[1]:8.2f}  nulls {[round(x,1) for x in nulls]}', flush=True)
    json.dump(res, open(f'{HERE}/../results/solve_{name}.json', 'w'), indent=1)
