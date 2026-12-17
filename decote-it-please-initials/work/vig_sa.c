// SA over periodic Vigenere (mode 0) / Beaufort (mode 1) keys; prints best score+key per period, plus shuffled-null best
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
float Q[456976];
int n; int ct[400];
double score(int *key,int per,int mode,int *c){
  int p[400]; for(int i=0;i<n;i++){int k=key[i%per]; p[i]= mode==0 ? (c[i]-k+26)%26 : (k-c[i]+26)%26;}
  double s=0; for(int i=0;i<n-3;i++) s+=Q[((p[i]*26+p[i+1])*26+p[i+2])*26+p[i+3]];
  return s/(n-3);
}
double run(int per,int mode,int *c,int *bestkey,int restarts,int iters){
  double best=-99; int key[64];
  for(int r=0;r<restarts;r++){
    for(int i=0;i<per;i++) key[i]=rand()%26;
    double s=score(key,per,mode,c);
    for(int it=0;it<iters;it++){
      double T=0.08*(1.0-(double)it/iters)+0.002;
      int i=rand()%per, old=key[i]; key[i]=rand()%26;
      double s2=score(key,per,mode,c);
      if(s2>=s || exp((s2-s)/T)>(double)rand()/RAND_MAX) s=s2; else key[i]=old;
      if(s>best){best=s; memcpy(bestkey,key,sizeof(int)*per);}
    }
  }
  return best;
}
int main(int argc,char**argv){
  FILE*f=fopen(argv[1],"rb"); fread(Q,4,456976,f); fclose(f);
  char *s=argv[2]; n=strlen(s); for(int i=0;i<n;i++) ct[i]=s[i]-'A';
  int maxper=atoi(argv[3]); srand(12345);
  int sh[400]; memcpy(sh,ct,sizeof(int)*n);
  for(int i=n-1;i>0;i--){int j=rand()%(i+1);int t=sh[i];sh[i]=sh[j];sh[j]=t;}
  for(int per=1;per<=maxper;per++) for(int mode=0;mode<2;mode++){
    int bk[64],nk[64];
    double b=run(per,mode,ct,bk,20,20000);
    double nb=run(per,mode,sh,nk,20,20000);
    printf("per %2d %s best %.3f null %.3f key ",per,mode?"beau":"vig ",b,nb);
    for(int i=0;i<per;i++) putchar('A'+bk[i]); putchar('\n'); fflush(stdout);
  }
}
