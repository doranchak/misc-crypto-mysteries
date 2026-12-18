// For each library permutation P, X[k]=CT[P[k]]; count crib placements with <=K distinct linear displacements.
// usage: kstep_perms perms.bin nperms text crib K nthreads
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <pthread.h>
#define N 286
static unsigned short*P; static int NP,K,NT,L; static char T[N+1]; static const char*C;
typedef struct {const char*X; int pos[32]; int steps[8]; int nst; long found; int posl[26][N]; int np[26]; int firstpos[32];} St;
static void dfs(St*s,int j){
  if(j==L){ if(s->found==0) memcpy(s->firstpos,s->pos,sizeof s->pos); s->found++; return; }
  int x=s->pos[j-1];
  for(int q=0;q<s->nst;q++){int y=x+s->steps[q]; if(y<0||y>=N) continue; if(s->X[y]!=C[j]) continue; int dup=0; for(int i=0;i<j;i++) if(s->pos[i]==y){dup=1;break;} if(dup) continue; s->pos[j]=y; dfs(s,j+1);} 
  if(s->nst<K){int c=C[j]-'a'; for(int w=0;w<s->np[c];w++){int y=s->posl[c][w]; int d=y-x; int kn=0; for(int q=0;q<s->nst;q++) if(s->steps[q]==d) kn=1; if(kn) continue; int dup=0; for(int i=0;i<j;i++) if(s->pos[i]==y){dup=1;break;} if(dup) continue; s->steps[s->nst++]=d; s->pos[j]=y; dfs(s,j+1); s->nst--; }}
}
static long tot=0; static pthread_mutex_t mu=PTHREAD_MUTEX_INITIALIZER;
static void*work(void*a){ long id=(long)a; St*s=malloc(sizeof(St)); char X[N+1]; X[N]=0; s->X=X;
  for(int i=id;i<NP;i+=NT){ for(int k=0;k<N;k++) X[k]=T[P[(long)i*N+k]]; memset(s->np,0,sizeof s->np); for(int k=0;k<N;k++){int c=X[k]-'a'; s->posl[c][s->np[c]++]=k;}
    s->found=0; s->nst=0; int c0=C[0]-'a'; for(int w=0;w<s->np[c0];w++){ s->pos[0]=s->posl[c0][w]; dfs(s,1);} 
    if(s->found){ pthread_mutex_lock(&mu); tot+=s->found; printf("perm %d found %ld first:",i,s->found); for(int q=0;q<L;q++) printf(" %d",s->firstpos[q]); printf("\n"); fflush(stdout); pthread_mutex_unlock(&mu);} }
  return 0; }
int main(int argc,char**argv){ FILE*f=fopen(argv[1],"rb"); NP=atoi(argv[2]); P=malloc((long)NP*N*2); fread(P,2,(long)NP*N,f); fclose(f);
  strncpy(T,argv[3],N); C=argv[4]; L=strlen(C); K=atoi(argv[5]); NT=atoi(argv[6]);
  pthread_t th[64]; for(long t=0;t<NT;t++) pthread_create(&th[t],0,work,(void*)t); for(int t=0;t<NT;t++) pthread_join(th[t],0);
  printf("TOTAL %ld\n",tot); }
