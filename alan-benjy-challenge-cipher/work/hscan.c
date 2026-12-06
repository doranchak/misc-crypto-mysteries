// Scan text documents (SRC \t DOC \t TEXT lines on stdin) for windows consistent with a homophonic cipher.
// For each cipher segment, every pair of consecutive occurrences of a symbol inside the segment must
// map to the same plaintext letter. Report windows whose violation count is at most frac*pairs.
// usage: hscan ctfile frac minpairs
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>
#include <math.h>
#define MAXN 1024
int N, ct[MAXN];
typedef struct { int s0, L, np, thr; int a[MAXN], b[MAXN]; } Seg;
Seg segs[32]; int nseg=0;
static char *line=NULL; static size_t cap=0;
static unsigned char *T=NULL; static size_t Tcap=0;
void addseg(int s0,int L,double frac,int minp){
  Seg *s=&segs[nseg]; s->s0=s0; s->L=L; s->np=0;
  int last[100000]; memset(last,-1,sizeof(last));
  for(int i=s0;i<s0+L;i++){ int x=ct[i]; if(last[x]>=0){ s->a[s->np]=last[x]-s0; s->b[s->np]=i-s0; s->np++; } last[x]=i; }
  s->thr=(int)(frac*s->np);
  if(s->np>=minp){ fprintf(stderr,"seg %d..%d pairs %d thr %d\n",s0,s0+L,s->np,s->thr); nseg++; }
}
int main(int argc,char**argv){
  FILE*f=fopen(argv[1],"r"); int x; N=0; while(fscanf(f,"%d",&x)==1) ct[N++]=x; fclose(f);
  double frac=atof(argv[2]); int minp=atoi(argv[3]);
  addseg(0,N,frac,minp);
  addseg(0,N/2,frac,minp); addseg(N/2,N-N/2,frac,minp);
  for(int q=0;q<4;q++) addseg(q*N/4,N/4,frac,minp);
  for(int q=0;q<3;q++) addseg(N/8+q*N/4,N/4,frac,minp);
  ssize_t len;
  while((len=getline(&line,&cap,stdin))>0){
    char *t1=strchr(line,'\t'); if(!t1) continue; char *t2=strchr(t1+1,'\t'); if(!t2) continue;
    *t1=0; *t2=0; char *src=line, *doc=t1+1, *txt=t2+1;
    size_t tl=strlen(txt); if(tl+1>Tcap){ Tcap=tl+1; T=realloc(T,Tcap); }
    size_t n=0; for(size_t i=0;i<tl;i++){ unsigned char c=txt[i]; if(c>='a'&&c<='z') T[n++]=c-32; else if(c>='A'&&c<='Z') T[n++]=c; }
    for(int s=0;s<nseg;s++){
      Seg *S=&segs[s]; if((size_t)S->L>n) continue;
      for(size_t t=0;t+S->L<=n;t++){
        unsigned char *w=T+t; int v=0, k;
        for(k=0;k<S->np;k++){ if(w[S->a[k]]!=w[S->b[k]]){ if(++v>S->thr) break; } }
        if(k==S->np){ int cnt[26]={0}; for(int q=0;q<S->L;q++) cnt[w[q]-'A']++; double ic=0; for(int q=0;q<26;q++) ic+=(double)cnt[q]*(cnt[q]-1); ic/=(double)S->L*(S->L-1);
          double m=S->np-v, z=(m-S->np*ic)/sqrt(S->np*ic*(1-ic)+1e-9);
          if(ic<0.10) printf("%s\t%s\tseg%d\t%d..%d\toff %zu\tviol %d/%d\tic %.4f\tz %.1f\n",src,doc,s,S->s0,S->s0+S->L,t,v,S->np,ic,z); }
      }
    }
  }
  return 0;
}
