// forward-algorithm marginal likelihood of digit string under periodic Vigenere key (words from stdin)
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <ctype.h>
const char *ALPHA="ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789.,!?";
char D[2000]; int L;
double lp[40];
static double lse(double a,double b){ if(a<-1e300) return b; if(b<-1e300) return a; double m=a>b?a:b; return m+log(exp(a-m)+exp(b-m)); }
static int u2n(int u){ return u==39?39:((5*(u-1))%39+39)%39; }
// token value u from digits at D[i-len..i)
static int tok_u(int i,int len){ // returns -1 if invalid
  if(len==1){ int r=D[i-1]-'0'; return r; } // c=0 => u=r (r + 10*0)
  int r=D[i-2]-'0', c=D[i-1]-'0';
  if(r==0&&c==4) return 0;
  if(c<1||c>3) return -1;
  return r+10*c;
}
int main(int argc,char**argv){
  strcpy(D,argv[1]); L=strlen(D); int soff=argc>2?atoi(argv[2]):0; int topn=argc>3?atoi(argv[3]):15;
  double ef[26]={8.2,1.5,2.8,4.3,12.7,2.2,2.0,6.1,7.0,0.15,0.77,4.0,2.4,6.7,7.5,1.9,0.1,6.0,6.3,9.1,2.8,1.0,2.4,0.15,2.0,0.07};
  double tot=0; for(int i=0;i<26;i++) tot+=ef[i];
  for(int i=0;i<26;i++) lp[i]=log(ef[i]/tot*0.97);
  for(int i=26;i<40;i++) lp[i]=log(0.03/14);
  char w[256]; double best[64]; char bw[64][64]; for(int i=0;i<topn;i++) best[i]=-1e300;
  static double dp[2000][64];
  while(fgets(w,sizeof(w),stdin)){
    int n=strlen(w); while(n&&(w[n-1]=='\n'||w[n-1]=='\r')) w[--n]=0;
    if(n<1||n>40) continue; int key[64]; int ok=1;
    for(int i=0;i<n;i++){ char c=toupper((unsigned char)w[i]); const char*p=strchr(ALPHA,c); if(!p||!isalnum((unsigned char)c)){ok=0;break;} key[i]=p-ALPHA; }
    if(!ok) continue;
    // dp[i][r]: i digits remaining (prefix length), r = tokens consumed mod n
    for(int i=0;i<=L;i++) for(int r=0;r<n;r++) dp[i][r]=-1e300;
    dp[L][0]=0;
    for(int i=L;i>0;i--){
      for(int r=0;r<n;r++){
        double cur=dp[i][r]; if(cur<-1e299) continue;
        int k=(key[r]+soff)%40;
        for(int len=1;len<=2;len++){
          if(i<len) break;
          int u=tok_u(i,len); if(u<0) continue;
          int up=((u-k)%40+40)%40; double s=cur+lp[u2n(up)];
          int nr=(r+1)%n; dp[i-len][nr]=lse(dp[i-len][nr],s);
        }
      }
    }
    double tot=-1e300; for(int r=0;r<n;r++) tot=lse(tot,dp[0][r]);
    // insert
    int pos=-1; for(int t=0;t<topn;t++) if(tot>best[t]){pos=t;break;}
    if(pos>=0){ for(int t=topn-1;t>pos;t--){best[t]=best[t-1]; strcpy(bw[t],bw[t-1]);} best[pos]=tot; strncpy(bw[pos],w,63); }
  }
  for(int t=0;t<topn;t++) printf("%.1f %s\n",best[t],bw[t]);
}
