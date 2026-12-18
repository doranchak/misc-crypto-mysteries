// Crib placements whose successive CT displacements take at most K distinct values.
// usage: kstep <text> <crib> <K> <cyclic 0/1> [maxprint]
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static const char*T,*C; static int N,L,K,CYC,MAXP; static long nfound=0;
static int pos[64], steps[8], nst=0;
static void dfs(int j){
  if(j==L){ nfound++; if(nfound<=MAXP){ printf("pos:"); for(int i=0;i<L;i++) printf(" %d",pos[i]); printf("  steps:"); for(int i=0;i<nst;i++) printf(" %d",steps[i]); printf("\n");} return; }
  int x=pos[j-1];
  // existing steps
  for(int s=0;s<nst;s++){ int y=x+steps[s]; if(CYC){ y%=N; if(y<0) y+=N; } else if(y<0||y>=N) continue;
    if(T[y]==C[j]){ int dup=0; for(int i=0;i<j;i++) if(pos[i]==y){dup=1;break;} if(dup) continue; pos[j]=y; dfs(j+1);} }
  if(nst<K){
    for(int y=0;y<N;y++){ if(T[y]!=C[j]) continue; int d=y-x; if(CYC){ d%=N; if(d<0) d+=N; }
      int known=0; for(int s=0;s<nst;s++) if(steps[s]==d) known=1; if(known) continue;
      int dup=0; for(int i=0;i<j;i++) if(pos[i]==y){dup=1;break;} if(dup) continue;
      steps[nst++]=d; pos[j]=y; dfs(j+1); nst--; }
  }
}
int main(int argc,char**argv){ T=argv[1]; C=argv[2]; K=atoi(argv[3]); CYC=atoi(argv[4]); MAXP=argc>5?atoi(argv[5]):50;
  N=strlen(T); L=strlen(C);
  for(int x=0;x<N;x++) if(T[x]==C[0]){ pos[0]=x; dfs(1);} 
  printf("TOTAL %ld\n",nfound); }
