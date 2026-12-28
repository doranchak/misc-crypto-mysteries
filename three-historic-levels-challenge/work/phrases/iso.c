// find word sequences (vocab) of total length 36 whose letter-equality pattern equals the key's (isomorph)
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define MAXN 1500000
int ch[MAXN][26]; float term[MAXN]; int nn=1;
int k[36]={0,5,16,4,16,0,18,18,12,13,14,7,21,22,19,4,2,8,1,18,23,6,16,12,6,5,7,10,17,13,12,23,17,1,11,10};
int v2l[26], l2v[26]; char out[80]; int ol; long nsol=0; float wlp[40]; int wcount;
float bestsc=-1e9;
void dfs(int i, int node, float sc, int nw){
  if(i==36){ if(node==0){ nsol++; if(nsol<=200000){ printf("%.2f %d %s\n", sc, nw, out); } } return; }
  int v=k[i];
  for(int x=0;x<26;x++){
    int c=ch[node][x]; if(!c) continue;
    int setv=0, setl=0;
    if(v2l[v]>=0){ if(v2l[v]!=x) continue; } else { if(l2v[x]>=0) continue; v2l[v]=x; l2v[x]=v; setv=1; }
    out[ol++]='a'+x; out[ol]=0;
    // continue word
    dfs(i+1, c, sc, nw);
    // end word here
    if(term[c]>-1e8){ out[ol++]=' '; out[ol]=0; dfs(i+1, 0, sc+term[c], nw+1); ol--; out[ol]=0; }
    ol--; out[ol]=0;
    if(setv){ v2l[v]=-1; l2v[x]=-1; }
  }
}
int main(int argc,char**argv){
  memset(ch,0,sizeof ch); for(int i=0;i<MAXN;i++) term[i]=-1e9;
  FILE*f=fopen(argv[1],"r"); char w[64]; float lp; int maxw=atoi(argv[2]);
  while(fscanf(f,"%63s %f",w,&lp)==2){ if(--maxw<0) break; int n=0; for(char*p=w;*p;p++){ int x=*p-'a'; if(!ch[n][x]) ch[n][x]=nn++; n=ch[n][x]; } if(lp>term[n]) term[n]=lp; }
  for(int i=0;i<26;i++){ v2l[i]=-1; l2v[i]=-1; }
  dfs(0,0,0,0); fprintf(stderr,"solutions %ld\n",nsol);
}
