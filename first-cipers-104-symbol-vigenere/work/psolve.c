// Periodic multi-alphabet substitution solver (word-aware).
// Each glyph occurrence i has symbol s[i] and group grp[i]; each group has its own injective map symbol->letter.
// Score = 4-gram LM (27 symbols, space=26) + WB * sum over words of word-score (dictionary log-freq, else penalty).
// usage: psolve data.txt restarts iters seed T0 T1 WB
// data.txt: "n G" then n lines "sym grp wordstart"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#define MAXN 2000
static float *LM; static int n,G; static int s[MAXN],grp[MAXN],ws[MAXN];
static int loc[MAXN]; static int m[16]; static int perm[16][26];
static unsigned long long rs;
static inline unsigned rnd(){ rs^=rs<<13; rs^=rs>>7; rs^=rs<<17; return (unsigned)(rs>>11); }
// dictionary hash
#define HS (1<<20)
static unsigned long long hkey[HS]; static float hval[HS];
static unsigned long long wkey(const char*w,int L){ unsigned long long h=1469598103934665603ULL; for(int i=0;i<L;i++){h^=(unsigned char)w[i]; h*=1099511628211ULL;} h^=L; return h?h:1; }
static void hput(unsigned long long k,float v){ unsigned i=k&(HS-1); while(hkey[i]&&hkey[i]!=k)i=(i+1)&(HS-1); hkey[i]=k; hval[i]=v; }
static float hget(unsigned long long k){ unsigned i=k&(HS-1); while(hkey[i]){ if(hkey[i]==k)return hval[i]; i=(i+1)&(HS-1);} return 1e9; }
static double WB=0; static float UNK=-12;
static char buf[MAXN*2];
static double score(){
  int L=0; buf[L++]=26;
  for(int i=0;i<n;i++){ if(ws[i]&&i>0)buf[L++]=26; buf[L++]=perm[grp[i]][loc[i]]; }
  buf[L++]=26;
  double sc=0;
  for(int i=0;i+3<L;i++) sc+=LM[(((buf[i]*27)+buf[i+1])*27+buf[i+2])*27+buf[i+3]];
  if(WB>0){ char w[64]; int wl=0; double ws_=0;
    for(int i=1;i<L;i++){ if(buf[i]==26){ if(wl){ float v=hget(wkey(w,wl)); ws_+= (v>1e8)? UNK*wl/4.0 : v; } wl=0; } else if(wl<63) w[wl++]='A'+buf[i]; }
    sc+=WB*ws_; }
  return sc;
}
int main(int argc,char**argv){
  FILE*f=fopen(argv[1],"r"); fscanf(f,"%d %d",&n,&G); for(int i=0;i<n;i++)fscanf(f,"%d %d %d",&s[i],&grp[i],&ws[i]); fclose(f);
  int restarts=atoi(argv[2]); long iters=atol(argv[3]); rs=atoll(argv[4])*2654435761ULL+88172645463325252ULL;
  double T0=atof(argv[5]),T1=atof(argv[6]); WB=atof(argv[7]);
  f=fopen("lm4.bin","rb"); LM=malloc(27*27*27*27*sizeof(float)); fread(LM,4,27*27*27*27,f); fclose(f);
  if(WB>0){ FILE*d=fopen(getenv("DICT")?getenv("DICT"):"../../numecla-qwerty-row-cipher/work/count_1w_top50k.txt","r"); char w[128]; double c; double tot=0; int nw=0; static char W[60000][32]; static double CC[60000];
    while(nw<60000 && fscanf(d,"%127s %lf",w,&c)==2){ if(strlen(w)>30)continue; strcpy(W[nw],w); CC[nw]=c; tot+=c; nw++; }
    fclose(d);
    int maxw=getenv("MAXW")?atoi(getenv("MAXW")):30000;
    for(int i=0;i<nw&&i<maxw;i++){ int L=strlen(W[i]); for(int j=0;j<L;j++)W[i][j]&=~32; hput(wkey(W[i],L),(float)log(CC[i]/tot)); }
    UNK=getenv("UNK")?atof(getenv("UNK")):-14; }
  // local indices
  int symmap[16][256]; memset(symmap,-1,sizeof(symmap)); memset(m,0,sizeof(m));
  for(int i=0;i<n;i++){ if(symmap[grp[i]][s[i]]<0) symmap[grp[i]][s[i]]=m[grp[i]]++; loc[i]=symmap[grp[i]][s[i]]; }
  for(int g=0;g<G;g++) if(m[g]>26){ fprintf(stderr,"group %d has %d symbols >26\n",g,m[g]); return 1; }
  double best=-1e18; int bp[16][26];
  for(int r=0;r<restarts;r++){
    for(int g=0;g<G;g++){ for(int i=0;i<26;i++)perm[g][i]=i; for(int i=25;i>0;i--){int j=rnd()%(i+1);int t=perm[g][i];perm[g][i]=perm[g][j];perm[g][j]=t;} }
    double cur=score(); double rb=cur; int rp[16][26]; memcpy(rp,perm,sizeof(perm));
    for(long it=0;it<iters;it++){
      double temp=T0*pow(T1/T0,(double)it/iters);
      int g=rnd()%G; int a=rnd()%m[g]; int b=rnd()%26; if(a==b)continue;
      int t=perm[g][a];perm[g][a]=perm[g][b];perm[g][b]=t; double ns=score();
      if(ns>=cur || exp((ns-cur)/temp)>(rnd()%1000000)/1e6) { cur=ns; if(cur>rb){rb=cur;memcpy(rp,perm,sizeof(perm));} }
      else {t=perm[g][a];perm[g][a]=perm[g][b];perm[g][b]=t;}
    }
    // greedy polish
    memcpy(perm,rp,sizeof(perm)); cur=rb; int imp=1;
    while(imp){ imp=0; for(int g=0;g<G;g++)for(int a=0;a<m[g];a++)for(int b=0;b<26;b++){ if(a==b)continue; int t=perm[g][a];perm[g][a]=perm[g][b];perm[g][b]=t; double ns=score(); if(ns>cur+1e-9){cur=ns;imp=1;} else {t=perm[g][a];perm[g][a]=perm[g][b];perm[g][b]=t;} } }
    // print restart result
    printf("R %d %.3f ",r,cur);
    for(int i=0;i<n;i++){ if(ws[i]&&i>0)putchar(' '); putchar('A'+perm[grp[i]][loc[i]]); } putchar('\n');
    if(cur>best){best=cur;memcpy(bp,perm,sizeof(perm));}
  }
  printf("BEST %.3f ",best); for(int i=0;i<n;i++){ if(ws[i]&&i>0)putchar(' '); putchar('A'+bp[grp[i]][loc[i]]); } putchar('\n');
  return 0;
}
