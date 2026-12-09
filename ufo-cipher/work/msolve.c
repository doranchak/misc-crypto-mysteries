// Word-aware substitution solver. usage: msolve lm4.bin cipher.txt restarts iters seed homo(0/1) [rev]
// cipher.txt: arbitrary bytes; ' ' and '\n' = word break; each other byte = one cipher symbol.
// homo=0: injective symbol->letter; homo=1: any symbol->any letter (homophonic).
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
static float *LM; static int n,K; static int g[4000],ws[4000]; static int key[256];
static unsigned long long rs;
static inline unsigned rnd(){ rs^=rs<<13; rs^=rs>>7; rs^=rs<<17; return (unsigned)(rs>>11); }
static unsigned char buf[8000]; static int symch[256];
static double score(){
  int L=0; buf[L++]=26;
  for(int i=0;i<n;i++){ if(ws[i]&&i>0)buf[L++]=26; buf[L++]=key[g[i]]; }
  buf[L++]=26; double s=0;
  for(int i=0;i+3<L;i++) s+=LM[(((buf[i]*27)+buf[i+1])*27+buf[i+2])*27+buf[i+3]];
  return s;
}
int main(int argc,char**argv){
  FILE*f=fopen(argv[1],"rb"); LM=malloc(531441*4); fread(LM,4,531441,f); fclose(f);
  f=fopen(argv[2],"rb"); int map[256]; memset(map,-1,sizeof map); int c,brk=1; K=0;
  while((c=fgetc(f))!=EOF){ if(c==' '||c=='\n'||c=='\r'){brk=1;continue;} if(map[c]<0){map[c]=K;symch[K]=c;K++;} g[n]=map[c]; ws[n]=brk; brk=0; n++; }
  fclose(f);
  int restarts=atoi(argv[3]); long iters=atol(argv[4]); rs=atoll(argv[5])*2654435761ULL+88172645463325252ULL; int homo=atoi(argv[6]);
  double T0=argc>7?atof(argv[7]):0.12*n, T1=0.05;
  double best=-1e18; int bk[256];
  for(int r=0;r<restarts;r++){
    int perm[26]; for(int i=0;i<26;i++)perm[i]=i; for(int i=25;i>0;i--){int j=rnd()%(i+1);int t=perm[i];perm[i]=perm[j];perm[j]=t;}
    for(int i=0;i<K;i++) key[i]= homo? (int)(rnd()%26) : perm[i];
    // for injective: symbols K..25 hold unused letters (K<=26 assumed)
    int ext[26]; for(int i=K;i<26;i++) ext[i]=perm[i];
    double cur=score(), lb=cur; int lk[256]; memcpy(lk,key,sizeof key);
    for(long it=0;it<iters;it++){
      double T=T0*pow(T1/T0,(double)it/iters);
      int a=rnd()%K; int olda=key[a]; int b=-1,oldb=0;
      if(homo){ key[a]=rnd()%26; if(key[a]==olda) continue; }
      else { int bb=rnd()%26; if(bb==a) continue;
        if(bb<K){ b=bb; oldb=key[b]; key[a]=oldb; key[b]=olda; }
        else { key[a]=ext[bb]; ext[bb]=olda; b=-2-bb; } }
      double ns=score();
      if(ns>=cur || exp((ns-cur)/T)*4294967296.0 > (double)(rnd()|0) ){ cur=ns; if(cur>lb){lb=cur;memcpy(lk,key,sizeof key);} }
      else { if(b<=-2){ int bb=-2-b; ext[bb]=key[a]; } key[a]=olda; if(b>=0) key[b]=oldb; }
    }
    // restore ext properly: not needed for output
    if(lb>best){best=lb;memcpy(bk,lk,sizeof lk);}
    memcpy(key,lk,sizeof lk);
    printf("r%d %.2f %.3f/ch : ",r,lb,lb/n);
    for(int i=0;i<n;i++){ if(ws[i]&&i>0)putchar(' '); putchar('A'+key[g[i]]); } printf("\n"); fflush(stdout);
  }
  memcpy(key,bk,sizeof bk);
  printf("BEST %.2f key:",best); for(int i=0;i<K;i++)printf(" %c=%c",symch[i],'A'+bk[i]); printf("\n");
}
