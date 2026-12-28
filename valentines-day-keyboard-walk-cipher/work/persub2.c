#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
static float *LM; int n; int L[8192], C[8192];
int key[4][26]; int fixedcol[4];
static unsigned long long rs=88172645463325252ULL;
static inline unsigned rnd(){ rs^=rs<<13; rs^=rs>>7; rs^=rs<<17; return (unsigned)rs; }
double score(){ int a=26,b=26,c=26,d=26; double s=0;
  for(int i=0;i<n;i++){ int e=L[i]<0?26:key[C[i]][L[i]]; s+=LM[(((a*27+b)*27+c)*27+d)*27+e]; a=b;b=c;c=d;d=e; }
  return s+LM[(((a*27+b)*27+c)*27+d)*27+26]; }
int main(int argc,char**argv){
  FILE*f=fopen(argv[1],"r"); int x,y; n=0; while(fscanf(f,"%d %d",&x,&y)==2){L[n]=x;C[n]=y;n++;} fclose(f);
  size_t sz=27UL*27*27*27*27; LM=malloc(sz*4); f=fopen(argv[2],"rb"); fread(LM,4,sz,f); fclose(f);
  // fixed columns from argv[3]: 4 strings (c->p) ; '-' means free
  for(int j=0;j<4;j++){ const char*s=argv[3+j]; if(s[0]=='-'){fixedcol[j]=0; for(int i=0;i<26;i++)key[j][i]=i;} else {fixedcol[j]=1; for(int i=0;i<26;i++) key[j][i]=s[i]-'A';} }
  int R=atoi(argv[7]); long IT=atol(argv[8]); int bij=atoi(argv[9]);
  double gb=-1e18; int gk[4][26];
  for(int r=0;r<R;r++){
    for(int j=0;j<4;j++) if(!fixedcol[j]){ for(int i=0;i<26;i++) key[j][i]=i; for(int i=25;i>0;i--){int k=rnd()%(i+1);int t=key[j][i];key[j][i]=key[j][k];key[j][k]=t;} }
    double cur=score(),best=cur; int bk[4][26]; memcpy(bk,key,sizeof key);
    for(long it=0;it<IT;it++){ double T=6*pow(0.3/6,(double)it/IT);
      int j; do j=rnd()%4; while(fixedcol[j]);
      int a=rnd()%26,b=rnd()%26; int old=key[j][a];
      if(bij){ if(a==b)continue; int t=key[j][a];key[j][a]=key[j][b];key[j][b]=t; } else key[j][a]=b;
      double s=score();
      if(s>=cur||exp((s-cur)/T)>rnd()/4294967296.0){cur=s;if(cur>best){best=cur;memcpy(bk,key,sizeof key);}}
      else { if(bij){int t=key[j][a];key[j][a]=key[j][b];key[j][b]=t;} else key[j][a]=old; } }
    if(best>gb){gb=best;memcpy(gk,bk,sizeof key);} }
  memcpy(key,gk,sizeof key); printf("BEST %.2f\n",score());
  for(int i=0;i<n;i++) putchar(L[i]<0?' ':'A'+key[C[i]][L[i]]); putchar('\n');
  for(int j=0;j<4;j++){ for(int i=0;i<26;i++) putchar('A'+key[j][i]); putchar('\n'); }
}
