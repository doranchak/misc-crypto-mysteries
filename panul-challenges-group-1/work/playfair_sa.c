// Playfair simulated-annealing solver (5x5, I/J merged), quadgram scoring.
// Usage: playfair_sa quad_en.f32 CIPHERTEXT restarts iters seed
// (quad_en.f32 = numpy.load("quad_en.npy").astype("float32").tofile("quad_en.f32"); natural-log quadgram probs, index ((a*26+b)*26+c)*26+d)
// Prints best score + key square per restart (no plaintext unless score is high).
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
static float Q[26*26*26*26];
static int ct[2000], n;
static unsigned long long rs;
static inline unsigned rnd(){ rs^=rs<<13; rs^=rs>>7; rs^=rs<<17; return (unsigned)(rs>>11);}
static double frand(){ return (rnd()&0xFFFFFF)/16777216.0; }
static void decrypt(const int *key, int *pt){
  int pos[26];
  for(int i=0;i<25;i++) pos[key[i]]=i;
  for(int i=0;i<n;i+=2){
    int a=pos[ct[i]], b=pos[ct[i+1]];
    int ra=a/5, ca=a%5, rb=b/5, cb=b%5;
    if(ra==rb){ pt[i]=key[ra*5+(ca+4)%5]; pt[i+1]=key[rb*5+(cb+4)%5]; }
    else if(ca==cb){ pt[i]=key[((ra+4)%5)*5+ca]; pt[i+1]=key[((rb+4)%5)*5+cb]; }
    else { pt[i]=key[ra*5+cb]; pt[i+1]=key[rb*5+ca]; }
  }
}
static double score(const int *key){
  int pt[2000]; decrypt(key,pt);
  double s=0;
  for(int i=0;i+3<n;i++) s+=Q[((pt[i]*26+pt[i+1])*26+pt[i+2])*26+pt[i+3]];
  return s;
}
int main(int argc,char**argv){
  FILE*f=fopen(argv[1],"rb"); fread(Q,4,26*26*26*26,f); fclose(f);
  char *c=argv[2]; n=0;
  for(;*c;c++){ int x=*c-'A'; if(x<0||x>25) continue; if(x==9) x=8; ct[n++]=x; }
  int restarts=atoi(argv[3]); long iters=atol(argv[4]); rs=atoll(argv[5])*2654435761ULL+1;
  double gbest=-1e18; int gkey[25];
  for(int r=0;r<restarts;r++){
    int key[25], k=0; for(int i=0;i<26;i++) if(i!=9) key[k++]=i;
    for(int i=24;i>0;i--){ int j=rnd()%(i+1); int t=key[i];key[i]=key[j];key[j]=t; }
    double cur=score(key), best=cur; int bkey[25]; memcpy(bkey,key,sizeof key);
    double T0=10.0, T;
    for(long it=0;it<iters;it++){
      T=T0*(1.0-(double)it/iters)+0.2;
      int nk[25]; memcpy(nk,key,sizeof key);
      int m=rnd()%50;
      if(m<44){ int a=rnd()%25,b=rnd()%25; int t=nk[a];nk[a]=nk[b];nk[b]=t; }
      else if(m<46){ int a=rnd()%5,b=rnd()%5; for(int i=0;i<5;i++){int t=nk[a*5+i];nk[a*5+i]=nk[b*5+i];nk[b*5+i]=t;} }
      else if(m<48){ int a=rnd()%5,b=rnd()%5; for(int i=0;i<5;i++){int t=nk[i*5+a];nk[i*5+a]=nk[i*5+b];nk[i*5+b]=t;} }
      else if(m<49){ for(int i=0;i<25;i++) nk[i]=key[24-i]; }
      else { for(int i=0;i<5;i++) for(int j=0;j<5;j++) nk[i*5+j]=key[j*5+i]; }
      double s=score(nk);
      if(s>cur || frand()<exp((s-cur)/T)){ cur=s; memcpy(key,nk,sizeof key); if(cur>best){best=cur;memcpy(bkey,key,sizeof key);} }
    }
    printf("restart %d best %.2f per4 %.3f key ",r,best,best/(n-3));
    for(int i=0;i<25;i++) putchar('A'+bkey[i]); putchar('\n'); fflush(stdout);
    if(best>gbest){gbest=best;memcpy(gkey,bkey,sizeof gkey);}
  }
  printf("GLOBAL %.3f ",gbest/(n-3)); for(int i=0;i<25;i++) putchar('A'+gkey[i]); putchar('\n');
  return 0;
}
