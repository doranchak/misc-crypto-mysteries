// Apply compositions of library permutations to the CT and look for crib substrings.
// usage: comp CTFILE perms.bin NPERM depth(2|3) idxfile(or -) gramlen cribs...
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#define N 286
static short P[4000][N]; int np;
static uint64_t H[1<<16]; static int Hn;
static int G; // gram length
static void hadd(uint64_t k){unsigned h=(unsigned)((k*0x9E3779B97F4A7C15ULL)>>48); while(H[h]&&H[h]!=k) h=(h+1)&0xFFFF; H[h]=k;}
static int hhas(uint64_t k){unsigned h=(unsigned)((k*0x9E3779B97F4A7C15ULL)>>48); while(H[h]){ if(H[h]==k) return 1; h=(h+1)&0xFFFF;} return 0;}
static int check(const char*t,int*where){ // returns #zodiac + 10*(gram hits)
  int z=0,g=0; for(int i=0;i+6<=N;i++) if(t[i]=='z'&&!memcmp(t+i,"zodiac",6)) z++;
  uint64_t k=0; for(int i=0;i<N;i++){ k=k*32+(t[i]-'a'+1); if(G<12) k&=((uint64_t)1<<(5*G))-1; if(i>=G-1&&hhas(k)){g++; *where=i-G+1;} }
  return z+10*g;
}
int main(int argc,char**argv){
  char ct[N+1]; FILE*f=fopen(argv[1],"r"); int c,n=0; while((c=fgetc(f))!=EOF&&n<N) if(c>='a'&&c<='z') ct[n++]=c; else if(c>='A'&&c<='Z') ct[n++]=c+32; ct[N]=0; fclose(f);
  f=fopen(argv[2],"rb"); np=fread(P,sizeof(short)*N,4000,f); fclose(f);
  int depth=atoi(argv[4]); int idx[4000],ni=0;
  if(strcmp(argv[5],"-")){ f=fopen(argv[5],"rb"); ni=fread(idx,4,4000,f); fclose(f);} else {ni=np; for(int i=0;i<np;i++) idx[i]=i;}
  G=atoi(argv[6]);
  for(int a=7;a<argc;a++){ const char*w=argv[a]; int L=strlen(w); for(int s=0;s+G<=L;s++){ uint64_t k=0; for(int j=0;j<G;j++) k=k*32+(w[s+j]-'a'+1); hadd(k); Hn++; } }
  fprintf(stderr,"perms %d, using %d, depth %d, %d crib %d-grams\n",np,ni,depth,Hn,G);
  long hits=0;
  #pragma omp parallel for schedule(dynamic) reduction(+:hits)
  for(int a=0;a<ni;a++){ char t1[N+1],t2[N+1],t3[N+1]; t1[N]=t2[N]=t3[N]=0; int i=idx[a];
    for(int x=0;x<N;x++) t1[x]=ct[P[i][x]];
    for(int b=0;b<ni;b++){ int j=idx[b]; for(int x=0;x<N;x++) t2[x]=t1[P[j][x]];
      if(depth==2){ int w=-1; int r=check(t2,&w); if(r){hits++;
          #pragma omp critical
          printf("score %d  perms %d %d  @%d  %.40s\n",r,i,j,w,w>=0?t2+(w>5?w-5:0):t2);} }
      else for(int d=0;d<ni;d++){ int k=idx[d]; for(int x=0;x<N;x++) t3[x]=t2[P[k][x]];
          int w=-1; int r=check(t3,&w); if(r>=2){hits++;
          #pragma omp critical
          printf("score %d  perms %d %d %d  @%d  %.40s\n",r,i,j,k,w,w>=0?t3+(w>5?w-5:0):t3);} }
    }}
  fprintf(stderr,"total hits %ld\n",hits);
}
