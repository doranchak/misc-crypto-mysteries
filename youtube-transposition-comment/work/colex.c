// Usage: colex quad.bin ct.txt minw maxw   (quad.bin from qbin.py; letters A-Z are read, the rest skipped)
// Exhaustive keyed columnar transposition, widths 2..maxw, both directions
// (decrypt = CT is columns read in key order; encrypt = apply columnar to CT),
// both column-read directions (top-down / bottom-up), complete or irregular grid.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static float *Q;
static char ct[512]; static int N;
typedef struct {float s; int w, mode; int key[16];} Res;
#define TOP 30
static Res top[TOP]; static int ntop=0;
static void addres(float s,int w,int mode,int*key){
  if(ntop<TOP){top[ntop].s=s;top[ntop].w=w;top[ntop].mode=mode;memcpy(top[ntop].key,key,w*sizeof(int));ntop++;return;}
  int mi=0; for(int i=1;i<TOP;i++) if(top[i].s<top[mi].s) mi=i;
  if(s>top[mi].s){top[mi].s=s;top[mi].w=w;top[mi].mode=mode;memcpy(top[mi].key,key,w*sizeof(int));}
}
static float score(const char*p){
  float s=0; int i0=(p[0]-65)*17576+(p[1]-65)*676+(p[2]-65)*26;
  for(int i=0;i+3<N;i++){ int id=((p[i]-65)*17576+(p[i+1]-65)*676+(p[i+2]-65)*26+(p[i+3]-65)); s+=Q[id]; }
  (void)i0; return s/(N-3);
}
// build permutation: pos[k] = index in the "column stream" of grid cell k (row-major)
static void decode(int w,int*key,int mode,char*out){
  // key[j] = column index read j-th
  int rows=(N+w-1)/w, full=N%w; if(full==0) full=w;
  int start[32], len[32], idx=0;
  for(int j=0;j<w;j++){int c=key[j]; len[c]=(c<full)?rows:rows-1; start[c]=idx; idx+=len[c];}
  // cell (r,c) -> stream index
  int k=0;
  for(int r=0;r<rows;r++) for(int c=0;c<w;c++){
    if(r>=len[c]) continue;
    int rr=(mode&2)? (len[c]-1-r) : r;
    int si=start[c]+rr;
    if(mode&1) out[si]=ct[k]; else out[k]=ct[si];
    k++;
  }
  out[N]=0;
}
int main(int argc,char**argv){
  FILE*f=fopen(argv[1],"rb"); Q=malloc(sizeof(float)*456976); fread(Q,4,456976,f); fclose(f);
  f=fopen(argv[2],"r"); int ch; N=0; while((ch=fgetc(f))!=EOF && N<500) if(ch>='A'&&ch<='Z') ct[N++]=ch; ct[N]=0; fclose(f);
  int minw=atoi(argv[3]), maxw=atoi(argv[4]);
  char out[512];
  for(int w=minw;w<=maxw;w++){
    int key[16],c[16]; for(int i=0;i<w;i++){key[i]=i;c[i]=0;}
    float best=-99;
    // Heap's algorithm
    for(int mode=0;mode<4;mode++){decode(w,key,mode,out);float s=score(out);addres(s,w,mode,key);if(s>best)best=s;}
    int i=0;
    while(i<w){
      if(c[i]<i){ if(i%2==0){int t=key[0];key[0]=key[i];key[i]=t;} else {int t=key[c[i]];key[c[i]]=key[i];key[i]=t;}
        for(int mode=0;mode<4;mode++){decode(w,key,mode,out);float s=score(out);addres(s,w,mode,key);if(s>best)best=s;}
        c[i]++; i=0;
      } else { c[i]=0; i++; }
    }
    fprintf(stderr,"w=%d best %.3f\n",w,best);
  }
  // sort
  for(int a=0;a<ntop;a++) for(int b=a+1;b<ntop;b++) if(top[b].s>top[a].s){Res t=top[a];top[a]=top[b];top[b]=t;}
  for(int a=0;a<ntop;a++){ printf("%.3f w=%d mode=%d key=",top[a].s,top[a].w,top[a].mode); for(int j=0;j<top[a].w;j++) printf("%d,",top[a].key[j]); printf("\n"); }
}
