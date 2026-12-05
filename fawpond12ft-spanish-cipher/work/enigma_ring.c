/* Enigma search with right-rotor ring: rotors 1..NR (repeats allowed if REP), reflector B/C,
   all positions, right ring 0..25. Prints top settings by Spanish quadgram mean (no plaintext). */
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
typedef struct{double s;int a,b,d,u,p0,p1,p2,rr;} Hit;
Hit top[40]; int ntop=0;
void add(Hit h){ if(ntop<40){top[ntop++]=h;} else { int w=0; for(int i=1;i<40;i++) if(top[i].s<top[w].s) w=i; if(h.s>top[w].s) top[w]=h; } }
int cmp(const void*x,const void*y){double a=((Hit*)x)->s,b=((Hit*)y)->s;return a<b?1:a>b?-1:0;}
int main(int argc,char**argv){
  FILE*f=fopen(argv[1],"r"); char g[16]; double c,tot=0;
  while(fscanf(f,"%s %lf",g,&c)==2){int k=((g[0]-65)*26+(g[1]-65))*26*26+(g[2]-65)*26+(g[3]-65);Q[k]=c;tot+=c;}
  for(int i=0;i<26*26*26*26;i++)Q[i]=log10((Q[i]>0?Q[i]:0.01)/tot);
  const char*ct=argv[2]; int n=strlen(ct); int C[512]; for(int i=0;i<n;i++)C[i]=ct[i]-65;
  int NR=atoi(argv[3]); int REP=atoi(argv[4]);
  int pb[26]; for(int i=0;i<26;i++)pb[i]=i;
  if(argc>5){const char*p=argv[5]; int L=strlen(p); for(int i=0;i+1<L;i+=3){int a=p[i]-97,b=p[i+1]-97;pb[a]=b;pb[b]=a;}}
  for(int r=0;r<8;r++)for(int i=0;i<26;i++){fw[r][i]=W[r][i]-65;bw[r][W[r][i]-65]=i;}
  for(int r=0;r<2;r++)for(int i=0;i<26;i++)rf[r][i]=R[r][i]-65;
  int P[512];
  for(int a=0;a<NR;a++)for(int b=0;b<NR;b++)for(int d=0;d<NR;d++){
   if(!REP && (a==b||b==d||a==d)) continue;
   int ro[3]={a,b,d};
   for(int u=0;u<2;u++)for(int rr=0;rr<26;rr++)for(int p0=0;p0<26;p0++)for(int p1=0;p1<26;p1++)for(int p2=0;p2<26;p2++){
    int p[3]={p0,p1,p2}; int rg[3]={0,0,rr};
    for(int i=0;i<n;i++){
      if(atn(ro[1],p[1])){p[0]=(p[0]+1)%26;p[1]=(p[1]+1)%26;}
      else if(atn(ro[2],p[2]))p[1]=(p[1]+1)%26;
      p[2]=(p[2]+1)%26;
      int x=pb[C[i]];
      for(int j=2;j>=0;j--){int s=(p[j]-rg[j]+26)%26; x=(fw[ro[j]][(x+s)%26]-s+26)%26;}
      x=rf[u][x];
      for(int j=0;j<3;j++){int s=(p[j]-rg[j]+26)%26; x=(bw[ro[j]][(x+s)%26]-s+26)%26;}
      P[i]=pb[x];
    }
    double s=0; for(int i=0;i+3<n;i++)s+=Q[((P[i]*26+P[i+1])*26+P[i+2])*26+P[i+3]];
    s/=(n-3);
    Hit h={s,a,b,d,u,p0,p1,p2,rr}; add(h);
   }}
  qsort(top,ntop,sizeof(Hit),cmp);
  for(int i=0;i<10;i++) printf("%.3f rotors %d-%d-%d UKW-%c pos %c%c%c rightring %c\n",top[i].s,top[i].a+1,top[i].b+1,top[i].d+1,"BC"[top[i].u],top[i].p0+65,top[i].p1+65,top[i].p2+65,top[i].rr+65);
  return 0;
}
