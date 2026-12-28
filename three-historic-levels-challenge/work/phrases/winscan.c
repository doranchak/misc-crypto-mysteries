#include <stdio.h>
#include <stdlib.h>
float L4[26*26*26*26];
int main(int argc,char**argv){
  FILE*f=fopen(argv[1],"rb"); fread(L4,4,26*26*26*26,f); fclose(f);
  char fn[256]; sprintf(fn,"%s.let",argv[2]); f=fopen(fn,"rb"); fseek(f,0,2); long n=ftell(f); rewind(f); unsigned char*T=malloc(n); fread(T,1,n,f); fclose(f);
  sprintf(fn,"%s.ws",argv[2]); f=fopen(fn,"rb"); fseek(f,0,2); long nw=ftell(f)/4; rewind(f); int*WS=malloc(nw*4); fread(WS,4,nw,f); fclose(f);
  sprintf(fn,"%s.we",argv[2]); f=fopen(fn,"rb"); int*WE=malloc(nw*4); fread(WE,4,nw,f); fclose(f);
  float thr=atof(argv[3]);
  int k[36]={0,5,16,4,16,0,18,18,12,13,14,7,21,22,19,4,2,8,1,18,23,6,16,12,6,5,7,10,17,13,12,23,17,1,11,10};
  unsigned char a[36],b[36]; if(argc>4) for(int i=0;i<36;i++) k[i]=argv[4][i]-'a';
  for(long w=0; w<nw; w++){
    long st=WS[w];
    // candidate lengths: 36 (any end) and word-end lengths 4..35 (lockstep repeat)
    for(long e=w; e<nw && WE[e]-st<=36; e++){
      int L=WE[e]-st; int full=0;
      if(L<4) continue;
      if(L==36) full=1;
      if(e+1<nw && WE[e+1]-st>36 && L<36){ /* also do the exact-36 window once */ }
      for(int i=0;i<36;i++) a[i]=T[st+(i%L)];
      for(int sg=0;sg<3;sg++) for(int c=0;c<26;c++){
        float s=0; int ok=1;
        for(int i=0;i<36;i++){ int kk=(k[i]+c)%26, x=a[i]; b[i]= sg==0? (kk-x+26)%26 : sg==1? (x-kk+26)%26 : (kk+x)%26;
          if(i>=3){ s+=L4[((b[i-3]*26+b[i-2])*26+b[i-1])*26+b[i]]; if(s < thr*(i-2)-8){ok=0;break;} } }
        if(ok && s/33>thr){ printf("%.3f L=%d sg=%d c=%d pos=%ld ",s/33,L,sg,c,st); for(int i=0;i<L;i++) putchar('a'+a[i]); putchar(' '); for(int i=0;i<36;i++) putchar('a'+b[i]); putchar('\n'); }
      }
    }
    // exact 36-letter window not ending on word boundary
    if(st+36<=n){ for(int i=0;i<36;i++) a[i]=T[st+i];
      for(int sg=0;sg<3;sg++) for(int c=0;c<26;c++){
        float s=0; int ok=1;
        for(int i=0;i<36;i++){ int kk=(k[i]+c)%26, x=a[i]; b[i]= sg==0? (kk-x+26)%26 : sg==1? (x-kk+26)%26 : (kk+x)%26;
          if(i>=3){ s+=L4[((b[i-3]*26+b[i-2])*26+b[i-1])*26+b[i]]; if(s < thr*(i-2)-8){ok=0;break;} } }
        if(ok && s/33>thr){ printf("%.3f L=36w sg=%d c=%d pos=%ld ",s/33,sg,c,st); for(int i=0;i<36;i++) putchar('a'+a[i]); putchar(' '); for(int i=0;i<36;i++) putchar('a'+b[i]); putchar('\n'); }
      }
    }
  }
}
