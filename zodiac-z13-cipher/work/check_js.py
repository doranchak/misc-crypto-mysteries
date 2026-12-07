"""Check that the JavaScript engine embedded in report_template.html agrees with z13lib.py.
usage: python check_js.py   (needs node)  -- called by build_report.py"""
import os, sys, json, random, subprocess, re
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import z13lib as z


def check(D, extra=()):
    tpl = open(os.path.join(HERE, 'report_template.html'), encoding='utf-8').read()
    eng = tpl[tpl.index('// ---------------------------------------------------------------- engine'):tpl.index('// ---------------------------------------------------------------- formatting')]
    rnd = random.Random(13)
    tests = list(extra) + [''.join(rnd.choice('ETAOINSHRDLUCMWFGYPBVKJXQZ'[:rnd.randint(5, 26)]) for _ in range(13)) for _ in range(3000)]
    js = 'const D=' + json.dumps({'model': D['model'], 'keys': {'hz': D['keys']['hz']}}) + ';\n' + eng + '\nconst T=' + json.dumps(tests) + \
         ';\nconsole.log(JSON.stringify(T.map(p=>{const c=classify(p),s=score(p);return [c.tier,c.es,c.eh,s.Ls,s.Lh];})));'
    out = json.loads(subprocess.run(['node', '-e', js], capture_output=True, text=True, check=True).stdout)
    bad = 0
    for p, (t, es, eh, ls, lh) in zip(tests, out):
        c, s = z.classify(p), z.score(p)
        ok = c['tier'] == t and c['err_simple'] == es and c['err_hom'] == eh and \
            abs(s['L_simple'] - ls) <= 1e-12 + 1e-9 * abs(ls) and abs(s['L_hom'] - lh) <= 1e-15 + 1e-9 * abs(lh)
        bad += not ok
    tiers = {}
    for o in out:
        tiers[o[0]] = tiers.get(o[0], 0) + 1
    print(f'JS/Python engine check: {len(tests)} strings, {bad} disagreements, tiers {tiers}')
    return bad == 0


if __name__ == '__main__':
    D = json.load(open(os.path.join(os.path.dirname(HERE), 'data', 'z13_results.json')))
    sys.exit(0 if check(D) else 1)
