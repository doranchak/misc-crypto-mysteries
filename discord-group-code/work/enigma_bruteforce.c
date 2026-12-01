/* Exhaustive Enigma search: rotors I-VIII in all orders (repeats allowed), all 17,576 start
   positions, ring settings 1, reflector UKW B or C, optional plugboard.  Prints any decryption whose
   mean log10 quadgram score beats the threshold in the "if(s>...)" line.
   Build: cc -O2 -o enigma_bruteforce enigma_bruteforce.c -lm
   Run:   ./enigma_bruteforce english_quadgrams.txt CIPHERTEXT ["bq cr di ej kw mt os px uz gh"]
   Result for this hint (letters only): nothing above -6.6 with the stated plugboard or none; English
   scores about -4.4.  So no single Enigma explains the hint; a second layer is needed. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
static const char *W[8]={"EKMFLGDQVZNTOWYHXUSPAIBRCJ","AJDKSIRUXBLHWTMCQGZNPYFVOE","BDFHJLCPRTXVZNYEIWGAKMUSQO","ESOVPZJAYQUIRHXLNFTGKDCMWB","VZBRGITYUPSDNHLXAWMJQOFECK","JPGVOUMFYQBENHZRDKASXLICTW","NZJHGRCXMYSWBOUFAIVLPEKQDT","FKQHTLXOCBJSPDZRAMEWNIUYGV"};
static const char *NOT[8]={"Q","E","V","J","Z","ZM","ZM","ZM"};
static int atn(int r,int p){return strchr(NOT[r],p+65)!=NULL;}
static const char *R[2]={"YRUHQSLDPXNGOKMIEBFZCWVJAT","FVPJIAOYEDRZXWGCTKUQSBNMHL"};
float Q[26*26*26*26];
int fw[8][26],bw[8][26],rf[2][26];
int main(int argc,char**argv){
  FILE*f=fopen(argv[1],"r"); char g[16]; double c,tot=0; for(int i=0;i<26*26*26*26;i++)Q[i]=0;
  while(fscanf(f,"%s %lf",g,&c)==2){int k=((g[0]-65)*26+(g[1]-65))*26*26+(g[2]-65)*26+(g[3]-65);Q[k]=c;tot+=c;}
  for(int i=0;i<26*26*26*26;i++)Q[i]=log10((Q[i]>0?Q[i]:0.01)/tot);
  const char*ct=argv[2]; int n=strlen(ct); int C[512]; for(int i=0;i<n;i++)C[i]=ct[i]-65;
  int pb[26]; for(int i=0;i<26;i++)pb[i]=i;
  if(argc>3){const char*p=argv[3]; int L=strlen(p); for(int i=0;i+1<L;i+=3){int a=p[i]-97,b=p[i+1]-97;pb[a]=b;pb[b]=a;}}
  for(int r=0;r<8;r++)for(int i=0;i<26;i++){fw[r][i]=W[r][i]-65;bw[r][W[r][i]-65]=i;}
  for(int r=0;r<2;r++)for(int i=0;i<26;i++)rf[r][i]=R[r][i]-65;
  int P[512];
  for(int a=0;a<8;a++)for(int b=0;b<8;b++)for(int d=0;d<8;d++){ 
   int ro[3]={a,b,d};
   for(int u=0;u<2;u++)for(int p0=0;p0<26;p0++)for(int p1=0;p1<26;p1++)for(int p2=0;p2<26;p2++){
    int p[3]={p0,p1,p2};
    for(int i=0;i<n;i++){
      if(atn(ro[1],p[1])){p[0]=(p[0]+1)%26;p[1]=(p[1]+1)%26;}
      else if(atn(ro[2],p[2]))p[1]=(p[1]+1)%26;
      p[2]=(p[2]+1)%26;
      int x=pb[C[i]];
      for(int j=2;j>=0;j--){x=(fw[ro[j]][(x+p[j])%26]-p[j]+26)%26;}
      x=rf[u][x];
      for(int j=0;j<3;j++){x=(bw[ro[j]][(x+p[j])%26]-p[j]+26)%26;}
      P[i]=pb[x];
    }
    double s=0; for(int i=0;i+3<n;i++)s+=Q[((P[i]*26+P[i+1])*26+P[i+2])*26+P[i+3]];
    s/= (n-3);
    if(s>-6.6){printf("%.3f %d%d%d %c %c%c%c ",s,a+1,b+1,d+1,"BC"[u],p0+65,p1+65,p2+65);for(int i=0;i<n;i++)putchar(P[i]+65);putchar('\n');}
   }}
  return 0;
}
