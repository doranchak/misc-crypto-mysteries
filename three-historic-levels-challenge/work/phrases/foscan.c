// model: k_i + c = s1*FO(q1)_i + s2*std(q2)_i ; FO = position in keyword alphabet built from q1 (first-occurrence numbering)
// test A: q1 from corpus (len L, lockstep repeat to 36): q2 = (k + c - s1*FO)/s2 -> LM score
// test B: q2 from corpus: rem = s1*(k + c - s2*std(q2)) must be an FO pattern (exact structural test)
#include <stdio.h>
#include <stdlib.h>
float L4[26*26*26*26];
int k[36]={0,5,16,4,16,0,18,18,12,13,14,7,21,22,19,4,2,8,1,18,23,6,16,12,6,5,7,10,17,13,12,23,17,1,11,10};
int isFO(int*r,int n){ int seen[26]={0}, mx=-1; for(int i=0;i<n;i++){ int v=r[i]; if(v<=mx){ if(!seen[v]) return 0; } else if(v==mx+1){ mx=v; seen[v]=1; } else return 0; } return mx+1; }
int main(int argc,char**argv){
  FILE*f=fopen(argv[1],"rb"); fread(L4,4,26*26*26*26,f); fclose(f);
  char fn[256]; sprintf(fn,"%s.let",argv[2]); f=fopen(fn,"rb"); fseek(f,0,2); long n=ftell(f); rewind(f); unsigned char*T=malloc(n); fread(T,1,n,f); fclose(f);
  sprintf(fn,"%s.ws",argv[2]); f=fopen(fn,"rb"); fseek(f,0,2); long nw=ftell(f)/4; rewind(f); int*WS=malloc(nw*4); fread(WS,4,nw,f); fclose(f);
  sprintf(fn,"%s.we",argv[2]); f=fopen(fn,"rb"); int*WE=malloc(nw*4); fread(WE,4,nw,f); fclose(f);
  float thr=atof(argv[3]); if(argc>4) for(int i=0;i<36;i++) k[i]=argv[4][i]-'a';
  int a[36], fo[36], b[36], r[36];
  for(long w=0; w<nw; w++){
    long st=WS[w];
    for(long e=w; e<nw && WE[e]-st<=36; e++){
      int L=WE[e]-st; if(L<4) continue;
      for(int i=0;i<36;i++) a[i]=T[st+(i%L)];
      // FO of the phrase (first L letters), repeated
      int map[26]; for(int x=0;x<26;x++) map[x]=-1; int nx=0;
      for(int i=0;i<L;i++){ if(map[a[i]]<0) map[a[i]]=nx++; }
      for(int i=0;i<36;i++) fo[i]=map[a[i]];
      int KA[26]; { int t=0; for(int x=0;x<26;x++) KA[x]=-1; int used[26]={0}; for(int i=0;i<L;i++) if(!used[a[i]]){used[a[i]]=1; KA[t++]=a[i];} for(int x=0;x<26;x++) if(!used[x]) KA[t++]=x; }
      for(int s1=-1;s1<=1;s1+=2) for(int s2=-1;s2<=1;s2+=2) for(int c=0;c<26;c++){
        // test A
        float s=0; int ok=1;
        for(int i=0;i<36;i++){ int v=((k[i]+c-s1*fo[i])%26+52)%26; b[i]= s2==1? v : (26-v)%26;
          if(i>=3){ s+=L4[((b[i-3]*26+b[i-2])*26+b[i-1])*26+b[i]]; if(s<thr*(i-2)-8){ok=0;break;} } }
        if(ok && s/33>thr){ printf("A %.3f L=%d s1=%d s2=%d c=%d pos=%ld q1=",s/33,L,s1,s2,c,st); for(int i=0;i<L;i++) putchar('a'+a[i]); printf(" q2="); for(int i=0;i<36;i++) putchar('a'+b[i]); putchar('\n'); }

        // test C: k+c = s1*std(q1) + s2*Kpos(q2), K = keyword alphabet of q1 ; test D: k+c = s1*FO(q1) + s2*Kpos(q2)
        for(int m=0;m<2;m++){
          float s=0; int ok=1;
          for(int i=0;i<36;i++){ int base = m==0 ? a[i] : fo[i]; int v=((k[i]+c-s1*base)%26+52)%26; if(s2==-1) v=(26-v)%26; b[i]=KA[v];
            if(i>=3){ s+=L4[((b[i-3]*26+b[i-2])*26+b[i-1])*26+b[i]]; if(s<thr*(i-2)-8){ok=0;break;} } }
          if(ok && s/33>thr){ printf("%c %.3f L=%d s1=%d s2=%d c=%d pos=%ld q1=",m==0?'C':'D',s/33,L,s1,s2,c,st); for(int i=0;i<L;i++) putchar('a'+a[i]); printf(" q2="); for(int i=0;i<36;i++) putchar('a'+b[i]); putchar('\n'); }
        }
        // test B (a = q2)
        for(int i=0;i<36;i++){ int v=k[i]+c-s2*a[i]; v= s1*v; r[i]=((v%26)+26)%26; }
        int d=isFO(r,36); if(d && d<=22){ printf("B FO d=%d L=%d s1=%d s2=%d c=%d pos=%ld q2=",d,L,s1,s2,c,st); for(int i=0;i<L;i++) putchar('a'+a[i]); printf(" fo="); for(int i=0;i<36;i++) printf("%d,",r[i]); putchar('\n'); }
      }
    }
  }
}
