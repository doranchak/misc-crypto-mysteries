/* anamono.c: SA for monoalphabetic substitution + per-word anagram (word letters scrambled).
   Score = sum over cipher words of: if sorted(deciphered word) is an anagram key of a dictionary word -> len*(logfreq-12)/2
           else -3*len; plus 0.15 * unigram log-prob of letters.
   usage: anamono CIPHERTEXT RESTARTS ITERS SEED [fixed: e.g. "A=E,B=T"]   (dictionary: data/count_1w_top50k.txt top 30000) */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#define HS 262144
static char *hk[HS]; static double hv[HS];
static unsigned h(const char*s){ unsigned x=2166136261u; while(*s){ x^=(unsigned char)*s++; x*=16777619u; } return x&(HS-1); }
static void put(const char*k,double v){ unsigned i=h(k); while(hk[i]&&strcmp(hk[i],k)) i=(i+1)&(HS-1); if(!hk[i]){ hk[i]=strdup(k); hv[i]=v; } else if(v>hv[i]) hv[i]=v; }
static int get(const char*k,double*v){ unsigned i=h(k); while(hk[i]){ if(!strcmp(hk[i],k)){ *v=hv[i]; return 1;} i=(i+1)&(HS-1);} return 0; }
static int cmpc(const void*a,const void*b){ return *(char*)a-*(char*)b; }
static double EN[26]={8.2,1.5,2.8,4.3,12.7,2.2,2.0,6.1,7.0,0.15,0.77,4.0,2.4,6.7,7.5,1.9,0.095,6.0,6.3,9.1,2.8,0.98,2.4,0.15,2.0,0.074};
static char W[200][40]; static int nw;
static double score(const int*key){
  double s=0; char buf[40];
  for(int i=0;i<nw;i++){ int L=strlen(W[i]); for(int j=0;j<L;j++){ buf[j]='A'+key[W[i][j]-'A']; s+=0.15*log(EN[key[W[i][j]-'A']]/100);} buf[L]=0;
    if(!getenv("EXACT")) qsort(buf,L,1,cmpc); double v; if(get(buf,&v)) s+=L*(v-12.0)/2.0; else s-=3.0*L; }
  return s; }
int main(int argc,char**argv){
  FILE*f=fopen("data/count_1w_top50k.txt","r"); char w[100]; long long c; int n=0;
  while(fscanf(f,"%99s %lld",w,&c)==2 && n<30000){ n++; int L=strlen(w); for(int j=0;j<L;j++) w[j]-=32;
    if(L==1 && w[0]!='A' && w[0]!='I' && w[0]!='O') continue; if(!getenv("EXACT")) qsort(w,L,1,cmpc); put(w,log((double)c)); }
  fclose(f);
  char*ct=argv[1]; nw=0; int L=0;
  for(char*p=ct;;p++){ char ch=*p; if(ch>='a'&&ch<='z') ch-=32; if(ch>='A'&&ch<='Z'){ W[nw][L++]=ch; } else { if(L){ W[nw][L]=0; nw++; L=0; } if(!*p) break; } }
  int R=atoi(argv[2]); double T0=getenv("T0")?atof(getenv("T0")):4.0; long IT=atol(argv[3]); srand(atoi(argv[4]));
  int fixed[26]; for(int i=0;i<26;i++) fixed[i]=-1;
  if(argc>5){ for(char*p=argv[5];*p;){ if(p[1]=='='){ fixed[p[0]-'A']=p[2]-'A'; p+=3; if(*p==',') p++; } else break; } }
  double gb=-1e18; int gk[26];
  for(int r=0;r<R;r++){
    int key[26]; for(int i=0;i<26;i++) key[i]=i; for(int i=25;i>0;i--){ int j=rand()%(i+1); int t=key[i]; key[i]=key[j]; key[j]=t; }
    for(int i=0;i<26;i++) if(fixed[i]>=0){ int j; for(j=0;j<26;j++) if(key[j]==fixed[i]) break; int t=key[i]; key[i]=key[j]; key[j]=t; }
    double cur=score(key), best=cur; int bk[26]; memcpy(bk,key,sizeof key);
    for(long it=0;it<IT;it++){
      double T=T0*(1.0-(double)it/IT)+0.05;
      int a=rand()%26,b=rand()%26; if(a==b||fixed[a]>=0||fixed[b]>=0) continue;
      int t=key[a]; key[a]=key[b]; key[b]=t;
      double s=score(key);
      if(s>=cur || rand()/(RAND_MAX+1.0)<exp((s-cur)/T)){ cur=s; if(s>best){ best=s; memcpy(bk,key,sizeof key);} }
      else { t=key[a]; key[a]=key[b]; key[b]=t; }
    }
    if(best>gb){ gb=best; memcpy(gk,bk,sizeof bk); }
  }
  printf("%.1f\n",gb);
  for(int i=0;i<nw;i++){ for(int j=0;W[i][j];j++) putchar('A'+gk[W[i][j]-'A']); putchar(' '); } putchar('\n');
  for(int i=0;i<26;i++) printf("%c%c ",'A'+i,'A'+gk[i]); putchar('\n');
}
