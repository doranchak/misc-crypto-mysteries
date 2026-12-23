/* Simulated-annealing solver on a dense 5-gram byte table.
   usage: masc table A(26|27) mode(masc|vigP|beaP) restarts iters < lines "id TEXT" ('_' = space when A=27)
   prints: id score/gram plaintext */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
static unsigned char*T; static int A; static unsigned long long s=88172645463325252ULL;
static inline unsigned rnd(void){s^=s<<13;s^=s>>7;s^=s<<17;return (unsigned)(s>>11);}
static inline double u01(void){return (rnd()&0xFFFFFF)/16777216.0;}
static long sc(const int*p,int n){long t=0;for(int i=0;i+5<=n;i++){long k=p[i];for(int j=1;j<5;j++)k=k*A+p[i+j];t+=T[k];}return t;}
int main(int c,char**v){A=atoi(v[2]);long sz=1;for(int i=0;i<5;i++)sz*=A;T=malloc(sz);FILE*f=fopen(v[1],"rb");if(fread(T,1,sz,f)!=sz)return 1;
 int per=0,bea=0;if(!strncmp(v[3],"vig",3))per=atoi(v[3]+3);if(!strncmp(v[3],"bea",3)){per=atoi(v[3]+3);bea=1;}
 int R=atoi(v[4]),I=atoi(v[5]);static char id[256],tx[4096];
 while(scanf("%255s %4095s",id,tx)==2){int n=strlen(tx),x[4096],p[4096],k[64],bk[64];long best=-1;
  for(int i=0;i<n;i++)x[i]=tx[i]=='_'?26:tx[i]-'A';
  int K=per?per:26;
  #define DEC for(int i=0,q=0;i<n;i++){if(x[i]==26)p[i]=26;else if(!per)p[i]=k[x[i]];else{int kk=k[q++%per];p[i]=bea?(kk-x[i]+26)%26:(x[i]-kk+26)%26;}}
  for(int r=0;r<R;r++){if(per)for(int i=0;i<K;i++)k[i]=rnd()%26;else{for(int i=0;i<26;i++)k[i]=i;for(int i=25;i>0;i--){int j=rnd()%(i+1),t=k[i];k[i]=k[j];k[j]=t;}}
   DEC long cur=sc(p,n);double t0=3.0*n,t1=0.15*n;if(t0<100)t0=100;
   for(int it=0;it<I;it++){double t=t0*pow(t1/t0,(double)it/I);int a=rnd()%K,b=0,old=k[a];if(per)k[a]=rnd()%26;else{b=rnd()%26;int q=k[a];k[a]=k[b];k[b]=q;}
    DEC long ns=sc(p,n);if(ns>=cur||u01()<exp((ns-cur)/t)){cur=ns;if(cur>best){best=cur;memcpy(bk,k,sizeof k);}}else{if(per)k[a]=old;else{int q=k[a];k[a]=k[b];k[b]=q;}}}}
  memcpy(k,bk,sizeof k);DEC printf("%s %.3f ",id,(double)best/(n-4));for(int i=0;i<n;i++)putchar(p[i]==26?'_':'A'+p[i]);putchar('\n');fflush(stdout);}
}
