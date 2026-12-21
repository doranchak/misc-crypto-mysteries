# Unicode Braille -> letters (Grade 1 English, a-z plus some punctuation)
LET = {'a':1,'b':12,'c':14,'d':145,'e':15,'f':124,'g':1245,'h':125,'i':24,'j':245,'k':13,'l':123,'m':134,'n':1345,'o':135,'p':1234,'q':12345,'r':1235,'s':234,'t':2345,'u':136,'v':1236,'w':2456,'x':1346,'y':13456,'z':1356}
def cell(dots):
    v = 0
    for d in str(dots): v |= 1 << (int(d)-1)
    return chr(0x2800 + v)
B2L = {cell(v): k for k, v in LET.items()}
PUN = {cell(256):'.', cell(2):',', cell(25):':', cell(36):'-', cell(235):'!', cell(236):'?', chr(0x2800):' '}
def dots_of(ch):
    v = ord(ch) - 0x2800
    return ''.join(str(i+1) for i in range(8) if v >> i & 1)
def decode(s):
    return ''.join(B2L.get(c, PUN.get(c, '[%s]' % (dots_of(c) if 0x2800 <= ord(c) < 0x2900 else c))) for c in s)
