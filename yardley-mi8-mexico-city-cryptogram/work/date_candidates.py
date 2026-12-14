"""Enumerate dates consistent with the date signs  T — V — ⁝ // ⁝ T  (line 7).
Distinct signs = distinct digits.  Writes results/date_candidates.txt
Usage: python -I date_candidates.py <out.txt>"""
import sys, itertools, datetime
out = []
def ok(y, m, d):
    try: datetime.date(y, m, d); return True
    except ValueError: return False
def era(y, m, d):
    dt = datetime.date(y, m, d)
    return 'MI-8 era' if datetime.date(1917, 6, 1) <= dt <= datetime.date(1919, 12, 31) else ''
# H1: hyphens are separators; T, V, ⁝, // are four distinct digits; year = ⁝ // ⁝ T (4 digits, 18xx/19xx)
out.append('H1  hyphens = separators, signs T V ⁝ // = four distinct digits, year = ⁝//⁝T')
for T, V, a, b in itertools.permutations(range(10), 4):
    y = 1000 * a + 100 * b + 10 * a + T
    if not 1900 <= y <= 1931: continue
    for fmt, (m, d) in (('M-D-Y', (T, V)), ('D-M-Y', (V, T))):
        if ok(y, m, d): out.append('  %-6s T=%d V=%d ⁝=%d //=%d  ->  %s  %s' % (fmt, T, V, a, b, datetime.date(y, m, d).isoformat(), era(y, m, d)))
# H2: V = Roman numeral month (V = May), T ⁝ // digits, day-month-year
out.append('H2  V = Roman-numeral month (May), day = T, year = ⁝//⁝T')
for T, a, b in itertools.permutations(range(10), 3):
    y = 1000 * a + 100 * b + 10 * a + T
    if 1900 <= y <= 1931 and ok(y, 5, T):
        out.append('  D-V-Y  T=%d ⁝=%d //=%d  ->  %s  %s' % (T, a, b, datetime.date(y, 5, T).isoformat(), era(y, 5, T)))
# H3: hyphens are a fifth digit sign (Armin's 8-digit idea): T - V - ⁝ // ⁝ T = 8 digits a b c b d e d a
out.append('H3  the two dashes are digits too: 8 digits  T — V — ⁝ // ⁝ T  = DDMMYYYY or MMDDYYYY')
for T, h, V, a, b in itertools.permutations(range(10), 5):
    y = 1000 * a + 100 * b + 10 * a + T
    if not 1900 <= y <= 1931: continue
    p, q = 10 * T + h, 10 * V + h
    for fmt, (m, d) in (('MMDDYYYY', (p, q)), ('DDMMYYYY', (q, p))):
        if ok(y, m, d): out.append('  %-8s T=%d —=%d V=%d ⁝=%d //=%d  ->  %s  %s' % (fmt, T, h, V, a, b, datetime.date(y, m, d).isoformat(), era(y, m, d)))
open(sys.argv[1], 'w').write('\n'.join(out) + '\n')
for h in ('H1', 'H2', 'H3'):
    sec = []; on = False
    for l in out:
        if l.startswith(h): on = True; continue
        if l.startswith('H') and on: break
        if on: sec.append(l)
    print(h, len(sec), 'dates;', sum('MI-8' in l for l in sec), 'in the MI-8 era (Jun 1917 - 1919)')
