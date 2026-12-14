// Homophonic solver, score = word-aware 4-gram LM + W * sum(log P(word)) from a word-frequency list.
// usage: hsolve2 lm4.bin words.txt data.txt restarts iters seed W [T0 T1]
// words.txt: "word<TAB>count" lines (Norvig count_1w style). OOV word: log(10/(N*10^len)).
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#define HS (1<<18)
static float *LM; static int n,K,s[4000];
static char *hw[HS]; static float hp[HS]; static double NTOT;
static unsigned h(const char*w,int L){unsigned x=2166136261u;for(int i=0;i<L;i++){x^=(unsigned char)w[i];x*=16777619u;}return x&(HS-1);}
static float wlp(const char*w,int L){unsigned x=h(w,L);while(hw[x]){if((int)strlen(hw[x])==L&&!memcmp(hw[x],w,L))return hp[x];x=(x+1)&(HS-1);}return (float)(log(10.0/NTOT)-L*log(10.0));}
static unsigned long long rs; static inline unsigned rnd(void){rs^=rs<<13;rs^=rs>>7;rs^=rs<<17;return (unsigned)(rs>>11);}
static double W;
static double score(const int*k){
  static int b[8000]; static char wb[64]; int L=0; b[L++]=26; double t=0; int wl=0;
  for(int i=0;i<=n;i++){
    if(i==n||s[i]<0){ if(wl){ t+=W*wlp(wb,wl); wl=0; } if(i<n&&b[L-1]!=26) b[L++]=26; }
    else { b[L++]=k[s[i]]; if(wl<63) wb[wl++]='A'+k[s[i]]; }
  }
  if(b[L-1]!=26) b[L++]=26;
  for(int i=0;i+3<L;i++) t+=LM[((b[i]*27+b[i+1])*27+b[i+2])*27+b[i+3]];
  return t;
}
int main(int argc,char**argv){
  FILE*f=fopen(argv[1],"rb"); LM=malloc(sizeof(float)*531441); if(fread(LM,4,531441,f)!=531441)return 1; fclose(f);
  f=fopen(argv[2],"r"); char line[256]; static char ws[60000][40]; static double wc[60000]; int nw=0; NTOT=0;
  while(fgets(line,256,f)&&nw<60000){ char w[64]; double c; if(sscanf(line,"%63s %lf",w,&c)!=2)continue; for(char*p=w;*p;p++)*p=(*p>='a'&&*p<='z')?*p-32:*p; strncpy(ws[nw],w,39); wc[nw]=c; NTOT+=c; nw++; }
  fclose(f);
  for(int i=0;i<nw;i++){ int L=strlen(ws[i]); unsigned x=h(ws[i],L); while(hw[x]) x=(x+1)&(HS-1); hw[x]=ws[i]; hp[x]=(float)log(wc[i]/NTOT); }
  f=fopen(argv[3],"r"); if(fscanf(f,"%d %d",&n,&K)!=2)return 1; for(int i=0;i<n;i++) if(fscanf(f,"%d",&s[i])!=1)return 1; fclose(f);
  int R=atoi(argv[4]); long it=atol(argv[5]); rs=atoll(argv[6])*2654435761ULL+99991ULL; W=atof(argv[7]);
  double T0=argc>8?atof(argv[8]):8, T1=argc>9?atof(argv[9]):0.3;
  int key[64],best[64],gbest[64]; double gb=-1e18;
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
    printf("R %d %.2f ",r,bs); for(int i=0;i<K;i++) putchar('A'+best[i]); putchar('\n');
    if(bs>gb){gb=bs; memcpy(gbest,best,sizeof best);}
  }
  printf("BEST %.2f ",gb); for(int i=0;i<K;i++) putchar('A'+gbest[i]); putchar('\n');
  if(getenv("SCOREKEY")){ const char*k=getenv("SCOREKEY"); int kk[64]; for(int i=0;i<K;i++) kk[i]=k[i]-'A'; printf("KEYSCORE %.2f\n",score(kk)); }
  return 0;
}
