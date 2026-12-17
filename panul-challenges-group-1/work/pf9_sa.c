// 9x9 Playfair simulated annealing over the 81 PANUL symbols, 4-gram LM (lm81.f32 from build_lm81.py).
// Usage: pf9_sa lm81.f32 ctfile restarts iters seed [startkey81 or -] [T0]
// ctfile: one line of ciphertext in PANUL symbols. Prints best score + square per restart.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#define K 81
#define N 9
static const char *AL="abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 .,;:'\"?!-()#$%@&[]";
static float *Q;
static int ct[4000], n;
static unsigned long long rs;
static inline unsigned rnd(){ rs^=rs<<13; rs^=rs>>7; rs^=rs<<17; return (unsigned)(rs>>11);}
static double frand(){ return (rnd()&0xFFFFFF)/16777216.0; }
static int idx(char c){ const char*p=strchr(AL,c); return p&&c?(int)(p-AL):-1; }
static void decrypt(const int *key,int *pt){
  int pos[K]; for(int i=0;i<K;i++) pos[key[i]]=i;
  for(int i=0;i<n;i+=2){
    int a=pos[ct[i]],b=pos[ct[i+1]]; int ra=a/N,ca=a%N,rb=b/N,cb=b%N;
    if(ra==rb){ pt[i]=key[ra*N+(ca+N-1)%N]; pt[i+1]=key[rb*N+(cb+N-1)%N]; }
    else if(ca==cb){ pt[i]=key[((ra+N-1)%N)*N+ca]; pt[i+1]=key[((rb+N-1)%N)*N+cb]; }
    else { pt[i]=key[ra*N+cb]; pt[i+1]=key[rb*N+ca]; }
  }
}
static double score(const int *key){
  int pt[4000]; decrypt(key,pt); double s=0;
  for(int i=0;i+3<n;i++) s+=Q[((pt[i]*K+pt[i+1])*K+pt[i+2])*K+pt[i+3]];
  return s;
}
int main(int argc,char**argv){
  Q=malloc(sizeof(float)*K*K*K*K);
  FILE*f=fopen(argv[1],"rb"); fread(Q,4,K*K*K*K,f); fclose(f);
  static char buf[8000]; f=fopen(argv[2],"r"); fgets(buf,sizeof buf,f); fclose(f);
  n=0; for(char*c=buf;*c && *c!='\n';c++){ int x=idx(*c); if(x<0){fprintf(stderr,"bad char %c\n",*c);return 1;} ct[n++]=x; }
  int restarts=atoi(argv[3]); long iters=atol(argv[4]); rs=atoll(argv[5])*2654435761ULL+7;
  for(int r=0;r<restarts;r++){
    int key[K];
    if(argc>6 && strcmp(argv[6],"-")){ for(int i=0;i<K;i++) key[i]=idx(argv[6][i]); }
    else { for(int i=0;i<K;i++) key[i]=i; for(int i=K-1;i>0;i--){int j=rnd()%(i+1);int t=key[i];key[i]=key[j];key[j]=t;} }
    double cur=score(key),best=cur; int bkey[K]; memcpy(bkey,key,sizeof key);
    double T0=(argc>6 && strcmp(argv[6],"-"))?3.0:20.0; if(argc>7) T0=atof(argv[7]);
    for(long it=0;it<iters;it++){
      double T=T0*(1.0-(double)it/iters)+0.3;
      int nk[K]; memcpy(nk,key,sizeof key);
      int m=rnd()%50;
      if(m<46){ int a=rnd()%K,b=rnd()%K; int t=nk[a];nk[a]=nk[b];nk[b]=t; }
      else if(m<48){ int a=rnd()%N,b=rnd()%N; for(int i=0;i<N;i++){int t=nk[a*N+i];nk[a*N+i]=nk[b*N+i];nk[b*N+i]=t;} }
      else { int a=rnd()%N,b=rnd()%N; for(int i=0;i<N;i++){int t=nk[i*N+a];nk[i*N+a]=nk[i*N+b];nk[i*N+b]=t;} }
      double s=score(nk);
      if(s>cur||frand()<exp((s-cur)/T)){cur=s;memcpy(key,nk,sizeof key); if(cur>best){best=cur;memcpy(bkey,key,sizeof key);}}
    }
    printf("restart %d per4 %.4f key ",r,best/(n-3)); for(int i=0;i<K;i++) putchar(AL[bkey[i]]); putchar('\n'); fflush(stdout);
  }
  return 0;
}
