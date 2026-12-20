"""Quick negative checks of 'message' readings of the 454-digit cycle (prints statistics only;
the decoded strings go to results/readings_check.txt).
A1Z26 single digits (1-9 = A-I), two-digit A1Z26 (11-26), two-digit ASCII (both phases),
phone-keypad letters (first letter of each key). Score = index of coincidence and the share of
the 100 most common English words of 3+ letters that occur in the text."""
import sys, collections
M = open(sys.argv[1]).read().strip(); out = open(sys.argv[2], 'w')
COMMON = ('THE AND FOR ARE BUT NOT YOU ALL ANY CAN HER WAS ONE OUR OUT DAY GET HAS HIM HIS HOW MAN NEW NOW OLD '
          'SEE TWO WAY WHO BOY DID ITS LET PUT SAY SHE TOO USE THAT WITH HAVE THIS WILL YOUR FROM THEY KNOW WANT '
          'BEEN GOOD MUCH SOME TIME VERY WHEN COME HERE JUST LIKE LONG MAKE MANY MORE ONLY OVER SUCH TAKE THAN '
          'THEM WELL WERE WHAT HELP LOVE KILL CODE ROOM HOTEL NUMBER').split()
def ic(s):
    c = collections.Counter(s); n = len(s)
    return sum(v * (v - 1) for v in c.values()) / (n * (n - 1)) if n > 1 else 0
def report(name, s):
    hits = [w for w in COMMON if w in s.upper()]
    print(f'{name:28s} len {len(s):4d}  IC {ic(s):.3f}  common words found {len(hits)}: {" ".join(hits)}')
    out.write(f'== {name}\n{s}\n')
report('A1Z26 single digits', ''.join(chr(64 + int(d)) for d in M))
for ph in (0, 1):
    pairs = [M[i:i + 2] for i in range(ph, len(M) - 1, 2)]
    report(f'A1Z26 pairs 11-26 phase {ph}', ''.join(chr(64 + int(p)) for p in pairs if 1 <= int(p) <= 26))
    asc = [int(p) for p in pairs]
    report(f'ASCII pairs phase {ph}', ''.join(chr(a) if 32 <= a < 127 else '.' for a in asc))
    print(f'   ASCII phase {ph}: {sum(65 <= a <= 90 for a in asc)} of {len(asc)} pairs are capital letters')
PH = {'2': 'A', '3': 'D', '4': 'G', '5': 'J', '6': 'M', '7': 'P', '8': 'T', '9': 'W'}
report('phone key first letters', ''.join(PH.get(d, '') for d in M))
