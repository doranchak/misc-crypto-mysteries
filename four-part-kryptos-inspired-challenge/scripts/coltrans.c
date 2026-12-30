// columnar transposition solver: text of N chars, width w dividing N (regular). Try all/hill-climb permutations.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <math.h>
float *T; int N; int ct[2000];
static inline int sc(const int *pt){ int s=0; for(int i=0;i+4<N;i++){ int a=pt[i],b=pt[i+1],c=pt[i+2],d=pt[i+3],e=pt[i+4]; if(a>=26||b>=26||c>=26||d>=26||e>=26) continue; s+=(int)T[(((a*26+b)*26+c)*26+d)*26+e]; } return s; }
// decrypt: ciphertext = columns concatenated in order perm: chunk j (len L) is column perm[j]; plaintext row-major
static void dec(int w,const int*perm,int*pt){ int L=N/w; for(int j=0;j<w;j++){ int col=perm[j]; for(int r=0;r<L;r++) pt[r*w+col]=ct[j*L+r]; } }
int main(int argc,char**argv){
  FILE*f=fopen("five.bin","rb"); T=malloc(sizeof(float)*11881376); fread(T,4,11881376,f); fclose(f);
  char*s=argv[1]; N=strlen(s); for(int i=0;i<N;i++) ct[i]=(s[i]>='A'&&s[i]<='Z')?s[i]-'A':26;
  int wmin=atoi(argv[2]), wmax=atoi(argv[3]);
  srand(time(0));
  for(int w=wmin;w<=wmax;w++){
    if(N%w) continue;
    int perm[64]; int pt[2000]; int best=-1; int bperm[64];
    if(w<=8){
      // brute force via Heap's algorithm iterative (lexicographic)
      for(int i=0;i<w;i++) perm[i]=i;
      while(1){
        dec(w,perm,pt); int v=sc(pt); if(v>best){best=v; memcpy(bperm,perm,sizeof(perm));}
        int i=w-2; while(i>=0&&perm[i]>perm[i+1]) i--; if(i<0) break; int j=w-1; while(perm[j]<perm[i]) j--; int t=perm[i];perm[i]=perm[j];perm[j]=t; for(int a=i+1,b=w-1;a<b;a++,b--){t=perm[a];perm[a]=perm[b];perm[b]=t;}
      }
    } else {
      for(int r=0;r<400;r++){
        for(int i=0;i<w;i++) perm[i]=i; for(int i=w-1;i>0;i--){int j=rand()%(i+1);int t=perm[i];perm[i]=perm[j];perm[j]=t;}
        dec(w,perm,pt); int cur=sc(pt);
        for(int it=0;it<20000;it++){
          int a=rand()%w,b=rand()%w; if(a==b) continue; int t=perm[a];perm[a]=perm[b];perm[b]=t;
          dec(w,perm,pt); int v=sc(pt);
          if(v>=cur) cur=v; else { t=perm[a];perm[a]=perm[b];perm[b]=t; }
        }
        if(cur>best){best=cur; memcpy(bperm,perm,sizeof(perm));}
      }
    }
    dec(w,bperm,pt);
    printf("w=%d score=%d perm=",w,best); for(int i=0;i<w;i++) printf("%d ",bperm[i]); printf("\n  ");
    for(int i=0;i<N;i++) putchar(pt[i]<26?'A'+pt[i]:'#'); printf("\n"); fflush(stdout);
  }
}
