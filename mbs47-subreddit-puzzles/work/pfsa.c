/* pfsa.c: simulated annealing solver for Playfair (mode 0) and Four-square (mode 1) on a pooled ciphertext.
   Ciphertext: letters A-Z (J->I), even length (pairs). Score: English quadgram log-probs (data/quad_en.f32, 26^4 floats).
   usage: pfsa MODE CIPHERTEXT_FILE RESTARTS ITERS SEED */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
static float *Q;
static int ct[4000], n;
static const char *A25 = "ABCDEFGHIKLMNOPQRSTUVWXYZ";
static int idx25(char c){ for(int i=0;i<25;i++) if(A25[i]==c) return i; return -1; }
static double rnd(){ return rand()/(RAND_MAX+1.0); }
static int pt[4000];
static double scoreq(const int *p, int len){
  double s=0; for(int i=0;i+3<len;i++) s+=Q[((p[i]*26+p[i+1])*26+p[i+2])*26+p[i+3]]; return s; }
static int let(int i25){ return A25[i25]-'A'; }
static void pf_dec(const int *sq, int *out){ /* sq: pos->letter(0..24), need inverse */
  int pos[25]; for(int i=0;i<25;i++) pos[sq[i]]=i;
  for(int i=0;i<n;i+=2){
    int a=pos[ct[i]], b=pos[ct[i+1]]; int ra=a/5,ca=a%5,rb=b/5,cb=b%5; int x,y;
    if(ra==rb){ x=ra*5+(ca+4)%5; y=rb*5+(cb+4)%5; }
    else if(ca==cb){ x=((ra+4)%5)*5+ca; y=((rb+4)%5)*5+cb; }
    else { x=ra*5+cb; y=rb*5+ca; }
    out[i]=let(sq[x]); out[i+1]=let(sq[y]);
  }
}
static void fs_dec(const int *s2, const int *s3, int *out){
  int p2[25],p3[25]; for(int i=0;i<25;i++){ p2[s2[i]]=i; p3[s3[i]]=i; }
  for(int i=0;i<n;i+=2){
    int a=p2[ct[i]], b=p3[ct[i+1]]; int r1=a/5,c2=a%5,r2=b/5,c1=b%5;
    out[i]=let(r1*5+c1); out[i+1]=let(r2*5+c2);
  }
}
static void mutate(int *sq){
  int t=rand()%10;
  if(t<7){ int a=rand()%25,b=rand()%25; int x=sq[a]; sq[a]=sq[b]; sq[b]=x; }
  else if(t==7){ int r1=rand()%5,r2=rand()%5; for(int c=0;c<5;c++){int x=sq[r1*5+c]; sq[r1*5+c]=sq[r2*5+c]; sq[r2*5+c]=x;} }
  else if(t==8){ int c1=rand()%5,c2=rand()%5; for(int r=0;r<5;r++){int x=sq[r*5+c1]; sq[r*5+c1]=sq[r*5+c2]; sq[r*5+c2]=x;} }
  else { int tmp[25]; for(int i=0;i<25;i++) tmp[i]=sq[24-i]; memcpy(sq,tmp,sizeof tmp); }
}
int main(int argc,char**argv){
  int mode=atoi(argv[1]); FILE*f=fopen(argv[2],"r"); int restarts=atoi(argv[3]); long iters=atol(argv[4]); srand(atoi(argv[5]));
  Q=malloc(sizeof(float)*26*26*26*26); FILE*qf=fopen("data/quad_en.f32","rb"); fread(Q,sizeof(float),26*26*26*26,qf); fclose(qf);
  int c; n=0; while((c=fgetc(f))!=EOF){ if(c>='a'&&c<='z') c-=32; if(c=='J') c='I'; if(c>='A'&&c<='Z') ct[n++]=idx25(c);} fclose(f);
  if(n%2) n--;
  double gbest=-1e18; int gsq[50];
  for(int r=0;r<restarts;r++){
    int sq[50]; for(int k=0;k<(mode?2:1);k++){ for(int i=0;i<25;i++) sq[k*25+i]=i; for(int i=24;i>0;i--){int j=rand()%(i+1); int x=sq[k*25+i]; sq[k*25+i]=sq[k*25+j]; sq[k*25+j]=x;} }
    if(mode) fs_dec(sq,sq+25,pt); else pf_dec(sq,pt);
    double cur=scoreq(pt,n), best=cur; int bsq[50]; memcpy(bsq,sq,sizeof sq);
    double T0=0.12*n/4.0;
    for(long it=0;it<iters;it++){
      double T=T0*(1.0-(double)it/iters)+0.05;
      int old[50]; memcpy(old,sq,sizeof sq);
      if(mode) mutate(sq+25*(rand()%2)); else mutate(sq);
      if(mode) fs_dec(sq,sq+25,pt); else pf_dec(sq,pt);
      double s=scoreq(pt,n);
      if(s>=cur || rnd()<exp((s-cur)/T)){ cur=s; if(s>best){best=s; memcpy(bsq,sq,sizeof sq);} }
      else memcpy(sq,old,sizeof sq);
    }
    if(best>gbest){ gbest=best; memcpy(gsq,bsq,sizeof bsq); }
    fprintf(stderr,"restart %d best %.3f per-quad %.3f\n",r,best,best/(n-3));
  }
  if(mode) fs_dec(gsq,gsq+25,pt); else pf_dec(gsq,pt);
  printf("%.4f\n",gbest/(n-3));
  for(int k=0;k<(mode?2:1);k++){ for(int i=0;i<25;i++) putchar(A25[gsq[k*25+i]]); putchar('\n'); }
  for(int i=0;i<n;i++) putchar('A'+pt[i]); putchar('\n');
  return 0;
}
