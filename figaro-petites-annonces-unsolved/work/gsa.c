/* gsa.c - generic substitution annealer for Figaro notices.
   usage: gsa <lm.bin> <cipher.txt> <inj|hom> <restarts> <iters> [seed] [Tscale] [nullpen]
   cipher.txt tokens (whitespace separated):
     n      cipher symbol id (0..127)
     =x     fixed plaintext letter x (left unenciphered)
     |      word boundary
   mode inj: one-to-one symbol->letter; hom: many-to-one.
   nullpen (default 0 = off): if >0, symbols may also map to "null" (deleted) at that log-prob cost per occurrence.
   Output per restart: "score per_char  key" where key lists sym:letter for used syms ('_' = null). */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#define MAXN 20000
static float *lm; static int seq[MAXN]; static int n;
static int used[128], nused, usym[128], cnt[128];
static double nullpen = 0;
static double score(const int *key){
  double s=0; int a=26,b=26,c=26; int nn=0;
  for(int i=0;i<n;i++){
    int d;
    if(seq[i]==-1) d=26; else if(seq[i]<=-100) d=-(seq[i]+100); else { d=key[seq[i]]; if(d==27){ nn++; continue; } }
    if(d==26 && c==26) continue;
    s+=lm[((a*27+b)*27+c)*27+d]; a=b;b=c;c=d;
  }
  s+=lm[((a*27+b)*27+c)*27+26];
  return s - nn*nullpen;
}
static unsigned long long rs=88172645463325252ULL;
static unsigned long long xr(){ rs^=rs<<13; rs^=rs>>7; rs^=rs<<17; return rs; }
static double ur(){ return (xr()>>11)*(1.0/9007199254740992.0); }
int main(int argc,char**argv){
  if(argc<6){ fprintf(stderr,"usage\n"); return 1; }
  FILE*f=fopen(argv[1],"rb"); lm=malloc(sizeof(float)*531441); if(fread(lm,4,531441,f)!=531441) return 1; fclose(f);
  f=fopen(argv[2],"r"); char tok[64]; n=0;
  while(fscanf(f,"%63s",tok)==1 && n<MAXN-1){
    if(tok[0]=='|'){ if(n&&seq[n-1]!=-1) seq[n++]=-1; }
    else if(tok[0]=='='){ int L=tok[1]-'a'; if(L>=0&&L<26) seq[n++]=-100-L; }
    else { int v=atoi(tok); if(v<0||v>127) continue; seq[n++]=v; cnt[v]++; if(!used[v]){used[v]=1; usym[nused++]=v;} }
  }
  fclose(f);
  int hom = strcmp(argv[3],"hom")==0;
  int R=atoi(argv[4]); long IT=atol(argv[5]); if(argc>6) rs^=strtoull(argv[6],0,10)*2654435761ULL;
  double tsc = argc>7? atof(argv[7]) : 1.0;
  if(argc>8) nullpen = atof(argv[8]);
  int nsym=0; for(int i=0;i<n;i++) if(seq[i]>=0) nsym++;
  int nchar=0; for(int i=0;i<n;i++) if(seq[i]!=-1) nchar++;
  double T0 = tsc*0.12*nsym/10.0; if(T0<0.5) T0=0.5;
  int nlet = nullpen>0 ? 28 : 26;
  for(int r=0;r<R;r++){
    int key[128]; int perm[26];
    for(int i=0;i<26;i++) perm[i]=i;
    for(int i=25;i>0;i--){ int j=xr()%(i+1); int t=perm[i]; perm[i]=perm[j]; perm[j]=t; }
    for(int k=0;k<nused;k++) key[usym[k]] = hom? (int)(xr()%26) : perm[k%26];
    int spare[26]; int ns=0; if(!hom && nused<26) for(int k=nused;k<26;k++) spare[ns++]=perm[k];
    double cur=score(key), best=cur; int bk[128]; memcpy(bk,key,sizeof key);
    for(long it=0;it<IT;it++){
      double T = T0*(1.0-(double)it/IT)+0.05;
      int a=usym[xr()%nused]; int old=key[a];
      int b=-1, sp=-1;
      if(hom){ int L = xr()%nlet; if(L==26) L=27; if(L==old) continue; key[a]=L; }
      else {
        int choice = xr()% (nused + ns);
        if(choice < nused){ b=usym[choice]; if(b==a) continue; key[a]=key[b]; key[b]=old; }
        else { sp=choice-nused; key[a]=spare[sp]; spare[sp]=old; }
      }
      double s=score(key);
      if(s>=cur || ur()<exp((s-cur)/T)){ cur=s; if(cur>best){best=cur; memcpy(bk,key,sizeof key);} }
      else { if(hom) key[a]=old; else if(b>=0){ key[b]=key[a]; key[a]=old; } else { spare[sp]=key[a]; key[a]=old; } }
    }
    /* greedy polish */
    int improved=1; memcpy(key,bk,sizeof key); cur=best;
    while(improved){ improved=0;
      for(int k=0;k<nused;k++){ int a=usym[k];
        for(int L=0;L<(hom?nlet:26);L++){ int LL=(L==26?27:L); if(hom){ int o=key[a]; if(LL==o) continue; key[a]=LL; double s=score(key); if(s>cur+1e-9){cur=s; improved=1;} else key[a]=o; } } } }
    printf("%.3f %.4f ", cur, cur/(nchar+1));
    for(int k=0;k<nused;k++){ int a=usym[k]; int L=key[a]; printf("%d:%c ", a, L==27?'_':'a'+L); }
    putchar('\n'); fflush(stdout);
  }
  return 0;
}
