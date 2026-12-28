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
unsigned long long rs = 88172645463325252ULL;
static inline unsigned xr(void){ rs ^= rs << 13; rs ^= rs >> 7; rs ^= rs << 17; return (unsigned)rs; }
static inline double ur(void){ return (xr() >> 8) / 16777216.0; }
void loadf(const char *fn, float *a, int n){ FILE *f = fopen(fn, "rb"); if(!f){perror(fn); exit(1);} if(fread(a, 4, n, f) != (size_t)n){fprintf(stderr,"short %s\n",fn); exit(1);} fclose(f); }
double dp(const int *pos, int *key){
  memset(W, 0, sizeof(float) * P * 676); memset(U, 0, sizeof(float) * P * 26);
  for(int t = 0; t < N; t++){
    int u = pos[y[t]] + 26, i = t % P;
    if(st[t]) for(int a = 0; a < 26; a++) U[i][a] += S2[u - a];
    if(en[t]) for(int a = 0; a < 26; a++) U[i][a] += E2[u - a];
  }
  for(int q = 0; q < npair; q++){
    int t = pa[q], i = pcol[q], u = pos[y[t]] + 26, v = pos[y[t+1]] + 26;
    for(int a = 0; a < 26; a++){ const float *r = BB[u - a]; float *w = W[i][a]; for(int b = 0; b < 26; b++) w[b] += r[v - b]; }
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
int main(int argc, char **argv){
  if(argc < 8){ fprintf(stderr, "usage\n"); return 1; }
  FILE *f = fopen(argv[1], "r"); char line[20000];
  fgets(line, sizeof line, f); { char *p = strtok(line, " \n"); while(p){ y[N++] = atoi(p); p = strtok(0, " \n"); } }
  fgets(line, sizeof line, f); { char *p = strtok(line, " \n"); while(p){ wl[nw++] = atoi(p); p = strtok(0, " \n"); } }
  fclose(f);
  char fn[512]; sprintf(fn, "%s.bi", argv[2]); loadf(fn, &bi[0][0], 729); sprintf(fn, "%s.q4", argv[2]); loadf(fn, q4, 531441);
  if(getenv("KEYLM")){ keylm = 1; sprintf(fn, "%s.kuni", getenv("KEYLM")); loadf(fn, KU, 26); sprintf(fn, "%s.kbi", getenv("KEYLM")); loadf(fn, &KB[0][0], 676); double kw = getenv("KW") ? atof(getenv("KW")) : 1.0; for(int i = 0; i < 26; i++){ KU[i] *= kw; for(int j = 0; j < 26; j++) KB[i][j] *= kw; } }
  P = atoi(argv[3]); long iters = atol(argv[4]); double T0 = atof(argv[5]); rs += 7919ULL * atoi(argv[6]); int R = atoi(argv[7]); double T1 = getenv("T1") ? atof(getenv("T1")) : 0.3; int geo = getenv("T1") != 0;
  for(int i = 0; i < 52; i++){ S2[i] = bi[26][i % 26]; E2[i] = bi[i % 26][26]; for(int j = 0; j < 52; j++) BB[i][j] = bi[i % 26][j % 26]; }
  { int t = 0; for(int w = 0; w < nw; w++){ for(int j = 0; j < wl[w]; j++, t++){ st[t] = (j == 0); en[t] = (j == wl[w] - 1); if(j < wl[w] - 1){ pa[npair] = t; pcol[npair] = t % P; npair++; } } } }
  int tpos[26], tkey[64], havetruth = 0;
  if(argc > 8){ FILE *g = fopen(argv[8], "r"); fgets(line, sizeof line, g); fgets(line, sizeof line, g); char *p = strtok(line, ",\n"); for(int i = 0; i < 26; i++){ tpos[i] = atoi(p); p = strtok(0, ",\n"); }
    fgets(line, sizeof line, g); p = strtok(line, ",\n"); for(int i = 0; i < P; i++){ tkey[i] = atoi(p); p = strtok(0, ",\n"); } fclose(g); havetruth = 1;
    /* normalise truth so that k0 = 0 */ int r = keylm ? 0 : tkey[0]; for(int i = 0; i < 26; i++) tpos[i] = (tpos[i] - r + 26) % 26; for(int i = 0; i < P; i++) tkey[i] = (tkey[i] - r + 26) % 26;
    int k2[64]; double s = dp(tpos, k2); int agree = 0; for(int i = 0; i < P; i++) agree += k2[i] == tkey[i];
    printf("TRUTH dp=%.2f q4=%.2f (dp keys agree %d/%d)\n", s, q4score(tpos, tkey), agree, P); fflush(stdout); }
  for(int r = 0; r < R; r++){
    int pos[26], key[64], bpos[26]; for(int i = 0; i < 26; i++) pos[i] = i;
    for(int i = 25; i > 0; i--){ int j = xr() % (i + 1); int t = pos[i]; pos[i] = pos[j]; pos[j] = t; }
    double cur = dp(pos, 0), best = cur; memcpy(bpos, pos, sizeof pos);
    for(long it = 0; it < iters; it++){
      double T = geo ? T0 * pow(T1 / T0, (double)it / iters) : T0 * (1.0 - (double)it / iters) + 1e-3;
      int a = xr() % 26, b = xr() % 26; if(a == b) continue;
      int tmp = pos[a]; pos[a] = pos[b]; pos[b] = tmp;
      double s = dp(pos, 0);
      if(s >= cur || ur() < exp((s - cur) / T)){ cur = s; if(s > best){ best = s; memcpy(bpos, pos, sizeof pos); } }
      else { tmp = pos[a]; pos[a] = pos[b]; pos[b] = tmp; }
    }
    double s = dp(bpos, key);
    /* phase 2: 4-gram hill climb over pos swaps (keys re-DP'd) and single key changes */
    double q = q4score(bpos, key); int improved = 1;
    while(improved){ improved = 0;
      for(int a = 0; a < 26; a++) for(int b = a + 1; b < 26; b++){
        int k2[64]; int tmp = bpos[a]; bpos[a] = bpos[b]; bpos[b] = tmp; dp(bpos, k2);
        double q2 = q4score(bpos, k2); if(q2 > q + 1e-6){ q = q2; memcpy(key, k2, sizeof(int) * P); improved = 1; } else { tmp = bpos[a]; bpos[a] = bpos[b]; bpos[b] = tmp; } }
      for(int i = 1; i < P; i++){ int ok = key[i]; for(int v = 0; v < 26; v++){ key[i] = v; double q2 = q4score(bpos, key); if(q2 > q + 1e-6){ q = q2; ok = v; improved = 1; } } key[i] = ok; }
    }
    int ca = 0, ka = 0; if(havetruth){ for(int i = 0; i < 26; i++) ca += bpos[i] == tpos[i]; for(int i = 0; i < P; i++) ka += key[i] == tkey[i]; }
    printf("R%d dp=%.2f q4=%.2f pos_ok=%d key_ok=%d pos=", r, s, q, ca, ka); for(int i = 0; i < 26; i++) printf("%d%c", bpos[i], i < 25 ? ',' : ' ');
    printf("key="); for(int i = 0; i < P; i++) printf("%c", 'A' + key[i]); printf("\n"); fflush(stdout);
    if(getenv("SHOW")) show(bpos, key, stdout);
  }
  return 0;
}
