// For every ordered pair (Pi,Pj) of the permutation library, X[k]=CT[Pi[Pj[k]]]; test the crib as
// a cyclic arithmetic progression in X (K=1: covers a third 1D-decimation step) and with <=2 cyclic steps (K=2).
// usage: pairs perms.bin nperms text crib nthreads
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <pthread.h>
#define N 286
static unsigned short *P; static int NP; static char T[N+1]; static const char*C; static int L; static int NT;
static long cnt1=0,cnt2=0; static pthread_mutex_t mu=PTHREAD_MUTEX_INITIALIZER;
static int k2(const char*X,int*posl[26],int*np){ // K<=2 cyclic: returns number of placements
  int c0=C[0]-'a',c1=C[1]-'a'; int hits=0;
  for(int u=0;u<np[c0];u++){int x0=posl[c0][u];
    for(int v=0;v<np[c1];v++){int x1=posl[c1][v]; int a=(x1-x0+N)%N;
      // dfs with stack: state (j,pos,b)
      int stj[64],stp[64],stb[64],sp=0; stj[0]=2;stp[0]=x1;stb[0]=-1;sp=1;
      while(sp){ sp--; int j=stj[sp],p=stp[sp],b=stb[sp];
        if(j==L){hits++;continue;}
        int y=(p+a)%N; if(X[y]==C[j]){stj[sp]=j+1;stp[sp]=y;stb[sp]=b;sp++;}
        if(b>=0){ int y2=(p+b)%N; if(b!=a && X[y2]==C[j]){stj[sp]=j+1;stp[sp]=y2;stb[sp]=b;sp++;} }
        else { int cj=C[j]-'a'; for(int w=0;w<np[cj];w++){int y2=posl[cj][w]; int bb=(y2-p+N)%N; if(bb==a) continue; if(sp<63){stj[sp]=j+1;stp[sp]=y2;stb[sp]=bb;sp++;}} }
      }
    }}
  return hits;
}
static void* work(void*arg){ long id=(long)arg; char X[N+1]; X[N]=0; int buf[26][N]; int *posl[26]; int np[26];
  for(int c=0;c<26;c++) posl[c]=buf[c];
  for(int i=id;i<NP;i+=NT){ unsigned short*Pi=P+(long)i*N;
    for(int j=0;j<NP;j++){ unsigned short*Pj=P+(long)j*N;
      for(int k=0;k<N;k++) X[k]=T[Pi[Pj[k]]];
      // K=1
      int h1=0;
      for(int s=1;s<N;s++) for(int x=0;x<N;x++){ if(X[x]!=C[0]) continue; int p=x,m=1; while(m<L){p+=s; if(p>=N)p-=N; if(X[p]!=C[m]) break; m++;} if(m==L){h1++; pthread_mutex_lock(&mu); printf("K1 %d %d step %d start %d\n",i,j,s,x); fflush(stdout); pthread_mutex_unlock(&mu);} }
      memset(np,0,sizeof np); for(int k=0;k<N;k++){int c=X[k]-'a'; posl[c][np[c]++]=k;}
      int h2=k2(X,posl,np);
      if(h1||h2){ pthread_mutex_lock(&mu); cnt1+=h1; cnt2+=h2; if(h2) printf("K2 %d %d hits %d\n",i,j,h2); fflush(stdout); pthread_mutex_unlock(&mu);} 
    }}
  return 0; }
int main(int argc,char**argv){ FILE*f=fopen(argv[1],"rb"); NP=atoi(argv[2]); P=malloc((long)NP*N*2); fread(P,2,(long)NP*N,f); fclose(f);
  strncpy(T,argv[3],N); C=argv[4]; L=strlen(C); NT=atoi(argv[5]);
  pthread_t th[64]; for(long t=0;t<NT;t++) pthread_create(&th[t],0,work,(void*)t); for(int t=0;t<NT;t++) pthread_join(th[t],0);
  printf("TOTAL K1 %ld K2 %ld\n",cnt1,cnt2); }
