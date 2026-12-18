// Exact crib test over all triples (A,B,C) of the permutation library: PT[k] = CT[A[B[C[k]]]].
// X = CT[A][B]; crib at p means X[C[p+j]] = crib[j]. Index (C[p],C[p+1]) -> (C,p) list.
// usage: triples perms.bin nperms text crib nthreads
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <pthread.h>
#define N 286
static unsigned short*P; static int NP,NT,L; static char T[N+1]; static const char*C;
static int *head, *nxt; static int *eC, *eP; // linked lists by key u*N+v
static long tot=0; static pthread_mutex_t mu=PTHREAD_MUTEX_INITIALIZER;
static void*work(void*a){ long id=(long)a; char X[N]; int pd[N],pn[N]; 
  for(int i=id;i<NP;i+=NT){ unsigned short*A=P+(long)i*N;
    for(int j=0;j<NP;j++){ unsigned short*B=P+(long)j*N;
      int nd=0,nn=0; for(int k=0;k<N;k++){ char ch=T[A[B[k]]]; X[k]=ch; if(ch==C[0]) pd[nd++]=k; else if(ch==C[1]) pn[nn++]=k; }
      for(int u=0;u<nd;u++) for(int v=0;v<nn;v++){ int key=pd[u]*N+pn[v];
        for(int e=head[key];e>=0;e=nxt[e]){ unsigned short*Cp=P+(long)eC[e]*N; int p=eP[e]; int m=2; while(m<L && X[Cp[p+m]]==C[m]) m++;
          if(m==L){ pthread_mutex_lock(&mu); tot++; printf("HIT A=%d B=%d C=%d p=%d\n",i,j,eC[e],p); fflush(stdout); pthread_mutex_unlock(&mu);} }
      }
    }}
  return 0; }
int main(int argc,char**argv){ FILE*f=fopen(argv[1],"rb"); NP=atoi(argv[2]); P=malloc((long)NP*N*2); fread(P,2,(long)NP*N,f); fclose(f);
  strncpy(T,argv[3],N); C=argv[4]; L=strlen(C); NT=atoi(argv[5]);
  long ne=(long)NP*(N-L+1); head=malloc(sizeof(int)*N*N); for(int k=0;k<N*N;k++) head[k]=-1; nxt=malloc(sizeof(int)*ne); eC=malloc(sizeof(int)*ne); eP=malloc(sizeof(int)*ne);
  long e=0; for(int c=0;c<NP;c++) for(int p=0;p+L<=N;p++){ int key=P[(long)c*N+p]*N+P[(long)c*N+p+1]; eC[e]=c; eP[e]=p; nxt[e]=head[key]; head[key]=e; e++; }
  pthread_t th[64]; for(long t=0;t<NT;t++) pthread_create(&th[t],0,work,(void*)t); for(int t=0;t<NT;t++) pthread_join(th[t],0);
  printf("TOTAL %ld\n",tot); }
