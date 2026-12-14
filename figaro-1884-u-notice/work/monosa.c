/* Ciphertext-only mono-substitution SA with a 27-char 4-gram LM (word spaces kept).
   usage: monosa <lm.bin> <cipher.txt> <restarts> <iters> [seed]
   cipher.txt: one notice per line, "name<TAB>groups"; symbols 0-8 a-h j-n p r-t (o == 0).
   Prints best score and key (cipher symbol -> plain letter) for each restart. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
static const char *AL = "012345678abcdefghjklmnprst";
static float *lm; static int *seq; static int n;
static int symidx(int c){ if(c=='o') c='0'; const char*p=strchr(AL,c); return (p&&c)? (int)(p-AL) : -1; }
static double score(const int *key){
  double s=0; int a=26,b=26,c=26;
  for(int i=0;i<n;i++){ int d = seq[i]==26?26:key[seq[i]]; s+=lm[((a*27+b)*27+c)*27+d]; a=b;b=c;c=d; }
  return s;
}
static unsigned long long rs=88172645463325252ULL;
static unsigned long long xr(){ rs^=rs<<13; rs^=rs>>7; rs^=rs<<17; return rs; }
static double ur(){ return (xr()>>11)*(1.0/9007199254740992.0); }
int main(int argc,char**argv){
  FILE*f=fopen(argv[1],"rb"); lm=malloc(sizeof(float)*531441); fread(lm,4,531441,f); fclose(f);
  f=fopen(argv[2],"r"); seq=malloc(sizeof(int)*400000); n=0; char line[8192];
  while(fgets(line,sizeof line,f)){ char*t=strchr(line,'\t'); t=t?t+1:line;
    if(n && seq[n-1]!=26) seq[n++]=26;
    for(char*p=t;*p;p++){ if(*p==' '||*p=='\n'){ if(n&&seq[n-1]!=26) seq[n++]=26; } else { int k=symidx(*p); if(k>=0) seq[n++]=k; } } }
  fclose(f);
  int R=atoi(argv[3]); long IT=atol(argv[4]); if(argc>5) rs^=strtoull(argv[5],0,10)*2654435761ULL;
  int nsym=0; for(int i=0;i<n;i++) if(seq[i]!=26) nsym++;
  double T0 = 0.12*nsym/20.0;  /* scaled; tuned on controls */
  for(int r=0;r<R;r++){
    int key[26]; for(int i=0;i<26;i++) key[i]=i;
    for(int i=25;i>0;i--){ int j=xr()%(i+1); int t=key[i]; key[i]=key[j]; key[j]=t; }
    double cur=score(key), best=cur; int bk[26]; memcpy(bk,key,sizeof key);
    for(long it=0;it<IT;it++){
      double T = T0*(1.0-(double)it/IT)+1e-3;
      int i=xr()%26, j=xr()%26; if(i==j) continue;
      int t=key[i]; key[i]=key[j]; key[j]=t;
      double s=score(key);
      if(s>=cur || ur()<exp((s-cur)/T)){ cur=s; if(cur>best){best=cur; memcpy(bk,key,sizeof key);} }
      else { t=key[i]; key[i]=key[j]; key[j]=t; }
    }
    printf("%.2f ", best); for(int i=0;i<26;i++) putchar('a'+bk[i]); putchar('\n'); fflush(stdout);
  }
  return 0;
}
