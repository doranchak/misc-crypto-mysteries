/* polysa.c - polyphonic substitution annealer: every plaintext letter is written as one cipher symbol,
   several letters share a symbol. Key = letter -> symbol. Score = beam-Viterbi best decoding under a
   27-char 4-gram LM. usage: polysa <lm.bin> <cipher.txt> <nsym> <restarts> <iters> [seed] [beam]
   cipher.txt: whitespace tokens: symbol ids 0..nsym-1, '|' = word boundary.
   Prints score, key (for each symbol the letters it carries) and best decoding. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
static float *lm; static int seq[8192]; static int n; static int NS; static int BEAM=64;
typedef struct { int a,b,c; double s; int bp; int let; } St;
static St *buf[8192]; static int cnt[8192];
static double viterbi(const int *key, char *out){
  /* candidates per symbol */
  int cand[64][27], nc[64]; memset(nc,0,sizeof nc);
  for(int L=0;L<26;L++){ int s=key[L]; cand[s][nc[s]++]=L; }
  for(int s=0;s<NS;s++) if(nc[s]==0) return -1e9;
  St cur[1024]; int ncur=1; cur[0].a=26;cur[0].b=26;cur[0].c=26;cur[0].s=0;cur[0].bp=-1;cur[0].let=26;
  for(int i=0;i<n;i++){
    int nn=0; static St tmp[1024*27];
    nn=0;
    for(int k=0;k<ncur;k++){
      St *p=&cur[k];
      if(seq[i]<0){ if(p->c==26){ tmp[nn]=*p; tmp[nn].bp=k; tmp[nn].let=-1; nn++; continue; }
        St q; q.a=p->b; q.b=p->c; q.c=26; q.s=p->s+lm[((p->a*27+p->b)*27+p->c)*27+26]; q.bp=k; q.let=26; tmp[nn++]=q; continue; }
      int s=seq[i];
      for(int j=0;j<nc[s];j++){ int d=cand[s][j];
        St q; q.a=p->b; q.b=p->c; q.c=d; q.s=p->s+lm[((p->a*27+p->b)*27+p->c)*27+d]; q.bp=k; q.let=d; tmp[nn++]=q; }
    }
    /* merge identical states (a,b,c), keep best */
    /* simple: sort by score desc, then dedupe by state among top */
    /* partial selection */
    int keep = nn<BEAM? nn: BEAM;
    for(int x=0;x<keep;x++){ int bi=x; for(int y=x+1;y<nn;y++) if(tmp[y].s>tmp[bi].s) bi=y; St t=tmp[x]; tmp[x]=tmp[bi]; tmp[bi]=t; }
    if(!buf[i]) buf[i]=malloc(sizeof(St)*1024);
    ncur=0;
    for(int x=0;x<keep;x++){ int dup=0; for(int y=0;y<ncur;y++) if(cur[y].a==tmp[x].a&&0){dup=1;break;}
      if(!dup){ buf[i][ncur]=tmp[x]; ncur++; } }
    memcpy(cur,buf[i],sizeof(St)*ncur); cnt[i]=ncur;
  }
  int bi=0; for(int k=1;k<ncur;k++) if(cur[k].s>cur[bi].s) bi=k;
  double best=cur[bi].s;
  if(out){ int pos=n; int k=bi; char tmpo[8192]; int m=0;
    for(int i=n-1;i>=0;i--){ St *p=&buf[i][k]; tmpo[m++]= p->let<0? 0 : (p->let==26?' ':'a'+p->let); k=p->bp; }
    int o=0; for(int i=m-1;i>=0;i--) if(tmpo[i]) out[o++]=tmpo[i]; out[o]=0; (void)pos; }
  return best;
}
static unsigned long long rs=88172645463325252ULL;
static unsigned long long xr(){ rs^=rs<<13; rs^=rs>>7; rs^=rs<<17; return rs; }
static double ur(){ return (xr()>>11)*(1.0/9007199254740992.0); }
int main(int argc,char**argv){
  FILE*f=fopen(argv[1],"rb"); lm=malloc(sizeof(float)*531441); if(fread(lm,4,531441,f)!=531441) return 1; fclose(f);
  f=fopen(argv[2],"r"); char tok[64]; n=0;
  while(fscanf(f,"%63s",tok)==1){ if(tok[0]=='|'){ if(n&&seq[n-1]>=0) seq[n++]=-1; } else seq[n++]=atoi(tok); }
  fclose(f); if(n&&seq[n-1]>=0) seq[n++]=-1;
  NS=atoi(argv[3]); int R=atoi(argv[4]); long IT=atol(argv[5]); if(argc>6) rs^=strtoull(argv[6],0,10)*2654435761ULL;
  if(argc>7) BEAM=atoi(argv[7]);
  int nsym=0; for(int i=0;i<n;i++) if(seq[i]>=0) nsym++;
  double T0=0.12*nsym/10.0;
  static char out[8192];
  for(int r=0;r<R;r++){
    int key[26]; for(int L=0;L<26;L++) key[L]= L<NS? L : xr()%NS;
    for(int L=25;L>0;L--){ int j=xr()%(L+1); int t=key[L]; key[L]=key[j]; key[j]=t; }
    double cur=viterbi(key,0), best=cur; int bk[26]; memcpy(bk,key,sizeof key);
    for(long it=0;it<IT;it++){
      double T=T0*(1.0-(double)it/IT)+0.05;
      int L=xr()%26, old=key[L], L2=-1;
      if(xr()%2){ key[L]=xr()%NS; if(key[L]==old) continue; }
      else { L2=xr()%26; if(key[L2]==old) continue; key[L]=key[L2]; key[L2]=old; }
      double s=viterbi(key,0);
      if(s>=cur || ur()<exp((s-cur)/T)){ cur=s; if(cur>best){best=cur; memcpy(bk,key,sizeof key);} }
      else { if(L2>=0){ key[L2]=key[L]; } key[L]=old; }
    }
    viterbi(bk,out);
    printf("%.2f %.4f ", best, best/nsym);
    for(int s=0;s<NS;s++){ printf("%d:",s); for(int L=0;L<26;L++) if(bk[L]==s) putchar('a'+L); putchar(' '); }
    printf("\n  %s\n", out); fflush(stdout);
  }
  return 0;
}
