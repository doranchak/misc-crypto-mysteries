#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
static float Q[456976];
static int n; static int seq[512];
static unsigned long long s=88172645463325252ULL;
static inline unsigned long long rnd(){ s^=s<<13; s^=s>>7; s^=s<<17; return s; }
static float score(int *key){
  int p[512]; for(int i=0;i<n;i++) p[i]=key[seq[i]];
  float t=0; for(int i=0;i+3<n;i++) t+=Q[((p[i]*26+p[i+1])*26+p[i+2])*26+p[i+3]];
  return t;
}
int main(int argc,char**argv){
  FILE*f=fopen("quad.bin","rb"); fread(Q,4,456976,f); fclose(f);
  // read sequence from argv[1] as comma-separated ints
  char*tok=strtok(argv[1],","); while(tok){ seq[n++]=atoi(tok); tok=strtok(NULL,","); }
  int restarts=atoi(argv[2]); int shuffle=argc>3?atoi(argv[3]):0;
  if(shuffle){ s^=(unsigned long long)shuffle*0x9E3779B97F4A7C15ULL; for(int i=n-1;i>0;i--){int j=rnd()%(i+1);int t=seq[i];seq[i]=seq[j];seq[j]=t;} }
  float best=-1e9; int bk[26];
  for(int r=0;r<restarts;r++){
    int key[26]; for(int i=0;i<26;i++) key[i]=i;
    for(int i=25;i>0;i--){int j=rnd()%(i+1);int t=key[i];key[i]=key[j];key[j]=t;}
    float cur=score(key);
    int stall=0;
    while(stall<3000){
      int a=rnd()%26,b=rnd()%26; if(a==b) continue;
      int t=key[a];key[a]=key[b];key[b]=t;
      float sc=score(key);
      if(sc>cur){cur=sc;stall=0;} else {t=key[a];key[a]=key[b];key[b]=t;stall++;}
    }
    if(cur>best){best=cur;memcpy(bk,key,sizeof bk);}
  }
  printf("%.2f ",best);
  for(int i=0;i<n;i++) putchar('A'+bk[seq[i]]);
  printf("\n");
}
