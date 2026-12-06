# Rev-11 Trifid settings sweep: keys x 27-symbol alphabets x coordinate orders x periods, scored against the published Trifid plaintext.
# usage: python3 work/rev11_trifid_sweep.py   -> best: unkeyed a-z., coordinate permutation (0,2,1), period 462, 462/462
ct = "cubeuvridxjledluvebmdjxcdtedmxggarcvtwmgbdgbps.ntdzedrsogshtbxbsjkajesgtagbgbsaehcu.mkuhmreyfhxbfktudmcyarbipgobestsechhabmacvpmiexgzggahgwcbmdvldeacbigyiteotgiptkgt.ahueqpjxitqnr.ijuycmqvdfzfzjtgmnskp.tpxrpgqxaskurhkkpzvo.nmoegsbuee.jmizzsh.vwrubbhbquadrtqkjtxhtb.tikle.npwqtudspzdtxcpolaxomcntxhfdogfeomkjptgowzfpsndtihaleqrlxwsapncaqxgckzsefhetjzijn.caxenftprnmjekingqcknwmqfadfhttjfmqqofawugbejjuehghnvcanwqcvqfatnpzacavqpqtwtffsjcmyedqbupwjsepzfzfloudpoctdp"
def keyed(key, base):
    out = []
    for c in key.lower() + base:
        if c in base and c not in out: out.append(c)
    return ''.join(out)
def trifid_dec(text, alpha, period):
    pos = {c: (i // 9, (i // 3) % 3, i % 3) for i, c in enumerate(alpha)}
    out = []
    for s in range(0, len(text), period):
        blk = text[s:s+period]; n = len(blk)
        digits = [d for c in blk for d in pos[c]]
        L, R, C = digits[:n], digits[n:2*n], digits[2*n:]
        out += [alpha[9*L[i] + 3*R[i] + C[i]] for i in range(n)]
    return ''.join(out)
target = "iwasthereinmyvisions"
bases = ['abcdefghijklmnopqrstuvwxyz.', '.abcdefghijklmnopqrstuvwxyz', 'abcdefghijklmnopqrstuvwxyz+', 'abcdefghijklmnopqrstuvwxyz#']
hits = []
for key in ['', 'zombies', 'zombie', 'primis', 'revelations', 'apothicon', 'trifid', 'pablo', 'staves', 'keepers', 'monty']:
    for base in bases:
        alpha = keyed(key, base)
        for period in list(range(1, 40)) + [len(ct)]:
            if any(c not in alpha for c in ct): continue
            p = trifid_dec(ct, alpha, period)
            if p.startswith(target[:8]): hits.append((key, base, period, p[:80]))
for h in hits: print(h)
print(len(hits), 'hits')
pt = "iwasthereinmyvisions.itseemssoreal.iampablo.aswewerepreparingforbattlethefourcalledprimusraisedtheirstavesinunisonreleasingagreatenergythatsurroundedourwholearmy.wefoundasuddensurgeofstrengthandconfidenceforthebattleahead.imagesflashedbeforemyeyes.futureorpasticouldnottell.isawmanystrangeworldspassbeforemewithshadowycreaturesdevouringallthatlaybeforethem.inthefinalimageisawallhumanityconsumed.tothisdayifeelthatsomethinglingersinmybeingplacedtherebythestaves."
print(len(ct), len(pt), ct.count('.'), pt.count('.'))
import itertools
hits=[]
for key in ['', 'zombies', 'primis', 'revelations', 'pablo', 'staves']:
  for base in bases[:2]:
    alpha = keyed(key, base)
    for perm in itertools.permutations(range(3)):
      def coords(i): c=(i//9,(i//3)%3,i%3); return tuple(c[k] for k in perm)
      pos = {ch: coords(i) for i, ch in enumerate(alpha)}
      inv = {v:k for k,v in pos.items()}
      for period in list(range(1, 60)) + [len(ct)]:
        out=[]
        for s in range(0, len(ct), period):
            blk = ct[s:s+period]; n=len(blk)
            d=[x for c in blk for x in pos[c]]
            out += [inv[(d[i], d[n+i], d[2*n+i])] for i in range(n)]
        p=''.join(out)
        sc = sum(a==b for a,b in zip(p,pt))
        hits.append((sc,key,base[:2],perm,period,p[:40]))
hits.sort(reverse=True); print(hits[:5])
