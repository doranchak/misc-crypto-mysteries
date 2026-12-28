/* qsolve.c - Quagmire-II style solver for  c = sigma(p + k[i mod P])  with known word breaks.
   Unknowns: pos = sigma^-1 (code -> Z26) and P key shifts (k0 fixed = 0, rotation symmetry).
   Phase 1: simulated annealing over pos; every candidate pos is scored with the EXACT best keys,
            found by a cyclic Viterbi DP over the P columns (bigram + word-boundary model).
   Phase 2: polish with a 4-gram (27 symbols) model: hill-climb over pos swaps / key changes.
   usage: qsolve ct.txt lmprefix P iters T0 seed restarts [truthfile]                         */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#define MAXN 2000
int N, P, y[MAXN], wl[400], nw, st[MAXN], en[MAXN];
float bi[27][27], BB[52][52], S2[52], E2[52], q4[27*27*27*27];
int npair, pa[MAXN], pcol[MAXN];               /* pair (t,t+1) inside a word: pa = t */
float W[64][26][26], U[64][26], KU[26], KB[26][26]; int keylm = 0;
float PS[8][52], PP[19][52][52], PPR[19][52][64]; int usepos = 0;
const float *ptab[MAXN], *ptabr[MAXN], *ust[MAXN], *uen[MAXN];
unsigned long long rs = 88172645463325252ULL;
static inline unsigned xr(void){ rs ^= rs << 13; rs ^= rs >> 7; rs ^= rs << 17; return (unsigned)rs; }
static inline double ur(void){ return (xr() >> 8) / 16777216.0; }
void loadf(const char *fn, float *a, int n){ FILE *f = fopen(fn, "rb"); if(!f){perror(fn); exit(1);} if(fread(a, 4, n, f) != (size_t)n){fprintf(stderr,"short %s\n",fn); exit(1);} fclose(f); }
double dp(const int *pos, int *key){
  memset(W, 0, sizeof(float) * P * 676); memset(U, 0, sizeof(float) * P * 26);
  for(int t = 0; t < N; t++){
    int u = pos[y[t]] + 26, i = t % P;
    if(ust[t]){ const float *S = ust[t]; for(int a = 0; a < 26; a++) U[i][a] += S[u - a]; }
    if(uen[t]){ const float *E = uen[t]; for(int a = 0; a < 26; a++) U[i][a] += E[u - a]; }
  }
  for(int q = 0; q < npair; q++){
    int t = pa[q], i = pcol[q], u = pos[y[t]] + 26, v = pos[y[t+1]] + 26; const float (*T)[52] = (const float (*)[52]) ptab[q];
    for(int a = 0; a < 26; a++){ const float *r = T[u - a]; float *w = W[i][a]; for(int b = 0; b < 26; b++) w[b] += r[v - b]; }
  }
  /* cyclic DP; k0 = 0 (rotation symmetry) unless a key LM is used, then k0 runs over all 26 values */
  static float V[64][26]; static unsigned char BK[64][26];
  float gbest = -1e30f; int gr = 0, gbb = 0; static unsigned char GBK[64][26];
  int nr = keylm ? 26 : 1;
  for(int r = 0; r < nr; r++){
    for(int b = 0; b < 26; b++){ V[1][b] = U[0][r] + W[0][r][b] + U[1 % P][b] + (keylm ? KU[r] + KB[r][b] : 0); BK[1][b] = r; }
    for(int i = 1; i < P - 1; i++){
      for(int c = 0; c < 26; c++){ float best = -1e30f; int bb = 0;
        if(keylm){ for(int b = 0; b < 26; b++){ float s = V[i][b] + W[i][b][c] + KB[b][c]; if(s > best){best = s; bb = b;} } }
        else { for(int b = 0; b < 26; b++){ float s = V[i][b] + W[i][b][c]; if(s > best){best = s; bb = b;} } }
        V[i+1][c] = best + U[i+1][c]; BK[i+1][c] = bb; }
    }
    float best = -1e30f; int bb = 0;
    for(int b = 0; b < 26; b++){ float s = V[P-1][b] + W[P-1][b][r]; if(s > best){best = s; bb = b;} }
    if(best > gbest){ gbest = best; gr = r; gbb = bb; if(key) memcpy(GBK, BK, sizeof BK); }
  }
  if(key){ key[0] = gr; key[P-1] = gbb; for(int i = P - 1; i > 1; i--) key[i-1] = GBK[i][key[i]]; }
  return gbest;
}
double q4score(const int *pos, const int *key){
  /* text = _ w1 _ w2 _ ... _ */
  int a = 26, b = 26, c = 26; double s = 0; int t = 0;
  for(int w = 0; w < nw; w++){
    for(int j = 0; j < wl[w]; j++, t++){ int d = (pos[y[t]] - key[t % P] + 26) % 26; if(w > 0 || j > 0 || 1) s += q4[((a*27+b)*27+c)*27+d]; a = b; b = c; c = d; }
    s += q4[((a*27+b)*27+c)*27+26]; a = b; b = c; c = 26;
  }
  return s;
}
void show(const int *pos, const int *key, FILE *f){
  int t = 0; for(int w = 0; w < nw; w++){ for(int j = 0; j < wl[w]; j++, t++) fputc('a' + (pos[y[t]] - key[t % P] + 26) % 26, f); fputc(w < nw - 1 ? ' ' : '\n', f); }
}

/* fast score-only DP (no key backtracking, no key LM), vectorisable loops */
float BR[52][64];
void init_fast(void){ for(int x = 0; x < 52; x++) for(int j = 0; j < 52; j++) BR[x][j] = BB[x][51 - j]; }
/* set up per-position model pointers; call after BB/S2/E2 and pairs are built. prefix.pos used when USEPOS env set */
void setup_model(const char *lmprefix){
  init_fast();
  if(getenv("USEPOS")){ usepos = 1; char fn[512]; static float raw[8*26 + 19*26*26]; sprintf(fn, "%s.pos", lmprefix); loadf(fn, raw, 8*26 + 19*26*26);
    for(int c = 0; c < 8; c++) for(int x = 0; x < 52; x++) PS[c][x] = raw[c*26 + x % 26];
    for(int c = 0; c < 19; c++) for(int x = 0; x < 52; x++) for(int z = 0; z < 52; z++) PP[c][x][z] = raw[8*26 + (c*26 + x % 26)*26 + z % 26];
    for(int c = 0; c < 19; c++) for(int x = 0; x < 52; x++) for(int j = 0; j < 52; j++) PPR[c][x][j] = PP[c][x][51 - j]; }
  int t = 0, q = 0;
  for(int w = 0; w < nw; w++){ int L = wl[w];
    for(int j = 0; j < L; j++, t++){
      if(usepos){ ust[t] = (j == 0) ? PS[(L < 8 ? L : 8) - 1] : 0; uen[t] = 0; }
      else { ust[t] = (j == 0) ? S2 : 0; uen[t] = (j == L - 1) ? E2 : 0; }
      if(j < L - 1){ int pc;
        if(L <= 6){ int base[7] = {0, 0, 0, 1, 3, 6, 10}; pc = base[L] + j; }
        else pc = (j == 0) ? 15 : (j == 1) ? 16 : (j == L - 2) ? 18 : 17;
        if(usepos){ ptab[q] = &PP[pc][0][0]; ptabr[q] = &PPR[pc][0][0]; } else { ptab[q] = &BB[0][0]; ptabr[q] = &BR[0][0]; }
        q++; }
    } }
}
double dpscore(const int *pos){
  static float Wf[64][26][32] __attribute__((aligned(32))), Uf[64][32] __attribute__((aligned(32)));
  memset(Wf, 0, sizeof(float) * P * 26 * 32); memset(Uf, 0, sizeof(float) * P * 32);
  for(int t = 0; t < N; t++){
    int u = pos[y[t]] + 26, i = t % P;
    if(ust[t]){ const float *S = ust[t]; for(int a = 0; a < 26; a++) Uf[i][a] += S[u - a]; }
    if(uen[t]){ const float *E = uen[t]; for(int a = 0; a < 26; a++) Uf[i][a] += E[u - a]; }
  }
  for(int q = 0; q < npair; q++){
    int t = pa[q], i = pcol[q], u = pos[y[t]] + 26, v = pos[y[t+1]] + 26; const float (*TR)[64] = (const float (*)[64]) ptabr[q];
    for(int a = 0; a < 26; a++){ const float *r = TR[u - a] + 51 - v; float *w = Wf[i][a]; for(int b = 0; b < 26; b++) w[b] += r[b]; }
  }
  float V[32] __attribute__((aligned(32))), V2[32] __attribute__((aligned(32)));
  for(int b = 0; b < 26; b++) V[b] = Uf[0][0] + Wf[0][0][b] + Uf[1 % P][b];
  for(int i = 1; i < P - 1; i++){
    for(int c = 0; c < 26; c++) V2[c] = -1e30f;
    for(int b = 0; b < 26; b++){ float vb = V[b]; const float *w = Wf[i][b]; for(int c = 0; c < 26; c++){ float s = vb + w[c]; V2[c] = s > V2[c] ? s : V2[c]; } }
    for(int c = 0; c < 26; c++) V[c] = V2[c] + Uf[i+1][c];
  }
  float best = -1e30f;
  for(int b = 0; b < 26; b++){ float s = V[b] + Wf[P-1][b][0]; if(s > best) best = s; }
  return best;
}
