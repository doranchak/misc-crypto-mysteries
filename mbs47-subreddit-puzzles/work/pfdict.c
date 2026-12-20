/* pfdict.c: dictionary attack on a digraph ciphertext: for each keyword build a keyed 5x5 square and try
   Playfair (0), Four-square with the same key in both squares (1), Two-square vertical (2), Two-square horizontal (3).
   Prints the top results by mean quadgram log-prob.  usage: pfdict CIPHERTEXT_FILE KEYS_FILE TOPN */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static float *Q; static int ct[2000], n;
static const char *A25="ABCDEFGHIKLMNOPQRSTUVWXYZ";
static int L(char c){ return c-'A'; }
typedef struct { double s; int mode; char key[64]; } R;
static R top[200]; static int ntop=0, TOPN;
static void push(double s,int mode,const char*key){
  if(ntop<TOPN){ top[ntop].s=s; top[ntop].mode=mode; strncpy(top[ntop].key,key,63); ntop++; return; }
  int w=0; for(int i=1;i<ntop;i++) if(top[i].s<top[w].s) w=i;
  if(s>top[w].s){ top[w].s=s; top[w].mode=mode; strncpy(top[w].key,key,63); }
}
static double sc(const int*p){ double s=0; for(int i=0;i+3<n;i++) s+=Q[((p[i]*26+p[i+1])*26+p[i+2])*26+p[i+3]]; return s/(n-3); }
int main(int argc,char**argv){
  TOPN=atoi(argv[3]);
  Q=malloc(sizeof(float)*456976); FILE*qf=fopen("data/quad_en.f32","rb"); fread(Q,4,456976,qf); fclose(qf);
  FILE*f=fopen(argv[1],"r"); int c; n=0; while((c=fgetc(f))!=EOF){ if(c>='a'&&c<='z')c-=32; if(c=='J')c='I'; if(c>='A'&&c<='Z') ct[n++]=c; } fclose(f); if(n%2)n--;
  FILE*kf=fopen(argv[2],"r"); char line[256]; int pt[2000];
  while(fgets(line,256,kf)){
    char sq[26]; int used[26]={0}; int k=0;
    for(char*p=line;*p;p++){ char ch=*p; if(ch>='a'&&ch<='z')ch-=32; if(ch=='J')ch='I'; if(ch<'A'||ch>'Z')continue; if(!used[ch-'A']){used[ch-'A']=1; sq[k++]=ch;} }
    if(k<2) continue;
    for(int i=0;i<25;i++){ char ch=A25[i]; if(!used[ch-'A']){used[ch-'A']=1; sq[k++]=ch;} }
    int pos[26]; for(int i=0;i<25;i++) pos[sq[i]-'A']=i;
    int ap[26]; for(int i=0;i<25;i++) ap[A25[i]-'A']=i;
    for(int mode=0;mode<4;mode++){
      for(int i=0;i<n;i+=2){
        int a=pos[ct[i]-'A'], b=pos[ct[i+1]-'A']; int ra=a/5,ca=a%5,rb=b/5,cb=b%5; char x,y;
        if(mode==0){
          if(ra==rb){ x=sq[ra*5+(ca+4)%5]; y=sq[rb*5+(cb+4)%5]; }
          else if(ca==cb){ x=sq[((ra+4)%5)*5+ca]; y=sq[((rb+4)%5)*5+cb]; }
          else { x=sq[ra*5+cb]; y=sq[rb*5+ca]; }
        } else if(mode==1){ x=A25[ra*5+cb]; y=A25[rb*5+ca]; }
        else if(mode==2){ /* two-square vertical, both squares same key: same column -> transparent */
          if(ca==cb){ x=ct[i]; y=ct[i+1]; } else { x=sq[ra*5+cb]; y=sq[rb*5+ca]; } }
        else { if(ra==rb){ x=ct[i+1]; y=ct[i]; } else { x=sq[ra*5+cb]; y=sq[rb*5+ca]; } }
        pt[i]=L(x); pt[i+1]=L(y);
      }
      line[strcspn(line,"\n")]=0;
      push(sc(pt),mode,line);
    }
  }
  for(int i=0;i<ntop;i++) for(int j=i+1;j<ntop;j++) if(top[j].s>top[i].s){ R t=top[i]; top[i]=top[j]; top[j]=t; }
  for(int i=0;i<ntop;i++) printf("%.3f mode=%d key=%s\n",top[i].s,top[i].mode,top[i].key);
}
