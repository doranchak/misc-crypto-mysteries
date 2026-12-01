// Many-to-one ("letter group") substitution solver.
// Each plaintext letter A-Z belongs to exactly one colour group; ciphertext = group per letter.
// Given a group assignment, the best plaintext is found by Viterbi under a 5-gram byte table.
// Simulated annealing over the assignment.
// usage: groupsolve g5.bin SYMBOLS iters restarts seed maxgroup [fixed]
//   SYMBOLS: string over symbol chars; distinct chars become groups (in order of first appearance)
//   fixed: optional "A=s,B=t,..." letter->symbol pins
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <time.h>

static unsigned char *G5;
static int N, K;
static int sym[512];
static char symch[32];
static int MAXG = 6;

static unsigned long long rs = 88172645463325252ULL;
static inline unsigned long long xr(void){ rs ^= rs << 13; rs ^= rs >> 7; rs ^= rs << 17; return rs; }
static inline double ur(void){ return (xr() >> 11) * (1.0/9007199254740992.0); }

// Viterbi: state = last 4 letters (indices into candidate lists). Use generic arrays.
// cand[g][j] = letter, csize[g]
static int cand[32][26], csize[32];
static int fixedmap[26];

#define MAXS 4096
static float dpA[MAXS], dpB[MAXS];
static int *bp; // backpointers [N][MAXS]

static double viterbi(int *out){
    // positions 0..N-1, candidate list for pos i: group sym[i]
    // state at position i (i>=3): (c_{i-3},c_{i-2},c_{i-1},c_i) packed as index with radices of sizes
    // For i<3 we just enumerate prefixes.
    // We simply handle with state = up to 4 letters packed base 26 hashed into compact via sizes.
    int s0=csize[sym[0]], s1=csize[sym[1]], s2=csize[sym[2]], s3=csize[sym[3]];
    // init state for i=3: all combos, score 0
    int nst = s0*s1*s2*s3;
    if (nst>MAXS) return -1e18;
    for(int a=0;a<nst;a++) dpA[a]=0.0f;
    int r0=s0,r1=s1,r2=s2,r3=s3; // radices of current window (positions i-3..i)
    float *cur=dpA,*nxt=dpB;
    for(int i=4;i<N;i++){
        int s4=csize[sym[i]];
        int nn = r1*r2*r3*s4;
        if (nn>MAXS) return -1e18;
        for(int k=0;k<nn;k++){ nxt[k]=-1e30f; }
        int *bpi = bp + (size_t)i*MAXS;
        const int *L0=cand[sym[i-4]],*L1=cand[sym[i-3]],*L2=cand[sym[i-2]],*L3=cand[sym[i-1]],*L4=cand[sym[i]];
        for(int a=0;a<r0;a++) for(int b=0;b<r1;b++) for(int c=0;c<r2;c++) for(int d=0;d<r3;d++){
            int st=((a*r1+b)*r2+c)*r3+d;
            float v=cur[st]; if(v<-1e29f) continue;
            int base=(((L0[a]*26+L1[b])*26+L2[c])*26+L3[d])*26;
            int nb=((b*r2+c)*r3+d)*s4;
            for(int e=0;e<s4;e++){
                float w=v+G5[base+L4[e]];
                if(w>nxt[nb+e]){ nxt[nb+e]=w; bpi[nb+e]=a; }
            }
        }
        float *t=cur;cur=nxt;nxt=t;
        r0=r1;r1=r2;r2=r3;r3=s4;
    }
    int nst2=r0*r1*r2*r3; float best=-1e30f; int bs=0;
    for(int k=0;k<nst2;k++) if(cur[k]>best){best=cur[k];bs=k;}
    if(out){
        // backtrack
        int d=bs%r3, t=bs/r3; int c=t%r2; t/=r2; int b=t%r1; int a=t/r1;
        int idx[512];
        idx[N-1]=d; idx[N-2]=c; idx[N-3]=b; idx[N-4]=a;
        // radices going back
        for(int i=N-1;i>=4;i--){
            // state at i: (idx[i-3],idx[i-2],idx[i-1],idx[i]) with radices csize of those
            int q1=csize[sym[i-3]],q2=csize[sym[i-2]],q3=csize[sym[i-1]],q4=csize[sym[i]];
            int st=((idx[i-3]*q2+idx[i-2])*q3+idx[i-1])*q4+idx[i];
            (void)q1;
            idx[i-4]=bp[(size_t)i*MAXS+st];
        }
        for(int i=0;i<N;i++) out[i]=cand[sym[i]][idx[i]];
    }
    return best;
}

static int map_[26];
static void build(void){
    for(int g=0;g<K;g++) csize[g]=0;
    for(int l=0;l<26;l++){ int g=map_[l]; cand[g][csize[g]++]=l; }
}
static int valid(void){
    for(int g=0;g<K;g++) if(csize[g]<1||csize[g]>MAXG) return 0;
    return 1;
}


typedef struct { double s; int cut[8]; } Res;
static Res top[64]; static int ntop=0, TOPN=25;
static void push(double s,int*cut,int k){
    if(ntop<TOPN){ top[ntop].s=s; memcpy(top[ntop].cut,cut,sizeof(int)*8); ntop++; }
    else { int w=0; for(int i=1;i<ntop;i++) if(top[i].s<top[w].s) w=i; if(s>top[w].s){ top[w].s=s; memcpy(top[w].cut,cut,sizeof(int)*8);} }
}
static int sz[8]; static long cnt=0;
static void rec(int g,int rem){
        if(g==K-1){ if(rem<1||rem>MAXG) return; sz[g]=rem;
            int l=0; for(int q=0;q<K;q++) for(int j=0;j<sz[q];j++) map_[l++]=q;
            build(); double s=viterbi(NULL); cnt++;
            push(s,sz,K); return; }
        for(int v=1; v<=MAXG && v<=rem-(K-1-g); v++){ sz[g]=v; rec(g+1,rem-v); }
    }

int main(int argc,char**argv){
    // usage: enumsplit g5.bin SYMBOLS ORDER maxg
    FILE*f=fopen(argv[1],"rb"); G5=malloc(11881376); fread(G5,1,11881376,f); fclose(f);
    const char*S=argv[2]; const char*ORD=argv[3]; MAXG=atoi(argv[4]);
    N=strlen(S); K=strlen(ORD);
    for(int k=0;k<K;k++) symch[k]=ORD[k];
    for(int i=0;i<N;i++){ int g=-1; for(int k=0;k<K;k++) if(symch[k]==S[i]) g=k; if(g<0){fprintf(stderr,"sym %c not in order\n",S[i]);return 1;} sym[i]=g; }
    bp=malloc((size_t)N*MAXS*sizeof(int));
    int cut[8]; // sizes
    // enumerate compositions of 26 into K parts each in [1,MAXG]
    // recursive via stack
    rec(0,26);
    // sort top
    for(int i=0;i<ntop;i++) for(int j=i+1;j<ntop;j++) if(top[j].s>top[i].s){Res t=top[i];top[i]=top[j];top[j]=t;}
    int out[512];
    printf("order %s evaluated %ld\n",ORD,cnt);
    for(int i=0;i<ntop;i++){
        int l=0; for(int q=0;q<K;q++) for(int j=0;j<top[i].cut[q];j++) map_[l++]=q; build(); viterbi(out);
        printf("%.0f ",top[i].s);
        for(int g=0;g<K;g++){ printf("%c=",symch[g]); for(int j=0;j<csize[g];j++) putchar('A'+cand[g][j]); putchar(' ');}
        for(int q=0;q<N;q++) putchar('A'+out[q]); printf("\n");
    }
    return 0;
}
