// try affine position permutations of text: plain[i] = cipher[(a*i+b) mod M] (and inverse), M in {N-1,N,N+1}
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
float *T; int N; int ct[2000];
static inline int sc(const int *pt){ int s=0; for(int i=0;i+4<N;i++){ int a=pt[i],b=pt[i+1],c=pt[i+2],d=pt[i+3],e=pt[i+4]; if(a>=26||b>=26||c>=26||d>=26||e>=26) continue; s+=(int)T[(((a*26+b)*26+c)*26+d)*26+e]; } return s; }
static int gcd(int a,int b){ while(b){int t=a%b;a=b;b=t;} return a; }
int main(int argc,char**argv){
  FILE*f=fopen("five.bin","rb"); T=malloc(sizeof(float)*11881376); fread(T,4,11881376,f); fclose(f);
  char*s=argv[1]; N=strlen(s); for(int i=0;i<N;i++) ct[i]=(s[i]>='A'&&s[i]<='Z')?s[i]-'A':26;
  int best[8]={0}; int bM[8],ba[8],bb[8],bmode[8]; 
  for(int M=N-1;M<=N+1;M++){
    for(int a=1;a<M;a++){
      if(gcd(a,M)!=1) continue;
      for(int b=0;b<M;b++){
        for(int mode=0;mode<2;mode++){
          int pt[2000];
          for(int i=0;i<N;i++){
            int j=(int)(((long)a*i+b)%M);
            int src = (j<N)? j : -1;
            if(mode==0) pt[i]= src>=0? ct[src]:26;
            else pt[i]= src>=0? ct[N-1-src]:26;
          }
          int v=sc(pt);
          // keep top 8
          int pos=-1; for(int t=0;t<8;t++) if(v>best[t]){pos=t;break;}
          if(pos>=0){ for(int t=7;t>pos;t--){best[t]=best[t-1];bM[t]=bM[t-1];ba[t]=ba[t-1];bb[t]=bb[t-1];bmode[t]=bmode[t-1];} best[pos]=v;bM[pos]=M;ba[pos]=a;bb[pos]=b;bmode[pos]=mode; }
        }
      }
    }
  }
  for(int t=0;t<8;t++){ printf("%d M=%d a=%d b=%d mode=%d\n",best[t],bM[t],ba[t],bb[t],bmode[t]); }
  // print best text
  int M=bM[0],a=ba[0],b=bb[0],mode=bmode[0];
  for(int i=0;i<N;i++){ int j=(int)(((long)a*i+b)%M); int src=(j<N)?j:-1; int v= src<0?26: (mode==0?ct[src]:ct[N-1-src]); putchar(v<26?'A'+v:'#'); } printf("\n");
}
