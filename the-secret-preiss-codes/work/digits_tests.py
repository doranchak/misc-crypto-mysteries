import collections, math, random
D='56555555559867483948584777594'+'737747474733'
print(len(D), collections.Counter(D).most_common())
# P(all digits in a 7-of-10 subset) for uniform random digits
print('P(only 3-9 | uniform 0-9) =', (7/10)**len(D))
# longest run
runs=[(k,len(list(g))) for k,g in __import__('itertools').groupby(D)]
print('runs', runs)
# Monte Carlo: longest run >=8 in 41 uniform digits over alphabet of 7
random.seed(1); n=200000; hit=0
for _ in range(n):
    s=[random.randrange(7) for _ in range(41)]
    best=cur=1
    for i in range(1,41):
        cur=cur+1 if s[i]==s[i-1] else 1; best=max(best,cur)
    hit+=best>=8
print('P(run>=8 | random 7-symbol, n=41) ~', hit/n)
# pairs
for off in (0,1):
    print('pairs off',off, [D[i:i+2] for i in range(off,len(D)-1,2)])
print('5-digit groups', [D[i:i+5] for i in range(0,len(D),5)])
print('9-digit groups', [D[i:i+9] for i in range(0,len(D),9)])
# word-length (Pilish) reading: share of words with length<=2 in English running text
cnt=collections.Counter(); 
for line in open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'words60k.txt')):
    w,c=line.split(); cnt[len(w)]+=int(c)
tot=sum(cnt.values()); short=(cnt[1]+cnt[2])/tot
print('share of running words len<=2: %.3f'%short, 'P(none in 41)=%.2e'%((1-short)**41))
print('share len>=10: %.3f'%(sum(v for k,v in cnt.items() if k>=10)/tot))
