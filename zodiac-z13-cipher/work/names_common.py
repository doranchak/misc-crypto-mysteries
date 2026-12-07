"""Name helpers shared by namegen.py and build_report.py: nickname map, name parsing, spelling variants."""
import re

NICK = {
    'ROBERT': 'BOB BOBBY ROB BOBBIE ROBBIE BERT', 'WILLIAM': 'BILL BILLY WILL WILLIE WILLY', 'JAMES': 'JIM JIMMY JIMMIE JAMIE',
    'JOHN': 'JACK JOHNNY JOHNNIE', 'RICHARD': 'DICK RICK RICKY RICH RICHIE DICKIE', 'CHARLES': 'CHARLIE CHUCK CHAS CHARLEY',
    'THOMAS': 'TOM TOMMY TOMMIE', 'JOSEPH': 'JOE JOEY', 'EDWARD': 'ED EDDIE TED TEDDY NED', 'DONALD': 'DON DONNIE DONNY',
    'RONALD': 'RON RONNIE RONNY', 'GEORGE': 'GEORGIE', 'KENNETH': 'KEN KENNY', 'STEPHEN': 'STEVE STEVIE', 'STEVEN': 'STEVE STEVIE',
    'MICHAEL': 'MIKE MICKEY MICK', 'DAVID': 'DAVE DAVY', 'DANIEL': 'DAN DANNY', 'LAWRENCE': 'LARRY', 'LAURENCE': 'LARRY',
    'GERALD': 'GERRY JERRY', 'JEROME': 'JERRY', 'RAYMOND': 'RAY', 'FRANCIS': 'FRANK', 'FRANKLIN': 'FRANK',
    'FREDERICK': 'FRED FREDDIE FREDDY', 'HAROLD': 'HAL HARRY', 'HENRY': 'HANK HARRY', 'LEONARD': 'LEN LENNY LEO',
    'LEROY': 'ROY', 'EUGENE': 'GENE', 'ALBERT': 'AL BERT', 'ALFRED': 'AL ALF FRED FREDDIE', 'ALEXANDER': 'ALEX AL SANDY',
    'ANTHONY': 'TONY', 'ARTHUR': 'ART ARTIE', 'BENJAMIN': 'BEN BENNY', 'DOUGLAS': 'DOUG', 'GREGORY': 'GREG',
    'JEFFREY': 'JEFF', 'MATTHEW': 'MATT', 'NICHOLAS': 'NICK', 'PATRICK': 'PAT PADDY', 'PETER': 'PETE', 'PHILIP': 'PHIL',
    'PHILLIP': 'PHIL', 'SAMUEL': 'SAM SAMMY', 'TIMOTHY': 'TIM TIMMY', 'VINCENT': 'VINCE VINNY', 'WALTER': 'WALT WALLY',
    'EDWIN': 'ED', 'EDMUND': 'ED NED', 'CLIFFORD': 'CLIFF', 'NATHANIEL': 'NAT NATE', 'THEODORE': 'TED TEDDY THEO',
    'STANLEY': 'STAN', 'BERNARD': 'BERNIE', 'HERBERT': 'HERB BERT', 'HOWARD': 'HOWIE', 'LOUIS': 'LOU LOUIE', 'LEWIS': 'LOU',
    'MELVIN': 'MEL', 'NORMAN': 'NORM', 'RANDOLPH': 'RANDY', 'RANDALL': 'RANDY', 'RUSSELL': 'RUSS', 'SIDNEY': 'SID',
    'TERRENCE': 'TERRY', 'TERRANCE': 'TERRY', 'WESLEY': 'WES', 'ZACHARY': 'ZACK', 'ABRAHAM': 'ABE', 'BRADLEY': 'BRAD',
    'CHRISTOPHER': 'CHRIS', 'CLARENCE': 'CLARE', 'DENNIS': 'DENNY', 'EARL': 'EARLY', 'ERNEST': 'ERNIE', 'GILBERT': 'GIL',
    'KATHERINE': 'KATE KATHY KATIE KAY', 'CATHERINE': 'CATHY KATE KAY', 'KATHLEEN': 'KATHY KATE KAY', 'MARGARET': 'PEG PEGGY MAGGIE MARGE MEG',
    'ELIZABETH': 'BETTY BETH LIZ LIZZIE BETSY BESS ELIZA', 'PATRICIA': 'PAT PATTY TRISH', 'SUSAN': 'SUE SUSIE',
    'DOROTHY': 'DOT DOTTIE DOLLY', 'BARBARA': 'BARB BABS', 'DEBORAH': 'DEBBIE DEB', 'JUDITH': 'JUDY', 'VIRGINIA': 'GINNY GINGER',
    'MARY': 'MOLLY POLLY MAMIE', 'HELEN': 'NELL NELLIE', 'ELEANOR': 'ELLIE NELL', 'FRANCES': 'FRAN FRANNIE', 'SANDRA': 'SANDY',
    'CYNTHIA': 'CINDY', 'PAMELA': 'PAM', 'THERESA': 'TERRY TESS', 'VICTORIA': 'VICKY', 'JACQUELINE': 'JACKIE',
    'CHRISTINE': 'CHRIS', 'JOSEPHINE': 'JO JOSIE', 'ROBERTA': 'BOBBIE', 'CAROLINE': 'CARRIE', 'REBECCA': 'BECKY',
}
NICK = {k: v.split() for k, v in NICK.items()}
TITLES = {'DR', 'REV', 'MRS', 'MISS', 'MR', 'CAPT', 'COL', 'MAJ', 'LT', 'SGT', 'FR', 'PROF', 'MS'}
SUFFIXES = {'JR', 'SR', 'II', 'III', 'IV'}
PARTICLES = {'MC', 'MAC', 'VAN', 'VON', 'DE', 'DI', 'DA', 'LA', 'LE', 'DEL', 'DELLA', 'ST', 'O', 'DU', 'VANDER', 'TEN', 'TER'}
ORGWORDS = re.compile(r'\d|\b(CLUB|ARC|INC|ASSN|ASSOC|SCHOOL|HS|CORPS|SQDN|STAFF|RADIO|SOCIETY|GROUP|DEPT|UNIV|COLLEGE|NAVY|ARMY|USAF|USN|MARS|COMM|DET|AMATEUR|HQTRS|REC|CIVIL|DEFENSE|STATION|LAB|LABS|CO|CORP|COUNTY|CITY|STATE|ASSOCIATION|NETWORK|NET|SERVICE|EMERGENCY|SECTION|POST|BN|TROOP|UNIT|CENTER)\b')


def L(s):
    return re.sub('[^A-Z]', '', s.upper())


def parse_person(name):
    """Split 'DR ROBERT E MC KELLEY JR' -> (title, first, middles[], last, suffix)."""
    t = re.sub(r'[^A-Z\' -]', ' ', name.upper().replace('.', ' ')).split()
    t = [w.replace("'", '') for w in t if w.replace("'", '')]
    title = suffix = None
    if len(t) > 2 and t[0] in TITLES:
        title = t.pop(0)
    if len(t) > 2 and t[-1] in SUFFIXES:
        suffix = t.pop()
    if not t:
        return None
    if len(t) == 1:
        return (title, None, [], t[0], suffix)
    first = t[0]
    rest = t[1:]
    # last name = trailing tokens, absorbing particles (MC BLAIN, VAN CLEAVE, DE LA ROSA)
    j = len(rest) - 1
    while j > 0 and rest[j - 1] in PARTICLES:
        j -= 1
    last = ' '.join(rest[j:])
    middles = rest[:j]
    return (title, first, middles, last, suffix)


def variants(name):
    """All spelled forms of one person's name that we test (display strings)."""
    p = parse_person(name)
    out = {name.upper().replace('.', '')}
    if not p:
        return out
    title, first, mids, last, suffix = p
    if first is None:
        out.add(last)
        return out
    firsts = [first] + NICK.get(first, [])
    mi = ' '.join(m[0] for m in mids)
    mfull = ' '.join(mids)
    for f in firsts:
        out.add(f'{f} {last}')
        if mids:
            out.add(f'{f} {mfull} {last}')
            out.add(f'{f} {mi} {last}')
        if suffix:
            out.add(f'{f} {last} {suffix}')
            if mids:
                out.add(f'{f} {mi} {last} {suffix}')
        out.add(f'{last} {f}')
        out.add(f'MR {f} {last}')
    if mids:
        out.add(f'{last} {first} {mi}')
        out.add(f'{first[0]} {mfull} {last}')          # F LEE BAILEY
        out.add(f'{mids[0]} {last}')                    # goes by middle name
        out.add(f'{first} {mids[0]}')                   # ARTHUR LEIGH
        out.add(f'{first[0]} {mi} {last}')
    if title:
        out.add(f'{title} {first} {last}')
        out.add(f'{title} {last}')
    out.add(f'MR {last}')
    out.add(last)
    return {re.sub(' +', ' ', v).strip() for v in out}




# Suspects named in Wikipedia's "Zodiac Killer" article (Nov 2023 dump): (display name, spellings, status)
SUSPECT_GROUPS = [
    ('Arthur Leigh Allen', ['Arthur Leigh Allen'], ''),
    ('Gary Francis Poste', ['Gary Francis Poste'], ''),
    ('Paul Doerr', ['Paul Doerr'], ''),
    ('Joseph "Giuseppe" Bevilacqua', ['Joseph Bevilacqua', 'Giuseppe Bevilacqua'], ''),
    ('Richard Gaikowski', ['Richard Gaikowski'], ''),
    ('George Hill Hodel', ['George Hill Hodel', 'George Hodel'], ''),
    ('Lawrence Kaye (later Kane)', ['Lawrence Kaye', 'Lawrence Kane'], ''),
    ('Richard (Rick) Marshall', ['Richard Marshall', 'Rick Marshall'], ''),
    ('Louis Joseph Myers', ['Louis Joseph Myers'], ''),
    ('Robert Ivan Nichols (alias Joseph Newton Chandler III)', ['Robert Ivan Nichols', 'Joseph Newton Chandler III'], ''),
    ('Ross Sullivan', ['Ross Sullivan'], ''),
    ('Jack Tarrance', ['Jack Tarrance'], ''),
    ('"George Russell Tucker" (pseudonym)', ['George Russell Tucker'], ''),
    ('Earl Van Best Jr', ['Earl Van Best Jr'], ''),
    ('Ted Bundy', ['Ted Bundy', 'Theodore Robert Bundy'], 'cleared'),
    ('Edward Edwards', ['Edward Edwards'], 'cleared'),
    ('Ted Kaczynski', ['Ted Kaczynski', 'Theodore John Kaczynski'], 'cleared'),
    ('Charles Manson', ['Charles Manson', 'Charles Milles Manson'], 'cleared'),
]
# people tied to the suspect theories (accusers, authors, researchers, a victim): tested with the case names only
OTHER_PEOPLE = ['Donald Cheney', 'Don Cheney', 'Gary Stewart', 'Dennis Kaufman', 'Lyndon Lafferty', 'Robert Tarbox', 'Dale Julin',
                'Jarrett Kobek', 'Francesco Amicone', 'Steve Hodel', 'Susan Mustafa', 'Elizabeth Short']
SUSPECTS = [n for _, names, _ in SUSPECT_GROUPS for n in names] + OTHER_PEOPLE
