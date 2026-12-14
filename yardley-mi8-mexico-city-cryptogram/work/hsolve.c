// Homophonic (many-to-one) substitution solver with a word-aware 4-gram LM (A-Z + space).
// usage: hsolve lm4.bin data.txt restarts iters seed [T0 T1]
// data.txt: first line "n K", second line n symbol ids (0..K-1, -1 = word break).
// prints per restart: score, then the key (K letters), and the decrypt to stdout.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
static float *LM; static int n, K, s[4000];
static int key[64], best[64], gbest[64];
static unsigned long long rs;
static inline unsigned rnd(void){ rs^=rs<<13; rs^=rs>>7; rs^=rs<<17; return (unsigned)(rs>>11); }
static double score(const int *k){
  static int b[8000]; int L=0; b[L++]=26;
  for(int i=0;i<n;i++){ if(s[i]<0){ if(b[L-1]!=26) b[L++]=26; } else b[L++]=k[s[i]]; }
  if(b[L-1]!=26) b[L++]=26;
  double t=0; for(int i=0;i+3<L;i++) t+=LM[((b[i]*27+b[i+1])*27+b[i+2])*27+b[i+3]];
  return t;
}
int main(int argc,char**argv){
  FILE*f=fopen(argv[1],"rb"); LM=malloc(sizeof(float)*531441); if(fread(LM,4,531441,f)!=531441){fprintf(stderr,"lm\n");return 1;} fclose(f);
  f=fopen(argv[2],"r"); if(fscanf(f,"%d %d",&n,&K)!=2)return 1; for(int i=0;i<n;i++) if(fscanf(f,"%d",&s[i])!=1)return 1; fclose(f);
  int R=atoi(argv[3]); long it=atol(argv[4]); rs=atoll(argv[5])*2654435761ULL+1234567ULL;
  double T0=argc>6?atof(argv[6]):8, T1=argc>7?atof(argv[7]):0.3;
  double gb=-1e18;
  for(int r=0;r<R;r++){
    for(int i=0;i<K;i++) key[i]=rnd()%26;
    double cur=score(key), bs=cur; memcpy(best,key,sizeof key);
    for(long t=0;t<it;t++){
      double T=T0*pow(T1/T0,(double)t/it);
      int i=rnd()%K, old=key[i], j=-1, oldj=0;
      if(rnd()%4==0){ j=rnd()%K; if(j==i) j=-1; }
      if(j>=0){ oldj=key[j]; key[i]=oldj; key[j]=old; } else key[i]=rnd()%26;
      double ns=score(key);
      if(ns>=cur || exp((ns-cur)/T) > (rnd()%1000000)/1e6){ cur=ns; if(cur>bs){bs=cur; memcpy(best,key,sizeof key);} }
      else { key[i]=old; if(j>=0) key[j]=oldj; }
    }
    printf("R %d %.2f ", r, bs); for(int i=0;i<K;i++) putchar('A'+best[i]); putchar(' ');
    for(int i=0;i<n;i++) putchar(s[i]<0?' ':'A'+best[s[i]]); putchar('\n');
    if(bs>gb){gb=bs; memcpy(gbest,best,sizeof best);}
  }
  printf("BEST %.2f ", gb); for(int i=0;i<K;i++) putchar('A'+gbest[i]); putchar('\n');
  return 0;
}
