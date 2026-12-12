// Build: cc -O2 -o coltrans coltrans.c -lm ; needs quad_en.f32 = quad_en.npy saved as raw float32
// (python: import numpy as np; np.load("quad_en.npy").astype(np.float32).tofile("quad_en.f32"))
// Usage: ./coltrans quad_en.f32 ../data/pk2.txt 2 20 100000 4

// columnar transposition SA solver: decrypt c with width w and key order
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
static float Q[456976];
static int n; static int C[2000];
static double score(const int *p){double s=0;for(int i=0;i+3<n;i++)s+=Q[((p[i]*26+p[i+1])*26+p[i+2])*26+p[i+3]];return s/(n-3);}
// decrypt: ciphertext columns are read in order key rank 0..w-1: column key[0] first? we use perm 'ord': ord[k]= which column is read k-th
static void decrypt(int w,const int*ord,int*out){int h=n/w,r=n%w;int pos=0;for(int k=0;k<w;k++){int col=ord[k];int len=h+(col<r?1:0);for(int j=0;j<len;j++){out[j*w+col]=C[pos++];}}}
static unsigned long long rs=88172645463325252ULL;static unsigned long long xr(){rs^=rs<<13;rs^=rs>>7;rs^=rs<<17;return rs;}
static double ur(){return (xr()>>11)*(1.0/9007199254740992.0);}
int main(int argc,char**argv){
  FILE*f=fopen(argv[1],"rb");fread(Q,4,456976,f);fclose(f);
  char buf[4000];FILE*g=fopen(argv[2],"r");fscanf(g,"%s",buf);fclose(g);
  n=strlen(buf);for(int i=0;i<n;i++)C[i]=buf[i]-'A';
  int wmin=atoi(argv[3]),wmax=atoi(argv[4]);int iters=argc>5?atoi(argv[5]):200000;int rest=argc>6?atoi(argv[6]):5;
  int out[2000];
  for(int w=wmin;w<=wmax;w++){
    double gbest=-99;int gord[200];
    for(int R=0;R<rest;R++){
      int ord[200],cand[200];for(int i=0;i<w;i++)ord[i]=i;
      for(int i=w-1;i>0;i--){int j=xr()%(i+1);int t=ord[i];ord[i]=ord[j];ord[j]=t;}
      decrypt(w,ord,out);double cur=score(out),best=cur;int bord[200];memcpy(bord,ord,sizeof(int)*w);
      double T0=0.05;
      for(int it=0;it<iters;it++){
        double T=T0*(1.0-(double)it/iters)+1e-4;
        memcpy(cand,ord,sizeof(int)*w);
        int mt=xr()%3;
        if(mt==0){int a=xr()%w,b=xr()%w;int t=cand[a];cand[a]=cand[b];cand[b]=t;}
        else if(mt==1){ // move block
          int a=xr()%w,len=1+xr()%(w/2+1);if(a+len>w)len=w-a;int b=xr()%(w-len+1);int tmp[200],k=0;
          for(int i=0;i<w;i++)if(i<a||i>=a+len)tmp[k++]=cand[i];
          int res[200],m=0;for(int i=0;i<b;i++)res[m++]=tmp[i];for(int i=0;i<len;i++)res[m++]=cand[a+i];for(int i=b;i<k;i++)res[m++]=tmp[i];memcpy(cand,res,sizeof(int)*w);}
        else {int a=xr()%w,b=xr()%w;if(a>b){int t=a;a=b;b=t;}while(a<b){int t=cand[a];cand[a]=cand[b];cand[b]=t;a++;b--;}}
        decrypt(w,cand,out);double s=score(out);
        if(s>cur||ur()<exp((s-cur)/T)){cur=s;memcpy(ord,cand,sizeof(int)*w);if(s>best){best=s;memcpy(bord,ord,sizeof(int)*w);}}
      }
      if(best>gbest){gbest=best;memcpy(gord,bord,sizeof(int)*w);}
    }
    decrypt(w,gord,out);
    printf("w=%d score=%.4f ord=",w,gbest);for(int i=0;i<w;i++)printf("%d,",gord[i]);printf(" ");
    for(int i=0;i<n&&i<100;i++)putchar('A'+out[i]);printf("\n");fflush(stdout);
  }
}
