// split key k (36) into a + b (mod 26) [with signs], a periodic with period d, both scored by Latin 4-gram LM
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
float L4[26*26*26*26], L3[26*26*26], L2[26*26], L1[26];
typedef struct { float s; unsigned char a[36], b[36]; } E;
int cmp(const void*x,const void*y){ float a=((E*)x)->s,b=((E*)y)->s; return a<b?1:a>b?-1:0; }
float lp(unsigned char*t,int i){ if(i==0) return L1[t[0]]; if(i==1) return L2[t[0]*26+t[1]]; if(i==2) return L3[(t[0]*26+t[1])*26+t[2]];
  return L4[((t[i-3]*26+t[i-2])*26+t[i-1])*26+t[i]]; }
int main(int argc,char**argv){
  FILE*f=fopen(argv[1],"rb"); fread(L4,4,26*26*26*26,f); fread(L3,4,26*26*26,f); fread(L2,4,676,f); fread(L1,4,26,f); fclose(f);
  int d=atoi(argv[2]), B=atoi(argv[3]); float wa=atof(argv[4]);
  int k[36]={0,5,16,4,16,0,18,18,12,13,14,7,21,22,19,4,2,8,1,18,23,6,16,12,6,5,7,10,17,13,12,23,17,1,11,10};
  if(argc>5) for(int i=0;i<36;i++) k[i]=argv[5][i]-'a';
  E *cur=malloc(sizeof(E)*B*26), *nx=malloc(sizeof(E)*B*26);
  for(int sg=0; sg<3; sg++) for(int c=0;c<26;c++){
    // sg0: k+c = a+b ; sg1: k+c = a-b ; sg2: k+c = b-a
    int n=1; cur[0].s=0;
    for(int i=0;i<36;i++){
      int m=0;
      for(int e=0;e<n;e++){
        int lo=0,hi=26; if(i>=d){ lo=cur[e].a[i-d]; hi=lo+1; }
        for(int x=lo;x<hi;x++){
          E*q=&nx[m++]; *q=cur[e]; q->a[i]=x; int kk=(k[i]+c)%26; int y;
          if(sg==0) y=(kk-x+26)%26; else if(sg==1) y=(x-kk+26)%26; else y=(kk+x)%26;
          q->b[i]=y; q->s+=lp(q->b,i); if(i<d) q->s+=wa*lp(q->a,i);
        }
      }
      qsort(nx,m,sizeof(E),cmp); n=m<B?m:B; E*t=cur;cur=nx;nx=t;
    }
    for(int e=0;e<3&&e<n;e++){ char sa[37],sb[37]; for(int i=0;i<36;i++){sa[i]='a'+cur[e].a[i]; sb[i]='a'+cur[e].b[i];} sa[d<36?d:36]=0; sb[36]=0;
      printf("%.2f d=%d sg=%d c=%d a=%s b=%s\n",cur[e].s,d,sg,c,sa,sb); }
  }
}
