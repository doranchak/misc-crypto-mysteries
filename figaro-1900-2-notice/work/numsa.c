/* Number-cipher mono/homophonic substitution SA with a 27-char 4-gram LM.
   usage: numsa <lm.bin> <cipher.txt> <mode: inj|hom> <restarts> <iters> [seed] [T0]
   cipher.txt: whitespace-separated tokens; integers 1..63 are cipher symbols, '|' is a word boundary.
   Output per restart: score, then mapping "n=l" for used symbols, then the plaintext (with '_' for boundary). */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
static float *lm; static int seq[4096]; static int n;
static int used[64], nused; static int usym[64];
static double score(const int *key){
  double s=0; int a=26,b=26,c=26;
  for(int i=0;i<n;i++){ int d = seq[i]<0?26:key[seq[i]]; s+=lm[((a*27+b)*27+c)*27+d]; a=b;b=c;c=d; }
  s+=lm[((a*27+b)*27+c)*27+26];
  return s;
}
static unsigned long long rs=88172645463325252ULL;
static unsigned long long xr(){ rs^=rs<<13; rs^=rs>>7; rs^=rs<<17; return rs; }
static double ur(){ return (xr()>>11)*(1.0/9007199254740992.0); }
int main(int argc,char**argv){
  FILE*f=fopen(argv[1],"rb"); lm=malloc(sizeof(float)*531441); if(fread(lm,4,531441,f)!=531441) return 1; fclose(f);
  f=fopen(argv[2],"r"); char tok[64]; n=0;
  while(fscanf(f,"%63s",tok)==1){ if(tok[0]=='|'){ if(n&&seq[n-1]>=0) seq[n++]=-1; } else { int v=atoi(tok); seq[n++]=v; if(!used[v]){used[v]=1; usym[nused++]=v;} } }
  fclose(f);
  int hom = strcmp(argv[3],"hom")==0;
  int R=atoi(argv[4]); long IT=atol(argv[5]); if(argc>6) rs^=strtoull(argv[6],0,10)*2654435761ULL;
  int nsym=0; for(int i=0;i<n;i++) if(seq[i]>=0) nsym++;
  double T0 = argc>7? atof(argv[7]) : 0.12*nsym/10.0;
  for(int r=0;r<R;r++){
    int key[64]; int perm[26];
    for(int i=0;i<26;i++) perm[i]=i;
    for(int i=25;i>0;i--){ int j=xr()%(i+1); int t=perm[i]; perm[i]=perm[j]; perm[j]=t; }
    /* inj: symbols take perm[0..nused-1]; spare letters perm[nused..25] */
    for(int k=0;k<nused;k++) key[usym[k]] = hom? (int)(xr()%26) : perm[k];
    int spare[26]; int ns=0; if(!hom) for(int k=nused;k<26;k++) spare[ns++]=perm[k];
    double cur=score(key), best=cur; int bk[64]; memcpy(bk,key,sizeof key);
    for(long it=0;it<IT;it++){
      double T = T0*(1.0-(double)it/IT)+1e-3;
      int a=usym[xr()%nused]; int old=key[a]; int b=-1, sp=-1;
      if(hom){ key[a]=xr()%26; }
      else {
        if(ns>0 && (xr()&1)){ sp=xr()%ns; key[a]=spare[sp]; spare[sp]=old; }
        else { b=usym[xr()%nused]; if(b==a) continue; key[a]=key[b]; key[b]=old; }
      }
      double s=score(key);
      if(s>=cur || ur()<exp((s-cur)/T)){ cur=s; if(cur>best){best=cur; memcpy(bk,key,sizeof key);} }
      else { if(hom) key[a]=old; else if(sp>=0){ spare[sp]=key[a]; key[a]=old; } else { key[b]=key[a]; key[a]=old; } }
    }
    printf("%.3f\t", best);
    for(int k=0;k<nused;k++) printf("%d=%c ", usym[k], 'a'+bk[usym[k]]);
    printf("\t");
    for(int i=0;i<n;i++) putchar(seq[i]<0?'_':'a'+bk[seq[i]]);
    putchar('\n'); fflush(stdout);
  }
  return 0;
}
