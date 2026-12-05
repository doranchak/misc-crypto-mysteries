import sys;sys.path.insert(0,'.')
import lm
ct=''.join(c for c in open('ct.txt').read() if c.isalpha())
def chao_dec(ct,left,right):
    left=list(left);right=list(right);out=[]
    for c in ct:
        i=left.index(c); p=right[i]; out.append(p)
        # permute left (ciphertext alphabet): rotate so c at zenith, then move pos 1 to pos 13
        left=left[i:]+left[:i]; x=left.pop(1); left.insert(13,x)
        j=right.index(p); right=right[j:]+right[:j]; right=right[1:]+right[:1]; x=right.pop(2); right.insert(13,x)
    return ''.join(out)
def chao_enc(pt,left,right):
    left=list(left);right=list(right);out=[]
    for p in pt:
        i=right.index(p); c=left[i]; out.append(c)
        left=left[i:]+left[:i]; x=left.pop(1); left.insert(13,x)
        right=right[i:]+right[:i]; right=right[1:]+right[:1]; x=right.pop(2); right.insert(13,x)
    return ''.join(out)
L='HXUCZVAMDSLKPEFJRIGTWOBNYQ'; R='PTLNBQDEOYSFAVZKGJRIHWXUMC'
test=chao_enc('WELLDONEISBETTERTHANWELLSAID',L,R); print(test, test=='OAHQHCNYNXTSZJRRHJBYHQKSOUJY')
print('roundtrip', chao_dec(test,L,R))
for l,r,name in [(L,R,'byrne'),(R,L,'swapped')]:
    d=chao_dec(ct,l,r); print(name, round(lm.score(d)/(len(d)-3),3))
# Gronsfeld with pi / e digits
pi='31415926535897932384626433832795028841971693993751058209749445923078164062862089986280348253421170679821480865132823066470938446095505822317253594081284811174502841027019385211055596446229489549303819644288109756659334461284756482337867831652712019091456485669234603486104543266482133936072602491412737245870066063155881748815209209628292540917153643678925903600113305305488204665213841469519415116094330572703657595919530921861173819326117931051185480744623799627495673518857527248912279381830119491'
e='27182818284590452353602874713526624977572470936999595749669676277240766303535475945713821785251664274274663919320030599218174135966290435729003342952605956307381323286279434907632338298807531952510190115738341879307021540891499348841675092447614606680822648001684774118537423454424371075390777449920695517027618386062613313845830007520449338265602976067371132007093287091274437470472306969772093101416928368190255151086574637721112523897844250569536967707854499699679468644549059879316368892300987931'
import numpy as np
C=np.array([ord(c)-65 for c in ct])
for name,dig in [('pi',pi),('e',e)]:
    best=-99
    for off in range(0,len(dig)-123):
        K=np.array([int(x) for x in dig[off:off+123]])
        for P in ((C-K)%26,(C+K)%26):
            best=max(best,lm.score_arr(P)/(120))
    print(name,'best',round(best,3))
