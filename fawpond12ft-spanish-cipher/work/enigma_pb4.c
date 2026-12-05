/* Enigma ciphertext-only attack with plugboard hill-climb (Spanish trigram score).
   usage: enigma_pb tri.txt bi.txt CT orderlist(e.g. "123,345") refl(B|C) ringR(0-25 or -1 = all) [posfilter LMR] */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
static const char *W[8]={"EKMFLGDQVZNTOWYHXUSPAIBRCJ","AJDKSIRUXBLHWTMCQGZNPYFVOE","BDFHJLCPRTXVZNYEIWGAKMUSQO","ESOVPZJAYQUIRHXLNFTGKDCMWB","VZBRGITYUPSDNHLXAWMJQOFECK","JPGVOUMFYQBENHZRDKASXLICTW","NZJHGRCXMYSWBOUFAIVLPEKQDT","FKQHTLXOCBJSPDZRAMEWNIUYGV"};
static const char *NOT[8]={"Q","E","V","J","Z","ZM","ZM","ZM"};
static const char *R[2]={"YRUHQSLDPXNGOKMIEBFZCWVJAT","FVPJIAOYEDRZXWGCTKUQSBNMHL"};
static float T3[26*26*26], B2[26*26];
static int fw[8][26],bw[8][26],rf[2][26];
static int n, C[512];
static unsigned char perm[512][26];
static int atn(int r,int p){return strchr(NOT[r],p+65)!=NULL;}
static void load(const char*fn,float*t,int k){FILE*f=fopen(fn,"r");char g[8];double c,tot=0;int N=1;for(int i=0;i<k;i++)N*=26;double*cc=calloc(N,sizeof(double));
 while(fscanf(f,"%s %lf",g,&c)==2){int x=0;for(int i=0;i<k;i++)x=x*26+g[i]-65;cc[x]=c;tot+=c;}
 for(int i=0;i<N;i++)t[i]=log10((cc[i]>0?cc[i]:0.01)/tot);free(cc);fclose(f);}
static void setup(int*ro,int u,int*p0,int*rg){int p[3]={p0[0],p0[1],p0[2]};
 for(int i=0;i<n;i++){
  if(atn(ro[1],p[1])){p[0]=(p[0]+1)%26;p[1]=(p[1]+1)%26;} else if(atn(ro[2],p[2]))p[1]=(p[1]+1)%26;
  p[2]=(p[2]+1)%26;
  for(int c=0;c<26;c++){int x=c;
   for(int j=2;j>=0;j--){int s=(p[j]-rg[j]+26)%26;x=(fw[ro[j]][(x+s)%26]-s+26)%26;}
   x=rf[u][x];
   for(int j=0;j<3;j++){int s=(p[j]-rg[j]+26)%26;x=(bw[ro[j]][(x+s)%26]-s+26)%26;}
   perm[i][c]=x;}
 }}
static double score(const int*pb,int tri){int P[512];for(int i=0;i<n;i++)P[i]=pb[perm[i][pb[C[i]]]];
 double s=0; if(tri==2){int f[26]={0};for(int i=0;i<n;i++)f[P[i]]++;for(int i=0;i<26;i++)s+=f[i]*(f[i]-1);return s;} if(tri==1){for(int i=0;i+2<n;i++)s+=T3[(P[i]*26+P[i+1])*26+P[i+2]];} else {for(int i=0;i+1<n;i++)s+=B2[P[i]*26+P[i+1]];}
 return s;}
static double climb(int*pb,int tri){double best=score(pb,tri);int imp=1;
 while(imp){imp=0;
  for(int a=0;a<26;a++)for(int b=a+1;b<26;b++){
   int q[26];memcpy(q,pb,sizeof(q));
   if(q[a]==b){q[a]=a;q[b]=b;}
   else{int a2=q[a],b2=q[b];q[a2]=a2;q[a]=a;q[b2]=b2;q[b]=b;q[a]=b;q[b]=a;}
   int np=0;for(int i=0;i<26;i++)if(q[i]!=i)np++; if(np>26)continue;
   double s=score(q,tri); if(s>best+1e-9){best=s;memcpy(pb,q,sizeof(q));imp=1;}
  }}
 return best;}
typedef struct{double s;int o[3],u,p[3],rr;int pb[26];}Hit;
#define NT 30
static Hit top[NT];static int nt=0;
static void add(Hit h){if(nt<NT){top[nt++]=h;return;}int w=0;for(int i=1;i<NT;i++)if(top[i].s<top[w].s)w=i;if(h.s>top[w].s)top[w]=h;}
static int cmp(const void*x,const void*y){double a=((Hit*)x)->s,b=((Hit*)y)->s;return a<b?1:a>b?-1:0;}
static int RESTARTS=1; static int VERB=0;
int main(int argc,char**argv){ if(getenv("RESTARTS"))RESTARTS=atoi(getenv("RESTARTS")); if(getenv("VERB"))VERB=1; if(getenv("SEED"))srand(atoi(getenv("SEED")));
 load(argv[1],T3,3);load(argv[2],B2,2);
 const char*ct=argv[3];n=strlen(ct);for(int i=0;i<n;i++)C[i]=ct[i]-65;
 for(int r=0;r<8;r++)for(int i=0;i<26;i++){fw[r][i]=W[r][i]-65;bw[r][W[r][i]-65]=i;}
 for(int r=0;r<2;r++)for(int i=0;i<26;i++)rf[r][i]=R[r][i]-65;
 int u=argv[5][0]=='C'; int rrl[26],nrr=0; {char tmp[256];strcpy(tmp,argv[6]);for(char*t=strtok(tmp,":");t;t=strtok(NULL,":"))rrl[nrr++]=atoi(t);}
 char ol[4096];strcpy(ol,argv[4]);
 const char*pf=argc>7?argv[7]:NULL;
 for(char*tok=strtok(ol,",");tok;tok=strtok(NULL,",")){
  int ro[3]={tok[0]-'1',tok[1]-'1',tok[2]-'1'};
  for(int ri=0;ri<nrr;ri++){int rr=rrl[ri];
  for(int a=0;a<26;a++)for(int b=0;b<26;b++)for(int c=0;c<26;c++){
   if(pf&&((pf[0]!='?'&&a!=pf[0]-65)||(pf[1]!='?'&&b!=pf[1]-65)||(pf[2]!='?'&&c!=pf[2]-65)))continue;
   int p0[3]={a,b,c},rg[3]={0,0,rr};setup(ro,u,p0,rg);
   int pb[26],bestpb[26];double s=-1e18;
   for(int r=0;r<RESTARTS;r++){
    for(int i=0;i<26;i++)pb[i]=i;
    if(r>0){int L[26];for(int i=0;i<26;i++)L[i]=i;for(int i=25;i>0;i--){int j=rand()%(i+1);int t=L[i];L[i]=L[j];L[j]=t;}
     int k=rand()%11;for(int i=0;i<k;i++){pb[L[2*i]]=L[2*i+1];pb[L[2*i+1]]=L[2*i];}}
    climb(pb,2); climb(pb,0); double ss=climb(pb,1);
    if(VERB)printf("restart %d %.4f\n",r,ss/(n-2)); if(ss>s){s=ss;memcpy(bestpb,pb,sizeof(pb));}
   }
   memcpy(pb,bestpb,sizeof(pb));
   Hit h;h.s=s/(n-2);memcpy(h.o,ro,sizeof(ro));h.u=u;memcpy(h.p,p0,sizeof(p0));h.rr=rr;memcpy(h.pb,pb,sizeof(pb));add(h);
  }}}
 qsort(top,nt,sizeof(Hit),cmp);
 for(int i=0;i<(nt<8?nt:8);i++){Hit*h=&top[i];printf("%.4f %d%d%d %c pos %c%c%c rr %c plugs ",h->s,h->o[0]+1,h->o[1]+1,h->o[2]+1,"BC"[h->u],h->p[0]+65,h->p[1]+65,h->p[2]+65,h->rr+65);
  for(int x=0;x<26;x++)if(h->pb[x]>x)printf("%c%c ",x+97,h->pb[x]+97);printf("\n");}
 return 0;}
