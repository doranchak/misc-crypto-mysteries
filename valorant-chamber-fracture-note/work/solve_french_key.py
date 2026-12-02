import os
import numpy as np, json, sys, math, re
W=os.path.join(os.path.dirname(os.path.abspath(__file__)),'data')
q=np.load(f'{W}/quad_en.npy').astype(np.float32)
ct=sys.argv[1]; TOPF=int(sys.argv[2]); TOPE=int(sys.argv[3]); BEAM=int(sys.argv[4]); Lmin,Lmax=int(sys.argv[5]),int(sys.argv[6]); QW=float(sys.argv[7]) if len(sys.argv)>7 else 0.3
var=sys.argv[8] if len(sys.argv)>8 else 'vig'
C=np.array([ord(c)-65 for c in ct]); n=len(C)
FR_EXTRA='JE TU IL ELLE NOUS VOUS ILS ELLES MON MA MES TON TA TES SON SA SES NOTRE VOTRE LEUR MOI TOI LUI C CEST QU J L D N S T M EST SUIS ES SOMMES ETES SONT AI AS AVONS AVEZ ONT PAS NE NON OUI BIEN TRES TOUT TOUS TOUTE RIEN JAMAIS TOUJOURS ENCORE DEJA ICI LA VOILA VOICI AMI AMIS CHER CHERE MONSIEUR MADAME BONJOUR BONSOIR MERCI AU REVOIR ADIEU ALLONS ALLEZ VEUX VEUT PEUX PEUT FAUT DOIS DOIT VAIS VAS VA FAIS FAIT JOUER JOUONS JOUE TIRER TIRE ARME ARMES BALLE BALLES TETE COEUR MORT MOURIR VIE VIVRE AMOUR BEAU BELLE MAGNIFIQUE PARFAIT FORMIDABLE ELEGANT ELEGANCE CHAMBRE ROI REINE ROYAUME QUOI SAIS SAIT PIECE RESISTANCE FORCE TOUR RENDEZ'.split()
def trie(cnt,extra,boost):
    tot=sum(cnt.values())
    for w in extra:
        cnt[w]=max(cnt.get(w,0),tot//boost)
    tot=sum(cnt.values())
    trans=[[-1]*26]; wlp=[None]
    for w,c in cnt.items():
        node=0
        for ch in w:
            x=ord(ch)-65
            if trans[node][x]<0: trans.append([-1]*26); wlp.append(None); trans[node][x]=len(trans)-1
            node=trans[node][x]
        wlp[node]=math.log10(c/tot)
    return np.array(trans,dtype=np.int32), np.array([w if w is not None else -99 for w in wlp],dtype=np.float32)
fr={}
for w,c in json.load(open(f'{W}/words_fr.json'))[:TOPF]:
    if len(w)==1 and w not in 'ACDJLMNSTY': continue
    fr[w]=c
en={}
for w,c in json.load(open(f'{W}/words_en.json'))[:TOPE]:
    if len(w)==1 and w not in 'AI': continue
    en[w]=c
FT,FW=trie(fr,FR_EXTRA,3000); ET,EW=trie(en,[],10**9)
FI=FW>-90; EI=EW>-90
def dec(c,k): return (c-k)%26 if var=='vig' else (k-c)%26
allout=[]
for L in range(Lmin,Lmax+1):
    keys=np.zeros((1,0),dtype=np.int64); kn=np.zeros(1,dtype=np.int64); pn=np.zeros(1,dtype=np.int64); sc=np.zeros(1,dtype=np.float32)
    P_hist=np.zeros((1,0),dtype=np.int64)
    for s in range(n):
        B=len(kn)
        if s<L:
            rep=np.repeat(np.arange(B),26); kl=np.tile(np.arange(26),B)
            # key transitions: continue / new word
            kc=FT[kn[rep],kl]; ke=FI[kn[rep]]&(s>0); kn2=FT[0,kl]
            r_list=[];k_list=[];knn=[];ks=[]
            m1=kc>=0; r_list.append(rep[m1]); k_list.append(kl[m1]); knn.append(kc[m1]); ks.append(np.zeros(m1.sum(),np.float32))
            m2=ke&(kn2>=0); r_list.append(rep[m2]); k_list.append(kl[m2]); knn.append(kn2[m2]); ks.append(FW[kn[rep[m2]]])
            rep=np.concatenate(r_list); kl=np.concatenate(k_list); knew=np.concatenate(knn); kadd=np.concatenate(ks)
            newkeys=np.concatenate([keys[rep],kl[:,None]],1)
        else:
            rep=np.arange(B); kl=keys[:,s-L]; knew=kn; kadd=np.zeros(B,np.float32); newkeys=keys
        p=dec(C[s],kl)
        pc=ET[pn[rep],p]; pe=EI[pn[rep]]&(s>0); pn2=ET[0,p]
        m1=pc>=0; m2=pe&(pn2>=0)
        sel=np.concatenate([np.where(m1)[0],np.where(m2)[0]])
        pnew=np.concatenate([pc[m1],pn2[m2]]); padd=np.concatenate([np.zeros(m1.sum(),np.float32),EW[pn[rep[m2]]]])
        r=rep[sel]
        nk=newkeys[sel]; nkn=knew[sel]; ns=sc[r]+kadd[sel]+padd
        ph=np.concatenate([P_hist[r],p[sel][:,None]],1)
        if s>=3:
            ns=ns+QW*q[((ph[:,s-3]*26+ph[:,s-2])*26+ph[:,s-1])*26+ph[:,s]]
        if s==L-1:
            f=FI[nkn]; nk,nkn,pnew,ns,ph=nk[f],nkn[f],pnew[f],ns[f]+FW[nkn[f]],ph[f]
        if s==n-1:
            f=EI[pnew]; nk,nkn,pnew,ns,ph=nk[f],nkn[f],pnew[f],ns[f]+EW[pnew[f]],ph[f]
        if len(ns)>BEAM:
            t=np.argpartition(-ns,BEAM)[:BEAM]; nk,nkn,pnew,ns,ph=nk[t],nkn[t],pnew[t],ns[t],ph[t]
        keys,kn,pn,sc,P_hist=nk,nkn,pnew,ns,ph
        if len(sc)==0: break
    if len(sc)==0: print('L=%d none'%L,flush=True); continue
    o=np.argsort(-sc)[:3]
    for t in o:
        K=''.join(chr(65+x) for x in keys[t]); P=''.join(chr(65+x) for x in P_hist[t])
        allout.append((float(sc[t]),L,K,P)); print('L=%d %.1f key=%s pt=%s'%(L,sc[t],K,P),flush=True)
print('---')
for a in sorted(allout,reverse=True)[:12]: print('%.1f L=%d %s %s'%a)
