# Shape test of Bruce Monson's 2021 claim (TheArticle "Where is the body?"): big outline = Northern Ireland (+ Donegal).
# Donegal is approximated as the Republic polygon north of 54.47 N (Ballyshannon). Writes results/monson_test.json.
import os, json, numpy as np
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'
exec(open(ROOT+'work/fit.py').read().split("if __name__=='__main__':")[0])
uk=polys(feats['United Kingdom']); irl=polys(feats['Ireland'])
big=lambda L:max(L,key=lambda p:len(p[0]))
ni=[big([p for p in uk if np.mean(np.array(p[0])[:,0])<-5.4 and 53.9<np.mean(np.array(p[0])[:,1])<55.5])]
ring=np.array(big(irl)[0]); don=[ring[ring[:,1]>54.47].tolist()]
null=sorted([x[0] for x in json.load(open(ROOT+'results/country_null.json'))],reverse=True)
out={}
for name,P in {'Northern Ireland':ni,'NI + Donegal':ni+[don]}.items():
    pts,_,_,_=geo_mask(P,54.7); b,scan=fit(pts,B,step=2)
    pl=max([x for x in scan if x[0]==0],key=lambda x:x[2]); mi=max([x for x in scan if x[0]==1],key=lambda x:x[2])
    out[name]={'plain':[float(pl[2]),int(pl[1])],'mirror':[float(mi[2]),int(mi[1])],'median':float(np.median([x[2] for x in scan])),
               'rank_plain':int(sum(v>pl[2] for v in null)+1),'rank_mirror':int(sum(v>mi[2] for v in null)+1)}
    print(name,out[name])
json.dump(out,open(ROOT+'results/monson_test.json','w'),indent=1)
