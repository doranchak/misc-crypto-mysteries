// Homophonic SA solver, AZdecrypt-style scoring (binary n-gram table, entropy weight)
// usage: hsolve table K ew ctfile iters restarts seed t0 t1 outfile
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <stdint.h>
static unsigned char *G; static int K;
static uint64_t rs;
static inline uint64_t rnd(){ rs^=rs<<13; rs^=rs>>7; rs^=rs<<17; return rs; }
static inline double urand(){ return (rnd()>>11)*(1.0/9007199254740992.0); }
static int N, NS, ct[4096], pt[4096];
static int npos[1024], *posl[1024], ntouch[1024], *touch[1024];
static double UNI[26]={.0817,.0149,.0278,.0425,.1270,.0223,.0202,.0609,.0697,.0015,.0077,.0403,.0241,.0675,.0751,.0193,.0010,.0599,.0633,.0906,.0276,.0098,.0236,.0015,.0197,.0007};
static inline int gram(int j){ int x=0; for(int t=0;t<K;t++) x=x*26+pt[j+t]; return G[x]; }
static double ent(int *cnt){ double h=0; for(int i=0;i<26;i++) if(cnt[i]){ double p=(double)cnt[i]/N; h-=p*log2(p);} return h; }
int main(int argc,char**argv){
  if(argc<11){fprintf(stderr,"args\n");return 1;}
  FILE*f=fopen(argv[1],"rb"); K=atoi(argv[2]); double ew=atof(argv[3]);
  size_t sz=1; for(int i=0;i<K;i++) sz*=26; G=malloc(sz); if(fread(G,1,sz,f)!=sz){fprintf(stderr,"short table\n");return 1;} fclose(f);
  FILE*cf=fopen(argv[4],"r"); int x; int map[100000]; memset(map,-1,sizeof(map)); NS=0; N=0;
  int sym[1024];
  while(fscanf(cf,"%d",&x)==1){ if(map[x]<0){map[x]=NS; sym[NS]=x; NS++;} ct[N++]=map[x]; } fclose(cf);
  long iters=atol(argv[5]); int restarts=atoi(argv[6]); rs=atoll(argv[7])*2654435761ULL+12345; double t0=atof(argv[8]), t1=atof(argv[9]);
  FILE*of=fopen(argv[10],"w");
  int nq=N-K+1;
  for(int s=0;s<NS;s++){ npos[s]=0; posl[s]=malloc(sizeof(int)*N); touch[s]=malloc(sizeof(int)*N*K); ntouch[s]=0;
    char *mark=calloc(N,1);
    for(int i=0;i<N;i++) if(ct[i]==s){ posl[s][npos[s]++]=i; for(int j=i-K+1;j<=i;j++) if(j>=0&&j<nq&&!mark[j]){mark[j]=1; touch[s][ntouch[s]++]=j;} }
    free(mark);}
  double HREF=4.17; int key[1024], bestkey[1024]; double gbest=-1e18;
  for(int r=0;r<restarts;r++){
    for(int s=0;s<NS;s++){ double u=urand(),c=0; int l=0; for(l=0;l<26;l++){c+=UNI[l]; if(u<c) break;} if(l>25)l=4; key[s]=l; }
    int cnt[26]={0}; for(int i=0;i<N;i++){pt[i]=key[ct[i]]; cnt[pt[i]]++;}
    long sum=0; for(int j=0;j<nq;j++) sum+=gram(j);
    double cur=sum*pow(ent(cnt)/HREF,ew), best=cur; memcpy(bestkey,key,sizeof(int)*NS);
    for(long it=0;it<iters;it++){
      double T=t0*pow(t1/t0,(double)it/iters);
      int s=rnd()%NS; int old=key[s]; int nw=rnd()%26; if(nw==old) continue;
      long before=0; for(int q=0;q<ntouch[s];q++) before+=gram(touch[s][q]);
      for(int q=0;q<npos[s];q++) pt[posl[s][q]]=nw;
      long after=0; for(int q=0;q<ntouch[s];q++) after+=gram(touch[s][q]);
      cnt[old]-=npos[s]; cnt[nw]+=npos[s];
      long nsum=sum-before+after; double ns=nsum*pow(ent(cnt)/HREF,ew);
      if(ns>=cur || urand()<exp((ns-cur)/T)){ key[s]=nw; sum=nsum; cur=ns; if(cur>best){best=cur; memcpy(bestkey,key,sizeof(int)*NS);} }
      else { for(int q=0;q<npos[s];q++) pt[posl[s][q]]=old; cnt[old]+=npos[s]; cnt[nw]-=npos[s]; }
    }
    fprintf(of,"%.2f ",best/nq); for(int i=0;i<N;i++) fputc('A'+bestkey[ct[i]],of); fputc('\n',of); fflush(of);
    printf("restart %d score %.3f\n",r,best/nq); fflush(stdout);
    if(best>gbest) gbest=best;
  }
  fclose(of); return 0;
}
