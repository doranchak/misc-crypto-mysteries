// Cipher 66: offline brute force of lowercase strings against the published MD5 digest.
// usage: md5brute LEN NPROC PROCIDX   (splits on first character)
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <CommonCrypto/CommonDigest.h>
int main(int argc,char**argv){
  int L=atoi(argv[1]),np=atoi(argv[2]),pi=atoi(argv[3]);
  unsigned char tgt[16]; const char*h="15fbaa066a407be6ca5d86838b756d3d";
  for(int i=0;i<16;i++){unsigned v;sscanf(h+2*i,"%2x",&v);tgt[i]=v;}
  char s[16]; int d[16]; unsigned char out[16];
  for(int first=pi;first<26;first+=np){
    for(int i=0;i<L;i++)d[i]=0; d[0]=first;
    while(1){
      for(int i=0;i<L;i++)s[i]='a'+d[i];
      CC_MD5(s,L,out);
      if(out[0]==tgt[0]&&!memcmp(out,tgt,16)){s[L]=0;printf("FOUND %s\n",s);fflush(stdout);}
      int k=L-1; while(k>=1){ if(++d[k]<26)break; d[k]=0;k--; }
      if(k<1)break;
    }
  }
  return 0;
}
