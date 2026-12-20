# Parse the zip payload text: hex numbers and Morse digit groups -> numbers -> numeral-letter readings
import sys, re
t = open(sys.argv[1], encoding='utf-8').read()
MORSE = {'—————': '0', '·————': '1', '··———': '2', '···——': '3', '····—': '4', '·····': '5', '—····': '6', '——···': '7', '———··': '8', '————·': '9'}
toks = re.findall(r'[0-9A-F]+|[·—]+(?::[·—]+)*', t)
assert ''.join(toks) == t, 'unparsed chars'
nums = []
for tk in toks:
    if tk[0] in '·—':
        digs = tk.split(':')
        nums.append(('M', int(''.join(MORSE[d] for d in digs)), tk))
    else:
        nums.append(('H', int(tk, 16), tk))
print(len(toks), 'tokens')
print(' '.join(f'{k}{v}' for k, v, _ in nums))
greek = {1:'α',2:'β',3:'γ',4:'δ',5:'ε',6:'ϛ',7:'ζ',8:'η',9:'θ',10:'ι',20:'κ',30:'λ',40:'μ',50:'ν',60:'ξ',70:'ο',80:'π',90:'ϙ',100:'ρ',200:'σ',300:'τ',400:'υ',500:'φ',600:'χ',700:'ψ',800:'ω',900:'ϡ'}
cyr = {1:'а',2:'в',3:'г',4:'д',5:'е',6:'ѕ',7:'з',8:'и',9:'ѳ',10:'і',20:'к',30:'л',40:'м',50:'н',60:'ѯ',70:'о',80:'п',90:'ч',100:'р',200:'с',300:'т',400:'у',500:'ф',600:'х',700:'ѱ',800:'ѿ',900:'ц'}
heb = {1:'א',2:'ב',3:'ג',4:'ד',5:'ה',6:'ו',7:'ז',8:'ח',9:'ט',10:'י',20:'כ',30:'ל',40:'מ',50:'נ',60:'ס',70:'ע',80:'פ',90:'צ',100:'ק',200:'ר',300:'ש',400:'ת'}
for nm, tab in (('greek', greek), ('cyrillic', cyr), ('hebrew', heb)):
    print(nm, ''.join(tab.get(v, f'[{v}]') for k, v, _ in nums))
