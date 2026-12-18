// Double columnar transposition SA. usage: dblsa CT W1lo W1hi W2lo W2hi restarts iters seed
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
static float Q[26*26*26*26];
static int n; static int ct[400];
static unsigned long long rs=88172645463325252ULL;
static inline unsigned long long xr(){rs^=rs<<13;rs^=rs>>7;rs^=rs<<17;return rs;}
static inline double ur(){return (xr()>>11)*(1.0/9007199254740992.0);}
// key: array of column ranks? we use 'order' = sequence of columns in read order
static void perm_dec(const int*ord,int W,int*p){ // CT made by reading columns in ord; p[i]=CT index of PT position i
  int H=(n+W-1)/W, full=n%W?n%W:W; int start[64],pos=0;
  for(int k=0;k<W;k++){int c=ord[k]; start[c]=pos; pos+= (c<full)?H:H-1;}
  for(int i=0;i<n;i++){int r=i/W,c=i%W; p[i]=start[c]+r;}
}
static void perm_enc(const int*ord,int W,int*p){ // PT = concat over ord of CT[c::W]
  int k=0; for(int j=0;j<W;j++){int c=ord[j]; for(int i=c;i<n;i+=W) p[k++]=i;}
}
static double score(const int*t){double s=0; for(int i=0;i<n-3;i++) s+=Q[((t[i]*26+t[i+1])*26+t[i+2])*26+t[i+3]]; return s/(n-3);}
static void mutate(int*o,int W){
  double m=ur(); int i=xr()%W,j=xr()%W; if(i==j) j=(i+1)%W;
  if(m<0.45){int t=o[i];o[i]=o[j];o[j]=t;}
  else if(m<0.75){ if(i>j){int t=i;i=j;j=t;} while(i<j){int t=o[i];o[i]=o[j];o[j]=t;i++;j--;} }
  else { // move element i to position j
    int v=o[i]; if(i<j){memmove(o+i,o+i+1,(j-i)*sizeof(int));} else {memmove(o+j+1,o+j,(i-j)*sizeof(int));} o[j]=v; }
}
int main(int argc,char**argv){
  FILE*f=fopen("/private/tmp/claude-501/s/845569979731/scratchpad/work/quad.bin","rb"); fread(Q,sizeof(float),26*26*26*26,f); fclose(f);
  const char*s=argv[1]; n=strlen(s); for(int i=0;i<n;i++) ct[i]=s[i]-'a';
  int a=atoi(argv[2]),b=atoi(argv[3]),c=atoi(argv[4]),d=atoi(argv[5]),R=atoi(argv[6]); long IT=atol(argv[7]); rs^=atol(argv[8])*2654435761ULL;
  for(int W1=a;W1<=b;W1++) for(int W2=c;W2<=d;W2++) for(int m1=0;m1<2;m1++) for(int m2=0;m2<2;m2++){
    double gbest=-99; int bo1[64],bo2[64];
    for(int r=0;r<R;r++){
      int o1[64],o2[64],p1[400],p2[400],x[400],t[400];
      for(int i=0;i<W1;i++)o1[i]=i; for(int i=0;i<W2;i++)o2[i]=i;
      for(int i=W1-1;i>0;i--){int j=xr()%(i+1);int tt=o1[i];o1[i]=o1[j];o1[j]=tt;}
      for(int i=W2-1;i>0;i--){int j=xr()%(i+1);int tt=o2[i];o2[i]=o2[j];o2[j]=tt;}
      #define BUILD(O1,O2) { if(m2)perm_enc(O2,W2,p2); else perm_dec(O2,W2,p2); if(m1)perm_enc(O1,W1,p1); else perm_dec(O1,W1,p1); for(int i=0;i<n;i++)x[i]=ct[p2[i]]; for(int i=0;i<n;i++)t[i]=x[p1[i]]; }
      BUILD(o1,o2); double cur=score(t), best=cur; double T=0.25;
      for(long it=0;it<IT;it++){
        int n1[64],n2[64]; memcpy(n1,o1,sizeof(int)*W1); memcpy(n2,o2,sizeof(int)*W2);
        if(ur()<0.5) mutate(n1,W1); else mutate(n2,W2);
        BUILD(n1,n2); double v=score(t);
        if(v>=cur || ur()<exp((v-cur)/T)){cur=v; memcpy(o1,n1,sizeof(int)*W1); memcpy(o2,n2,sizeof(int)*W2);
          if(cur>best){best=cur;} if(cur>gbest){gbest=cur;memcpy(bo1,o1,sizeof(int)*W1);memcpy(bo2,o2,sizeof(int)*W2);} }
        T*=0.99997; if(T<0.004)T=0.004;
      }
    }
    // output best plaintext
    int p1[400],p2[400],x[400],t[400];
    BUILD(bo1,bo2);
    printf("%.4f W1=%d W2=%d m1=%c m2=%c ",gbest,W1,W2,m1?'e':'d',m2?'e':'d');
    for(int i=0;i<80;i++)putchar('a'+t[i]); putchar('\n'); fflush(stdout);
  }
}
