// forward likelihood for running/periodic key given as text (chars in ALPHA); tries all rotations
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
const char *ALPHA="ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789.,!?";
char D[2000]; int L; double lp[40];
static double lse(double a,double b){ if(a<-1e300) return b; if(b<-1e300) return a; double m=a>b?a:b; return m+log(exp(a-m)+exp(b-m)); }
static int u2n(int u){ return u==39?39:((5*(u-1))%39+39)%39; }
static int tok_u(int i,int len){ if(len==1){ return D[i-1]-'0'; } int r=D[i-2]-'0', c=D[i-1]-'0'; if(r==0&&c==4) return 0; if(c<1||c>3) return -1; return r+10*c; }
static double dp[2000][1200];
double loglik(const int*key,int n){
  for(int i=0;i<=L;i++) for(int r=0;r<n;r++) dp[i][r]=-1e300;
  dp[L][0]=0;
  for(int i=L;i>0;i--) for(int r=0;r<n;r++){
    double cur=dp[i][r]; if(cur<-1e299) continue; int k=key[r];
    for(int len=1;len<=2;len++){ if(i<len) break; int u=tok_u(i,len); if(u<0) continue; int up=((u-k)%40+40)%40; double s=cur+lp[u2n(up)]; int nr=(r+1)%n; dp[i-len][nr]=lse(dp[i-len][nr],s); }
  }
  double tot=-1e300; for(int r=0;r<n;r++) tot=lse(tot,dp[0][r]); return tot;
}
int main(int argc,char**argv){
  strcpy(D,argv[1]); L=strlen(D);
  double ef[26]={8.2,1.5,2.8,4.3,12.7,2.2,2.0,6.1,7.0,0.15,0.77,4.0,2.4,6.7,7.5,1.9,0.1,6.0,6.3,9.1,2.8,1.0,2.4,0.15,2.0,0.07};
  double tot=0; for(int i=0;i<26;i++) tot+=ef[i];
  for(int i=0;i<26;i++) lp[i]=log(ef[i]/tot*0.97); for(int i=26;i<40;i++) lp[i]=log(0.03/14);
  char line[4000];
  while(fgets(line,sizeof(line),stdin)){
    int n=strlen(line); while(n&&(line[n-1]=='\n'||line[n-1]=='\r')) line[--n]=0;
    char name[64]; char*sp=strchr(line,' '); if(!sp) continue; *sp=0; strcpy(name,line); char*txt=sp+1; n=strlen(txt);
    int key0[1200]; int ok=1; for(int i=0;i<n;i++){ const char*p=strchr(ALPHA,txt[i]); if(!p){ok=0;break;} key0[i]=p-ALPHA; } if(!ok||n<2){ printf("%s skipped\n",name); continue; }
    double best=-1e300; int bo=0;
    for(int off=0;off<n;off++){ int key[1200]; for(int i=0;i<n;i++) key[i]=key0[(i+off)%n]; double v=loglik(key,n); if(v>best){best=v;bo=off;} }
    printf("%s n=%d best=%.1f off=%d\n",name,n,best,bo); fflush(stdout);
  }
}
