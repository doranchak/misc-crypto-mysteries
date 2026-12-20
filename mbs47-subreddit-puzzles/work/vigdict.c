/* vigdict.c: dictionary attack for Vigenere / Beaufort / Variant with key = dictionary word (letters only), each combined with
   all 26 extra Caesar offsets, and autokey variants.  usage: vigdict CIPHERTEXT KEYFILE TOPN */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static float *Q; static int ct[2000], n;
typedef struct { double s; int mode, off; char key[64]; } R;
static R top[100]; static int ntop=0, TOPN;
static void push(double s,int mode,int off,const char*key){
  if(ntop<TOPN){ top[ntop].s=s; top[ntop].mode=mode; top[ntop].off=off; strncpy(top[ntop].key,key,63); ntop++; return; }
  int w=0; for(int i=1;i<ntop;i++) if(top[i].s<top[w].s) w=i;
  if(s>top[w].s){ top[w].s=s; top[w].mode=mode; top[w].off=off; strncpy(top[w].key,key,63); } }
int main(int argc,char**argv){
  TOPN=atoi(argv[3]); Q=malloc(4*456976); const char*qp=getenv("QUAD"); FILE*qf=fopen(qp?qp:"data/quad_en.f32","rb"); fread(Q,4,456976,qf); fclose(qf);
  char*s=argv[1]; n=0; for(;*s;s++){ char c=*s; if(c>='a'&&c<='z')c-=32; if(c>='A'&&c<='Z') ct[n++]=c-'A'; }
  FILE*kf=fopen(argv[2],"r"); char line[256]; int pt[2000];
  while(fgets(line,256,kf)){
    int k[64], kl=0; for(char*p=line;*p&&kl<64;p++){ char c=*p; if(c>='a'&&c<='z')c-=32; if(c>='A'&&c<='Z') k[kl++]=c-'A'; if(c=='\t') break; }
    if(kl<2) continue; line[strcspn(line,"\t\n")]=0;
    for(int mode=0;mode<6;mode++) for(int off=0;off<26;off++){
      for(int i=0;i<n;i++){
        int kk;
        if(mode<3) kk=k[i%kl]; else kk=(i<kl)?k[i]:pt[i-kl];
        kk=(kk+off)%26;
        int m=mode%3; int p= m==0 ? (ct[i]-kk+52)%26 : m==1 ? (kk-ct[i]+52)%26 : (ct[i]+kk)%26;
        pt[i]=p; }
      double sc=0; for(int i=0;i+3<n;i++) sc+=Q[((pt[i]*26+pt[i+1])*26+pt[i+2])*26+pt[i+3]];
      push(sc/(n-3),mode,off,line);
    }
  }
  for(int i=0;i<ntop;i++) for(int j=i+1;j<ntop;j++) if(top[j].s>top[i].s){ R t=top[i]; top[i]=top[j]; top[j]=t; }
  const char*mn[6]={"vig","beau","var","auto-vig","auto-beau","auto-var"};
  for(int i=0;i<ntop;i++) printf("%.3f %s off=%d key=%s\n",top[i].s,mn[top[i].mode],top[i].off,top[i].key);
}
