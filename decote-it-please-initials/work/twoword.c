// two-word periodic keys (w1+w2) from a word list against one ciphertext; vig/beau/var; keeps top 15
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
float Q[456976]; int n,c[400];
char W[20000][24]; int WL[20000]; int nw;
typedef struct{double s;int a,b,m;}R; R top[15];
void push(double s,int a,int b,int m){ if(s<=top[14].s) return; int i=14; while(i>0&&top[i-1].s<s){top[i]=top[i-1];i--;} top[i].s=s;top[i].a=a;top[i].b=b;top[i].m=m;}
int main(int argc,char**argv){FILE*f=fopen(argv[1],"rb");fread(Q,4,456976,f);fclose(f);
 char*s=argv[2];n=strlen(s);for(int i=0;i<n;i++)c[i]=s[i]-'A';
 int maxw=atoi(argv[4]);
 FILE*g=fopen(argv[3],"r"); char buf[256]; nw=0;
 while(fgets(buf,256,g)&&nw<maxw){char w[64];long cnt; if(sscanf(buf,"%63s",w)!=1)continue; int L=strlen(w),ok=1; if(L<2||L>20)continue;
  for(int i=0;i<L;i++){ if(w[i]>='a'&&w[i]<='z') w[i]-=32; if(w[i]<'A'||w[i]>'Z'){ok=0;break;} } if(!ok)continue; strcpy(W[nw],w); WL[nw]=L; nw++;}
 fclose(g); for(int i=0;i<15;i++) top[i].s=-99;
 int key[64],p[400];
 for(int a=0;a<nw;a++) for(int b=0;b<nw;b++){
   int L=WL[a]+WL[b]; if(L>40) continue;
   for(int i=0;i<WL[a];i++) key[i]=W[a][i]-'A'; for(int i=0;i<WL[b];i++) key[WL[a]+i]=W[b][i]-'A';
   for(int m=0;m<3;m++){
     for(int i=0;i<n;i++){int k=key[i%L]; p[i]= m==0?(c[i]-k+26)%26 : m==1?(k-c[i]+26)%26 : (c[i]+k)%26;}
     double sc=0; for(int i=0;i<n-3;i++) sc+=Q[((p[i]*26+p[i+1])*26+p[i+2])*26+p[i+3]];
     push(sc/(n-3),a,b,m);
   }
 }
 for(int i=0;i<15;i++) printf("%.3f %s %s%s\n",top[i].s, top[i].m==0?"vig":top[i].m==1?"beau":"var", W[top[i].a],W[top[i].b]);
}
