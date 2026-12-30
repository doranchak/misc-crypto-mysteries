// hill-climb injective monoalphabetic substitution (plaintext slots 0..25 letters, 26.. wild) using 5-gram table
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <math.h>
#include <unistd.h>
float *T;
int n; int ct[2000]; int nsym; char symch[64];
int perm[64]; // symbol -> slot
static inline int score(int *pt){
  int s=0;
  for(int i=0;i+4<n;i++){
    int a=pt[i],b=pt[i+1],c=pt[i+2],d=pt[i+3],e=pt[i+4];
    if((a|b|c|d|e)>=26 && (a>=26||b>=26||c>=26||d>=26||e>=26)) { continue; }
    s+=(int)T[(((a*26+b)*26+c)*26+d)*26+e];
  }
  return s;
}
int main(int argc,char**argv){
  FILE*f=fopen("five.bin","rb"); T=malloc(sizeof(float)*11881376); fread(T,4,11881376,f); fclose(f);
  char *s=argv[1]; int restarts=atoi(argv[2]); int iters=atoi(argv[3]);
  n=strlen(s); nsym=0;
  for(int i=0;i<n;i++){ int k=-1; for(int j=0;j<nsym;j++) if(symch[j]==s[i]) k=j; if(k<0){k=nsym; symch[nsym++]=s[i];} ct[i]=k; }
  srand(time(0)+getpid()*7919);
  int best=-1; int bestmap[64]; int pt[2000];
  int NS=nsym<26?26:nsym+4;
  for(int r=0;r<restarts;r++){
    int slots[64]; for(int j=0;j<NS;j++) slots[j]=j;
    for(int j=NS-1;j>0;j--){int k=rand()%(j+1); int t=slots[j];slots[j]=slots[k];slots[k]=t;}
    // slots[0..nsym-1] used by symbols; slots[nsym..NS-1] free
    int cur;
    for(int i=0;i<n;i++) pt[i]=slots[ct[i]]; cur=score(pt);
    for(int it=0;it<iters;it++){
      double temp=25.0*(1.0-(double)it/iters)+0.01;
      int a=rand()%nsym, b=rand()%NS; if(a==b) continue;
      int t=slots[a]; slots[a]=slots[b]; slots[b]=t;
      for(int i=0;i<n;i++) pt[i]=slots[ct[i]];
      int sc=score(pt);
      if(sc>=cur || (double)rand()/RAND_MAX < exp((sc-cur)/temp)) cur=sc;
      else { t=slots[a]; slots[a]=slots[b]; slots[b]=t; }
    }
    for(int i=0;i<n;i++) pt[i]=slots[ct[i]]; cur=score(pt);
    if(cur>best){ best=cur; memcpy(bestmap,slots,sizeof(slots));
      printf("score %d: ",best); for(int i=0;i<n;i++) putchar(pt[i]<26?'A'+pt[i]:'#'); printf("\n"); fflush(stdout);}
  }
  for(int j=0;j<nsym;j++) printf("%c->%c ",symch[j],bestmap[j]<26?'A'+bestmap[j]:'#'); printf("\n");
}
