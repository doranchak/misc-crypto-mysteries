// SA: one periodic key shared by several ciphertexts (key restarts at each text); vig(0)/beau(1); prints score+key
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
float Q[456976]; int nt; int len[8]; int ct[8][400];
double score(int*key,int per,int mode,int (*c)[400]){
  double s=0; int cnt=0;
  for(int t=0;t<nt;t++){int p[400];for(int i=0;i<len[t];i++){int k=key[i%per];p[i]=mode==0?(c[t][i]-k+26)%26:(k-c[t][i]+26)%26;}
   for(int i=0;i<len[t]-3;i++){s+=Q[((p[i]*26+p[i+1])*26+p[i+2])*26+p[i+3]];cnt++;}}
  return s/cnt;}
double run(int per,int mode,int (*c)[400],int*bk){double best=-99;int key[64];
  for(int r=0;r<30;r++){for(int i=0;i<per;i++)key[i]=rand()%26;double s=score(key,per,mode,c);
   for(int it=0;it<20000;it++){double T=0.08*(1.0-(double)it/20000)+0.002;int i=rand()%per,old=key[i];key[i]=rand()%26;
    double s2=score(key,per,mode,c);if(s2>=s||exp((s2-s)/T)>(double)rand()/RAND_MAX)s=s2;else key[i]=old;
    if(s>best){best=s;memcpy(bk,key,sizeof(int)*per);}}}
  return best;}
int main(int argc,char**argv){FILE*f=fopen(argv[1],"rb");fread(Q,4,456976,f);fclose(f);
  int maxper=atoi(argv[2]); nt=argc-3; srand(777);
  static int sh[8][400];
  for(int t=0;t<nt;t++){len[t]=strlen(argv[t+3]);for(int i=0;i<len[t];i++)ct[t][i]=argv[t+3][i]-'A';
    memcpy(sh[t],ct[t],sizeof(int)*len[t]);for(int i=len[t]-1;i>0;i--){int j=rand()%(i+1);int x=sh[t][i];sh[t][i]=sh[t][j];sh[t][j]=x;}}
  for(int per=1;per<=maxper;per++)for(int mode=0;mode<2;mode++){int bk[64],nk[64];
    double b=run(per,mode,ct,bk),nb=run(per,mode,sh,nk);
    printf("per %2d %s best %.3f null %.3f key ",per,mode?"beau":"vig ",b,nb);for(int i=0;i<per;i++)putchar('A'+bk[i]);putchar('\n');fflush(stdout);}
}
