// Mono (injective) substitution SA solver with a float 4-gram log-prob table. Requires <=26 symbol types.
// usage: msa lm4.bin ctfile iters restarts seed t0 t1 outfile
// Prints only scores; writes "score key text" lines to outfile (key = letter of each symbol in first-appearance order).
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <stdint.h>
static float *LM; static uint64_t rs;
static inline uint64_t rnd(){ rs^=rs<<13; rs^=rs>>7; rs^=rs<<17; return rs; }
static inline double urand(){ return (rnd()>>11)*(1.0/9007199254740992.0); }
static int N, NS, ct[8192], pt[8192], npos[64], *posl[64], ntouch[64], *touch[64];
static inline double g4(int j){ return LM[((pt[j]*26+pt[j+1])*26+pt[j+2])*26+pt[j+3]]; }
static char mk[8192]; static int tl[8192*8];
static double local(int s1,int s2,int*cnt){ // sum of grams touched by s1 or s2
  int n=0; for(int q=0;q<ntouch[s1];q++){int j=touch[s1][q]; if(!mk[j]){mk[j]=1; tl[n++]=j;}}
  if(s2>=0) for(int q=0;q<ntouch[s2];q++){int j=touch[s2][q]; if(!mk[j]){mk[j]=1; tl[n++]=j;}}
  double v=0; for(int i=0;i<n;i++){ v+=g4(tl[i]); mk[tl[i]]=0; } *cnt=n; return v; }
int main(int argc,char**argv){
  if(argc<9){fprintf(stderr,"usage\n");return 1;}
  FILE*f=fopen(argv[1],"rb"); LM=malloc(sizeof(float)*456976); if(fread(LM,sizeof(float),456976,f)!=456976){fprintf(stderr,"lm\n");return 1;} fclose(f);
  FILE*cf=fopen(argv[2],"r"); int x, map[4096]; memset(map,-1,sizeof(map)); N=0; NS=0;
  while(fscanf(cf,"%d",&x)==1){ if(map[x]<0) map[x]=NS++; ct[N++]=map[x]; } fclose(cf);
  if(NS>26){fprintf(stderr,"too many symbols %d\n",NS);return 1;}
  long iters=atol(argv[3]); int R=atoi(argv[4]); rs=(uint64_t)atoll(argv[5])*2654435761ULL+88172645463325252ULL;
  double t0=atof(argv[6]), t1=atof(argv[7]); FILE*of=fopen(argv[8],"w");
  int nq=N-3;
  for(int s=0;s<NS;s++){ posl[s]=malloc(sizeof(int)*N); touch[s]=malloc(sizeof(int)*N*4); npos[s]=ntouch[s]=0; char*m=calloc(N,1);
    for(int i=0;i<N;i++) if(ct[i]==s){ posl[s][npos[s]++]=i; for(int j=i-3;j<=i;j++) if(j>=0&&j<nq&&!m[j]){m[j]=1; touch[s][ntouch[s]++]=j;} } free(m); }
  int key[64], best[64], owner[26]; double gbest=-1e18; int dummy;
  for(int r=0;r<R;r++){
    int perm[26]; for(int i=0;i<26;i++) perm[i]=i; for(int i=25;i>0;i--){ int j=rnd()%(i+1); int t=perm[i]; perm[i]=perm[j]; perm[j]=t; }
    for(int l=0;l<26;l++) owner[l]=-1; for(int s=0;s<NS;s++){ key[s]=perm[s]; owner[perm[s]]=s; }
    for(int i=0;i<N;i++) pt[i]=key[ct[i]];
    double cur=0; for(int j=0;j<nq;j++) cur+=g4(j); double bs=cur; memcpy(best,key,sizeof(int)*NS);
    for(long it=0;it<iters;it++){
      double T=t0*pow(t1/t0,(double)it/iters);
      int s=rnd()%NS, l=rnd()%26; if(l==key[s]) continue; int o=owner[l]; int ol=key[s];
      double b=local(s,o,&dummy);
      for(int q=0;q<npos[s];q++) pt[posl[s][q]]=l; if(o>=0) for(int q=0;q<npos[o];q++) pt[posl[o][q]]=ol;
      double a=local(s,o,&dummy); double ns=cur-b+a;
      if(ns>=cur || urand()<exp((ns-cur)/T)){ key[s]=l; owner[l]=s; owner[ol]=o; if(o>=0) key[o]=ol; cur=ns; if(cur>bs){bs=cur; memcpy(best,key,sizeof(int)*NS);} }
      else { for(int q=0;q<npos[s];q++) pt[posl[s][q]]=ol; if(o>=0) for(int q=0;q<npos[o];q++) pt[posl[o][q]]=l; }
    }
    fprintf(of,"%.4f ",bs/nq); for(int s=0;s<NS;s++) fputc('a'+best[s],of); fputc(' ',of); for(int i=0;i<N;i++) fputc('a'+best[ct[i]],of); fputc('\n',of); fflush(of);
    printf("restart %d score/char %.4f\n",r,bs/nq); fflush(stdout); if(bs>gbest) gbest=bs;
  }
  printf("best %.4f\n",gbest/nq); fclose(of); return 0;
}
