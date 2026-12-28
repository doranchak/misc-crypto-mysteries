// dictionary-constrained two-text separation: k_i + c = combine(a_i, b_i); a and b both sequences of Latin words
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define MAXN 1500000
int ch[MAXN][26]; float term[MAXN]; float best[MAXN]; int nn=1;
typedef struct { float s, closed; int na, nb; unsigned char a[36], b[36]; unsigned long long wa, wb; signed char map[26]; int nd; } E;
int cmp(const void*x,const void*y){ float a=((E*)x)->s,b=((E*)y)->s; return a<b?1:a>b?-1:0; }
float est(int n){ return n==0?0:best[n]; }
void fillbest(int n){ float m=term[n]; for(int x=0;x<26;x++) if(ch[n][x]){ fillbest(ch[n][x]); if(best[ch[n][x]]>m) m=best[ch[n][x]]; } best[n]=m; }
#define HS (1<<22)
int hk[HS]; int hv[HS]; int hstamp[HS]; int stamp=0;
int main(int argc,char**argv){
  memset(ch,0,sizeof ch); for(int i=0;i<MAXN;i++) term[i]=-1e9;
  FILE*f=fopen(argv[1],"r"); char w[64]; float lp; int maxw=atoi(argv[4]);
  while(fscanf(f,"%63s %f",w,&lp)==2){ if(--maxw<0) break; int n=0; for(char*p=w;*p;p++){ int x=*p-'a'; if(!ch[n][x]){ ch[n][x]=nn++; } n=ch[n][x]; } if(lp>term[n]) term[n]=lp; }
  fclose(f); fillbest(0);
  int k[36]={0,5,16,4,16,0,18,18,12,13,14,7,21,22,19,4,2,8,1,18,23,6,16,12,6,5,7,10,17,13,12,23,17,1,11,10};
  int B=atoi(argv[2]); int sg=atoi(argv[3]); int FO=getenv("FO")?1:0; int P=getenv("P")?atoi(getenv("P")):0; if(argc>5) for(int i=0;i<36;i++) k[i]=argv[5][i]-'a';
  E *cur=malloc(sizeof(E)*B), *nx=malloc(sizeof(E)*(size_t)B*26*4);
  for(int c=0;c<26;c++){
    int n=1; memset(&cur[0],0,sizeof(E)); memset(cur[0].map,-1,26);
    for(int i=0;i<36;i++){
      int m=0; stamp++;
      for(int e=0;e<n;e++){ E*s=&cur[e];
        int xlo=0,xhi=26; if(P && i>=P){ xlo=s->a[i-P]; xhi=xlo+1; }
        for(int x=xlo;x<xhi;x++){ int na=ch[s->na][x]; if(!na) continue; int av = FO ? (s->map[x]>=0 ? s->map[x] : s->nd) : x; int kk=(k[i]+c)%26; int y= sg==0?(kk-av+26)%26: sg==1?(av-kk+26)%26:(kk+av)%26;
          int nb=ch[s->nb][y]; if(!nb) continue;
          for(int ca=0;ca<2;ca++) for(int cb=0;cb<2;cb++){
            if(ca && term[na]<-1e8) continue; if(P && (i+1)%P==0 && !ca) continue; if(cb && term[nb]<-1e8) continue;
            int NA=ca?0:na, NB=cb?0:nb; float cl=s->closed+((ca && !(P && i>=P))?term[na]:0)+(cb?term[nb]:0); float sc=cl+((P && i>=P)?0:est(NA))+est(NB);
            // dedupe on (NA,NB)
            unsigned mh=0; if(FO){ for(int t=0;t<26;t++) mh=mh*31+(unsigned)(s->map[t]+1); mh = mh*31 + (s->map[x]<0?(unsigned)x+100:0); }
            unsigned h=((unsigned)NA*2654435761u ^ (unsigned)NB*40503u ^ mh*97u)&(HS-1); int found=-1;
            while(hstamp[h]==stamp){ if(hk[h]==NA && hv[h]>=0 && nx[hv[h]].na==NA && nx[hv[h]].nb==NB){ E*o=&nx[hv[h]]; int same=1; if(FO){ signed char mm[26]; memcpy(mm,s->map,26); if(mm[x]<0) mm[x]=s->nd; same=memcmp(mm,o->map,26)==0; } if(same){found=hv[h];break;} } h=(h+1)&(HS-1); }
            E*q; if(found>=0){ if(nx[found].s>=sc) continue; q=&nx[found]; } else { hstamp[h]=stamp; hk[h]=NA; hv[h]=m; q=&nx[m++]; }
            q->s=sc; q->closed=cl; q->na=NA; q->nb=NB; memcpy(q->a,s->a,36); memcpy(q->b,s->b,36); q->a[i]=x; q->b[i]=y;
            memcpy(q->map,s->map,26); q->nd=s->nd; if(FO && q->map[x]<0){ q->map[x]=s->nd; q->nd=s->nd+1; }
            q->wa=s->wa|((unsigned long long)ca<<i); q->wb=s->wb|((unsigned long long)cb<<i);
          }
        }
      }
      if(m>B){ qsort(nx,m,sizeof(E),cmp); m=B; }
      memcpy(cur,nx,sizeof(E)*m); n=m;
    }
    qsort(cur,n,sizeof(E),cmp);
    int shown=0;
    int TOP=getenv("TOP")?atoi(getenv("TOP")):3; for(int e=0;e<n && shown<TOP;e++){ E*s=&cur[e]; if(!P && s->na!=0 && !getenv("AOPEN")) continue; if(getenv("REQB") && s->nb!=0) continue;
      printf("%.2f P=%d FO=%d sg=%d c=%d nb_open=%d a=",s->s,P,FO,sg,c,s->nb!=0); for(int i=0;i<36;i++){ putchar('a'+s->a[i]); if(s->wa>>i&1) putchar(' ');} printf("| b="); for(int i=0;i<36;i++){ putchar('a'+s->b[i]); if(s->wb>>i&1) putchar(' ');} putchar('\n'); shown++; }
  }
}
