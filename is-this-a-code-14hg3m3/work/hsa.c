// Homophonic (many-to-one) substitution SA solver with a float 4-gram log-prob table.
// usage: hsa lm4.bin ctfile iters restarts seed t0 t1 outfile
// ctfile: whitespace-separated symbol ids (0..N). Prints only scores; writes key+text to outfile.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <stdint.h>
static float *LM; static uint64_t rs;
static inline uint64_t rnd(){ rs^=rs<<13; rs^=rs>>7; rs^=rs<<17; return rs; }
static inline double urand(){ return (rnd()>>11)*(1.0/9007199254740992.0); }
static int N, NS, ct[8192], pt[8192], npos[512], *posl[512], ntouch[512], *touch[512];
static double UNI[26]={.0817,.0149,.0278,.0425,.1270,.0223,.0202,.0609,.0697,.0015,.0077,.0403,.0241,.0675,.0751,.0193,.0010,.0599,.0633,.0906,.0276,.0098,.0236,.0015,.0197,.0007};
static inline double g4(int j){ return LM[((pt[j]*26+pt[j+1])*26+pt[j+2])*26+pt[j+3]]; }
int main(int argc,char**argv){
  if(argc<9){fprintf(stderr,"usage\n");return 1;}
  FILE*f=fopen(argv[1],"rb"); LM=malloc(sizeof(float)*456976); if(fread(LM,sizeof(float),456976,f)!=456976){fprintf(stderr,"lm\n");return 1;} fclose(f);
  FILE*cf=fopen(argv[2],"r"); int x, map[4096]; memset(map,-1,sizeof(map)); N=0; NS=0;
  while(fscanf(cf,"%d",&x)==1){ if(map[x]<0) map[x]=NS++; ct[N++]=map[x]; } fclose(cf);
  long iters=atol(argv[3]); int R=atoi(argv[4]); rs=(uint64_t)atoll(argv[5])*2654435761ULL+88172645463325252ULL;
  double t0=atof(argv[6]), t1=atof(argv[7]); FILE*of=fopen(argv[8],"w");
  int nq=N-3;
  for(int s=0;s<NS;s++){ posl[s]=malloc(sizeof(int)*N); touch[s]=malloc(sizeof(int)*N*4); npos[s]=ntouch[s]=0; char*mk=calloc(N,1);
    for(int i=0;i<N;i++) if(ct[i]==s){ posl[s][npos[s]++]=i; for(int j=i-3;j<=i;j++) if(j>=0&&j<nq&&!mk[j]){mk[j]=1; touch[s][ntouch[s]++]=j;} } free(mk); }
  int key[512], best[512]; double gbest=-1e18;
  for(int r=0;r<R;r++){
    for(int s=0;s<NS;s++){ double u=urand(),c=0; int l; for(l=0;l<26;l++){ c+=UNI[l]; if(u<c) break; } key[s]=l>25?4:l; }
    for(int i=0;i<N;i++) pt[i]=key[ct[i]];
    double sum=0; for(int j=0;j<nq;j++) sum+=g4(j);
    double cur=sum, bs=sum; memcpy(best,key,sizeof(int)*NS);
    for(long it=0;it<iters;it++){
      double T=t0*pow(t1/t0,(double)it/iters);
      int s=rnd()%NS, old=key[s], nw=rnd()%26; if(nw==old) continue;
      double b=0,a=0; for(int q=0;q<ntouch[s];q++) b+=g4(touch[s][q]);
      for(int q=0;q<npos[s];q++) pt[posl[s][q]]=nw;
      for(int q=0;q<ntouch[s];q++) a+=g4(touch[s][q]);
      double ns=cur-b+a;
      if(ns>=cur || urand()<exp((ns-cur)/T)){ key[s]=nw; cur=ns; if(cur>bs){ bs=cur; memcpy(best,key,sizeof(int)*NS);} }
      else for(int q=0;q<npos[s];q++) pt[posl[s][q]]=old;
    }
    // greedy polish
    memcpy(key,best,sizeof(int)*NS); for(int i=0;i<N;i++) pt[i]=key[ct[i]]; cur=0; for(int j=0;j<nq;j++) cur+=g4(j);
    int imp=1; while(imp){ imp=0; for(int s=0;s<NS;s++) for(int l=0;l<26;l++){ if(l==key[s]) continue; int old=key[s]; double b=0,a=0;
      for(int q=0;q<ntouch[s];q++) b+=g4(touch[s][q]); for(int q=0;q<npos[s];q++) pt[posl[s][q]]=l; for(int q=0;q<ntouch[s];q++) a+=g4(touch[s][q]);
      if(a>b+1e-9){ key[s]=l; cur+=a-b; imp=1; } else for(int q=0;q<npos[s];q++) pt[posl[s][q]]=old; } }
    fprintf(of,"%.4f ",cur/nq); for(int s=0;s<NS;s++) fputc('a'+key[s],of); fputc(' ',of); for(int i=0;i<N;i++) fputc('a'+key[ct[i]],of); fputc('\n',of); fflush(of);
    printf("restart %d score/char %.4f\n",r,cur/nq); fflush(stdout);
    if(cur>gbest) gbest=cur;
  }
  printf("best %.4f\n",gbest/nq); fclose(of); return 0;
}
