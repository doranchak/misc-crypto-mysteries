/* Exhaustive Enigma search with a plaintext crib at the start, fixed (or empty) plugboard.
   Enumerates rotor order x reflector (incl. M4 thin reflector + Beta/Gamma at any offset)
   x start positions (26^3) x middle ring x right ring (left ring folded into start).
   Every key whose decryption begins with CRIB is scored with English quadgrams; top hits printed.

   usage: enigma_crib QUAD.f32 CT CRIB ROTORSET REFLSET [PLUGS] [LEFTSTARTS]
     ROTORSET: e.g. 12345 (Enigma I), 12345678 (M3/M4); append 'r' to allow repeated rotors (I-I-I)
     REFLSET : letters from A B C (wide) and b c (M4 thin B/C with Beta+Gamma at all 26 offsets)
     PLUGS   : e.g. "BQ CR DI" or "-" for none
     LEFTSTARTS: subset of letters for left start (for splitting across processes), default all
   env: TOP=N (default 40), NOSTEPMIDDLE=1 (simulate broken stepping: only right rotor moves)  */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static const char *W[10]={"EKMFLGDQVZNTOWYHXUSPAIBRCJ","AJDKSIRUXBLHWTMCQGZNPYFVOE","BDFHJLCPRTXVZNYEIWGAKMUSQO",
 "ESOVPZJAYQUIRHXLNFTGKDCMWB","VZBRGITYUPSDNHLXAWMJQOFECK","JPGVOUMFYQBENHZRDKASXLICTW","NZJHGRCXMYSWBOUFAIVLPEKQDT",
 "FKQHTLXOCBJSPDZRAMEWNIUYGV","LEYJVCNIXWPBQMDRTAKZGFUHOS","FSOKANUERHMBTIYCWLQPZXVGJD"};
static const char *NOT[8]={"Q","E","V","J","Z","ZM","ZM","ZM"};
static const char *RW[5]={"EJMZALYXVBWFCRQUONTSPIKHGD","YRUHQSLDPXNGOKMIEBFZCWVJAT","FVPJIAOYEDRZXWGCTKUQSBNMHL",
 "ENKQAUYWJICOPBLMDXZVFTHRGS","RDOBJNTKVEHMLFCWZAXGYIPSUQ"};
static int fw[10][26],bw[10][26],notch[8][26];
static float *Q;
static int n,C[1024],K,CR[64],pb[26];
typedef struct{double s;int o[3];char rname[8];int p[3],rm,rr;}Hit;
static Hit *top;static int nt=0,NT=40;
static void add(Hit h){if(nt<NT){top[nt++]=h;return;}int w=0;for(int i=1;i<NT;i++)if(top[i].s<top[w].s)w=i;if(h.s>top[w].s)top[w]=h;}
static int cmp(const void*x,const void*y){double a=((Hit*)x)->s,b=((Hit*)y)->s;return a<b?1:a>b?-1:0;}
static int nostep=0,stepmode=0,PREFIX=0; /* PREFIX=L: score only the first L letters (catches a dropped/extra letter later on) */
/* stepmode 0 real Enigma (double step); 1 right rotor only; 2 odometer at notches, no double step;
   3 odometer at Z->A wrap (notches ignored) */
static inline void stepit(const int*ro,int*p){
 if(nostep||stepmode==1){p[2]=(p[2]+1)%26;return;}
 if(stepmode==2){int r=notch[ro[2]][p[2]];p[2]=(p[2]+1)%26;if(r){int m=notch[ro[1]][p[1]];p[1]=(p[1]+1)%26;if(m)p[0]=(p[0]+1)%26;}return;}
 if(stepmode==3){p[2]=(p[2]+1)%26;if(p[2]==0){p[1]=(p[1]+1)%26;if(p[1]==0)p[0]=(p[0]+1)%26;}return;}
 if(notch[ro[1]][p[1]]){p[0]=(p[0]+1)%26;p[1]=(p[1]+1)%26;}
 else if(notch[ro[2]][p[2]])p[1]=(p[1]+1)%26;
 p[2]=(p[2]+1)%26;}
static inline int encl(const int*ro,const int*refl,const int*p,const int*rg,int x){
 x=pb[x];
 for(int j=2;j>=0;j--){int s=(p[j]-rg[j]+26)%26;x=(fw[ro[j]][(x+s)%26]-s+26)%26;}
 x=refl[x];
 for(int j=0;j<3;j++){int s=(p[j]-rg[j]+26)%26;x=(bw[ro[j]][(x+s)%26]-s+26)%26;}
 return pb[x];}
int main(int argc,char**argv){
 if(getenv("TOP"))NT=atoi(getenv("TOP")); if(getenv("NOSTEPMIDDLE"))nostep=1; if(getenv("STEPMODE"))stepmode=atoi(getenv("STEPMODE")); if(getenv("PREFIX"))PREFIX=atoi(getenv("PREFIX"));
 top=calloc(NT,sizeof(Hit));
 Q=malloc(sizeof(float)*456976);FILE*f=fopen(argv[1],"rb");fread(Q,sizeof(float),456976,f);fclose(f);
 const char*ct=argv[2];n=strlen(ct);for(int i=0;i<n;i++)C[i]=ct[i]-'A';
 K=strlen(argv[3]);for(int i=0;i<K;i++)CR[i]=argv[3][i]-'A';
 for(int r=0;r<10;r++)for(int i=0;i<26;i++){fw[r][i]=W[r][i]-65;bw[r][W[r][i]-65]=i;}
 for(int r=0;r<8;r++)for(const char*c=NOT[r];*c;c++)notch[r][*c-65]=1;
 for(int i=0;i<26;i++)pb[i]=i;
 if(argc>6&&strcmp(argv[6],"-")){char tmp[256];strcpy(tmp,argv[6]);for(char*t=strtok(tmp," ");t;t=strtok(NULL," ")){int a=t[0]-'A',b=t[1]-'A';pb[a]=b;pb[b]=a;}}
 const char*ls=argc>7?argv[7]:"ABCDEFGHIJKLMNOPQRSTUVWXYZ";
 /* build reflector list */
 int nref=0;static int refl[128][26];char rname[128][8];
 for(const char*c=argv[5];*c;c++){
  if(*c>='A'&&*c<='C'){for(int i=0;i<26;i++)refl[nref][i]=RW[*c-'A'][i]-65;sprintf(rname[nref],"%c",*c);nref++;}
  else if(*c=='b'||*c=='c'){int th=(*c=='b')?3:4;
   for(int g=8;g<10;g++)for(int off=0;off<26;off++){
    for(int x=0;x<26;x++){int y=(fw[g][(x+off)%26]-off+26)%26;y=RW[th][y]-65;y=(bw[g][(y+off)%26]-off+26)%26;refl[nref][x]=y;}
    sprintf(rname[nref],"%c%c%c",*c,g==8?'b':'g',off+'A');nref++;}}
 }
 for(int r=0;r<nref;r++)for(int x=0;x<26;x++)if(refl[r][refl[r][x]]!=x||refl[r][x]==x){fprintf(stderr,"bad reflector %s\n",rname[r]);return 1;}
 char rs[16];strcpy(rs,argv[4]);int rep=0;int nr=0,rl[10];for(char*c=rs;*c;c++){if(*c=='r')rep=1;else rl[nr++]=*c-'1';}
 long tested=0,passed=0;
 for(int a=0;a<nr;a++)for(int b=0;b<nr;b++)for(int c=0;c<nr;c++){
  if(!rep&&(a==b||a==c||b==c))continue;
  int ro[3]={rl[a],rl[b],rl[c]};
  for(int r=0;r<nref;r++)for(const char*L=ls;*L;L++)for(int pm=0;pm<26;pm++)for(int pr=0;pr<26;pr++)
   for(int rm=0;rm<26;rm++)for(int rr=0;rr<26;rr++){
    int p[3]={*L-'A',pm,pr},rg[3]={0,rm,rr};tested++;
    int ok=1;
    for(int i=0;i<K;i++){stepit(ro,p);if(encl(ro,refl[r],p,rg,C[i])!=CR[i]){ok=0;break;}}
    if(!ok)continue;
    passed++;
    int P[1024];int q[3]={*L-'A',pm,pr};
    for(int i=0;i<n;i++){stepit(ro,q);P[i]=encl(ro,refl[r],q,rg,C[i]);}
    double s=0;int nn=PREFIX>0&&PREFIX<n?PREFIX:n;for(int i=0;i+3<nn;i++)s+=Q[((P[i]*26+P[i+1])*26+P[i+2])*26+P[i+3]];
    Hit h;h.s=s/(nn-3);memcpy(h.o,ro,sizeof(ro));strcpy(h.rname,rname[r]);h.p[0]=*L-'A';h.p[1]=pm;h.p[2]=pr;h.rm=rm;h.rr=rr;add(h);
   }
 }
 qsort(top,nt,sizeof(Hit),cmp);
 fprintf(stderr,"tested %ld passed-crib %ld\n",tested,passed);
 for(int i=0;i<nt;i++){Hit*h=&top[i];printf("%.4f %d-%d-%d %s start %c%c%c rings A%c%c\n",h->s,h->o[0]+1,h->o[1]+1,h->o[2]+1,h->rname,
   h->p[0]+65,h->p[1]+65,h->p[2]+65,h->rm+65,h->rr+65);}
 return 0;}
