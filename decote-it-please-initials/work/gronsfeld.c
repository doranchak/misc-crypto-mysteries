// exhaustive Gronsfeld (digit keys) up to length 7, vig and beau; prints top 5 per length
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
float Q[456976]; int n, c[400];
double sc(int *k,int L,int mode){int p[400];for(int i=0;i<n;i++){int kk=k[i%L];p[i]=mode?((kk-c[i])%26+26)%26:((c[i]-kk)%26+26)%26;}
 double s=0;for(int i=0;i<n-3;i++)s+=Q[((p[i]*26+p[i+1])*26+p[i+2])*26+p[i+3]];return s/(n-3);}
int main(int argc,char**argv){FILE*f=fopen(argv[1],"rb");fread(Q,4,456976,f);fclose(f);
 char*s=argv[2];n=strlen(s);for(int i=0;i<n;i++)c[i]=s[i]-'A';
 for(int L=1;L<=7;L++){long tot=1;for(int i=0;i<L;i++)tot*=10;
  for(int mode=0;mode<2;mode++){double best[5]={-99,-99,-99,-99,-99};long bk[5]={0};
  for(long x=0;x<tot;x++){int k[8];long y=x;for(int i=L-1;i>=0;i--){k[i]=y%10;y/=10;}
   double v=sc(k,L,mode); for(int j=0;j<5;j++) if(v>best[j]){for(int q=4;q>j;q--){best[q]=best[q-1];bk[q]=bk[q-1];}best[j]=v;bk[j]=x;break;}}
  printf("L%d %s:",L,mode?"beau":"vig");for(int j=0;j<5;j++)printf(" %.3f/%0*ld",best[j],L,bk[j]);printf("\n");fflush(stdout);}}
}
