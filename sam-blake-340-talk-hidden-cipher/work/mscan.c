// multiset window scanner: stdin lines "SRC\tDOC\tTEXT"; report windows of N letters whose letter-count L1 distance to target <= TH
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>
#define N 286
static const char *T="iiaeheedocdicnieetydnwocpaibsfniaecdsgitleeoonlpaefghoisveiseauoriirheeyayvnrdellgeiaornpomtyeveicdfinhntviihnsumyhidtdyhuhiwaowtfunatporehecnhohiclnvsmndtdenfhdhyngeeucdhvlpechrosvcodsedotnyvdnwfoncrdnlagstebtrlglseeseoeeoelozraeayhoeedotsittlathetjuosalssplrsnnuoaloionnainsaizhtisidd";
int main(int argc,char**argv){
  int TH=argc>1?atoi(argv[1]):10;
  int tc[26]={0}; for(int i=0;i<N;i++) tc[T[i]-'a']++;
  size_t cap=1<<20; char *line=malloc(cap); char *buf=malloc(cap);
  long ndoc=0;
  while(1){
    ssize_t len=getline(&line,&cap,stdin); if(len<0)break;
    char *t1=strchr(line,'\t'); if(!t1)continue; char *t2=strchr(t1+1,'\t'); if(!t2)continue;
    *t1=0;*t2=0; char *txt=t2+1;
    size_t L=0; size_t tl=strlen(txt);
    if(tl+1>cap){} 
    char *b=malloc(tl+1);
    for(size_t i=0;i<tl;i++){unsigned char ch=txt[i]; if(isalpha(ch)&&ch<128) b[L++]=tolower(ch);}
    ndoc++;
    if(L>=N){
      int c[26]={0}; for(int i=0;i<N;i++)c[b[i]-'a']++;
      int d=0; for(int k=0;k<26;k++) d+=abs(c[k]-tc[k]);
      int best=1<<30; size_t bpos=0;
      for(size_t i=0;;i++){
        if(d<best){best=d;bpos=i;}
        if(i+N>=L)break;
        int a=b[i]-'a', z=b[i+N]-'a';
        d-=abs(c[a]-tc[a]); c[a]--; d+=abs(c[a]-tc[a]);
        d-=abs(c[z]-tc[z]); c[z]++; d+=abs(c[z]-tc[z]);
      }
      if(best<=TH){ printf("%d\t%s\t%s\t%.60s\n",best,line,t1+1,b+bpos); fflush(stdout);}
    }
    free(b);
  }
  fprintf(stderr,"docs %ld\n",ndoc);
}
