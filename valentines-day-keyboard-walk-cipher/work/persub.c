// SA for periodic polyalphabetic substitution with independent alphabets.
// input: lines "c col" tokens: we read a prepared file: sequence of ints: letter 0-25 with col, or -1 for space.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
static float *LM; int n; int L[8192], C[8192]; int P;
int key[16][26]; // key[col][cipher] = plain
static unsigned long long rs=88172645463325252ULL;
static inline unsigned rnd(){ rs^=rs<<13; rs^=rs>>7; rs^=rs<<17; return (unsigned)rs; }
double score(){
  int a=26,b=26,c=26,d=26; double s=0;
  for(int i=0;i<n;i++){ int e = L[i]<0?26: key[C[i]][L[i]]; s+=LM[(((a*27+b)*27+c)*27+d)*27+e]; a=b;b=c;c=d;d=e; }
  s+=LM[(((a*27+b)*27+c)*27+d)*27+26];
  return s;
}
int main(int argc,char**argv){
  FILE*f=fopen(argv[1],"r"); n=0; int x,y; P=atoi(argv[3]); int R=atoi(argv[4]); long IT=atol(argv[5]); if(argc>6) for(int i=0;i<atoi(argv[6])*13;i++) rnd();
  while(fscanf(f,"%d %d",&x,&y)==2){ L[n]=x; C[n]=y; n++; } fclose(f);
  size_t sz=27UL*27*27*27*27; LM=malloc(sz*4); f=fopen(argv[2],"rb"); fread(LM,4,sz,f); fclose(f);
  double gbest=-1e18; int gkey[16][26];
  for(int r=0;r<R;r++){
    for(int j=0;j<P;j++){ for(int i=0;i<26;i++) key[j][i]=i; for(int i=25;i>0;i--){int k=rnd()%(i+1);int t=key[j][i];key[j][i]=key[j][k];key[j][k]=t;} }
    double cur=score(), best=cur; int bkey[16][26]; memcpy(bkey,key,sizeof(key));
    double T0=8, T1=0.3;
    for(long it=0;it<IT;it++){
      double T=T0*pow(T1/T0,(double)it/IT);
      int j=rnd()%P, a=rnd()%26, b=rnd()%26; if(a==b) continue;
      int t=key[j][a]; key[j][a]=key[j][b]; key[j][b]=t;
      double s=score();
      if(s>=cur || exp((s-cur)/T)>rnd()/4294967296.0){ cur=s; if(cur>best){best=cur;memcpy(bkey,key,sizeof(key));} }
      else { t=key[j][a]; key[j][a]=key[j][b]; key[j][b]=t; }
    }
    fprintf(stderr,"restart %d best %.1f\n",r,best);
    if(best>gbest){gbest=best;memcpy(gkey,bkey,sizeof(key));}
  }
  memcpy(key,gkey,sizeof(key));
  printf("BEST %.2f\n",score());
  for(int i=0;i<n;i++) putchar(L[i]<0?' ':'A'+key[C[i]][L[i]]); putchar('\n');
  for(int j=0;j<P;j++){ printf("col%d c->p: ",j); for(int i=0;i<26;i++) putchar('A'+key[j][i]); putchar('\n'); }
}
