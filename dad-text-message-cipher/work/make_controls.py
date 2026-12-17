"""Build controls.txt: 40 random 48-letter English chunks (function-word filter) from
../src/en_corpus_tibia469.txt plus 8 hand-written 'dad-style' boast lines."""
import random, re
src = open("../src/en_corpus_tibia469.txt").read()
words = src.split()
r = random.Random(48)
FW = {'THE','OF','AND','TO','A','IN','IS','IT','THAT','YOU','I','WAS','FOR','ON','ARE','WITH','AS','HE','BE','THIS'}
out = []
while len(out) < 40:
    i = r.randrange(len(words) - 40)
    w = words[i:i + 30]
    if sum(x in FW for x in w) / len(w) < 0.2: continue
    s = re.sub('[^A-Z]', '', ''.join(w))[:48]
    if len(s) == 48: out.append(s)
conv = ["YOUWILLNEVERSOLVETHISBECAUSEIAMFARTOOCLEVERFORYOU",
"IBETYOUCANNOTREADTHISWITHOUTASKINGYOURMUMFORHELPX",
"HAHANICETRYSONBUTYOURDADISSTILLTHESMARTESTONEHERE",
"IFYOUCANREADTHISTHENYOUOWEMEAPINTATTHEPUBONFRIDAY",
"GOODLUCKCRACKINGTHISONEKIDDOYOUWILLNEEDITTRULYYES",
"THISISYOURFATHERSPEAKINGANDIAMSMARTERTHANYOUEVERX",
"WELLDONEYOUSOLVEDITBUTITTOOKYOUFAILURESTOGETHERE",
"STOPLOOKINGATYOURPHONEANDCOMEDOWNFORDINNERRIGHTNO"]
conv = [c[:48] for c in conv if len(c) >= 48]
open('controls.txt', 'w').write('\n'.join(out + conv) + '\n')
print(len(out), len(conv))
