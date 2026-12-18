// Crib search over constant-step transposition families.
// usage: prog <text> <minmatch_slack> crib1 crib2 ...
// Families: 1D progressions (mod section length) over row-aligned sections for widths in WLIST and whole text;
//           2D torus progressions over row-sections of grids H x W (W in WLIST).
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static int WL[]={26,22,13,11};
#define NW 4
int main(int argc,char**argv){
  const char*t=argv[1]; int N=strlen(t); int slack=atoi(argv[2]);
  // sections
  static int sa[5000],sb[5000]; int ns=0;
  for(int w=0;w<NW;w++){int W=WL[w]; if(N%W) continue;
    for(int a=0;a<N;a+=W) for(int b=a+W;b<=N;b+=W){int dup=0; for(int k=0;k<ns;k++) if(sa[k]==a&&sb[k]==b){dup=1;break;} if(!dup){sa[ns]=a;sb[ns]=b;ns++;}}}
  for(int ci=3;ci<argc;ci++){
    const char*c=argv[ci]; int L=strlen(c); int need=L-slack; if(need<3) need=L;
    long nh=0; int best=0; char bestdesc[256]=""; long nexact=0;
    // 1D
    for(int k=0;k<ns;k++){int a=sa[k],M=sb[k]-a; if(M<L) continue;
      for(int s=1;s<M;s++) for(int x=0;x<M;x++){
        int m=0,miss=0,p=x;
        for(int i=0;i<L;i++){ if(t[a+p]==c[i]) m++; else if(++miss>L-need && miss>L-best) break; p+=s; if(p>=M) p-=M; }
        if(m>best){best=m; snprintf(bestdesc,256,"1D sec[%d,%d) step %d start %d",a,a+M,s,a+x);}
        if(m>=need) nh++; if(m==L) {nexact++; printf("  EXACT %s: 1D sec[%d,%d) step %d start %d\n",c,a,a+M,s,a+x);}
      }}
    // 2D
    for(int w=0;w<NW;w++){int W=WL[w]; if(N%W) continue; int H=N/W;
      for(int r0=0;r0<H;r0++) for(int r1=r0+1;r1<=H;r1++){int h=r1-r0; if(h*W<L) continue;
        for(int dr=0;dr<h;dr++) for(int dc=0;dc<W;dc++){ if(!dr&&!dc) continue;
          for(int sr=0;sr<h;sr++) for(int sc=0;sc<W;sc++){
            int m=0,miss=0,r=sr,cc=sc;
            for(int i=0;i<L;i++){ if(t[(r0+r)*W+cc]==c[i]) m++; else if(++miss>L-need && miss>L-best) break; r+=dr; if(r>=h) r-=h; cc+=dc; if(cc>=W) cc-=W; }
            if(m>best){best=m; snprintf(bestdesc,256,"2D %dx%d rows[%d,%d) step(%d,%d) start(%d,%d)",H,W,r0,r1,dr,dc,sr,sc);}
            if(m>=need) nh++; if(m==L){nexact++; printf("  EXACT %s: 2D %dx%d rows[%d,%d) step(%d,%d) start(%d,%d)\n",c,H,W,r0,r1,dr,dc,sr,sc);}
          }}}}
    printf("%-16s L=%2d best %2d  hits>=%d: %ld  exact %ld  [%s]\n",c,L,best,need,nh,nexact,bestdesc); fflush(stdout);
  }
}
