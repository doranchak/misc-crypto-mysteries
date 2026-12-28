/* beam.c - beam search over code placements for c = sigma(p + k[i mod P]).
   Start: NA anchor codes at relative offsets (arrangement), others unknown (pos = -1).
   Codes are placed one at a time (frequency order); every partial placement is scored by the exact key DP
   with unknown letters marginalised (known->unknown pair: 0, unknown->known: unigram).  Top-B states kept.
   Final states get a full-swap greedy polish; output best.
   usage: beam ct.txt lmprefix B NA arr_from arr_to [truth]                                               */
#include "qlib2.h"
float UNI2[52];
double dppart(const int *pos){
  static float Wf[64][26][32] __attribute__((aligned(32))), Uf[64][32] __attribute__((aligned(32)));
  memset(Wf, 0, sizeof(float) * P * 26 * 32); memset(Uf, 0, sizeof(float) * P * 32);
  for(int t = 0; t < N; t++){
    if(pos[y[t]] < 0) continue;
    int u = pos[y[t]] + 26, i = t % P;
    if(ust[t]){ const float *S = ust[t]; for(int a = 0; a < 26; a++) Uf[i][a] += S[u - a]; }
    if(uen[t]){ const float *E = uen[t]; for(int a = 0; a < 26; a++) Uf[i][a] += E[u - a]; }
  }
  for(int q = 0; q < npair; q++){
    int t = pa[q], i = pcol[q];
    int pu = pos[y[t]], pv = pos[y[t+1]];
    if(pv < 0) continue;
    if(pu < 0){ int v = pv + 26, i2 = (t + 1) % P; for(int b = 0; b < 26; b++) Uf[i2][b] += UNI2[v - b]; continue; }
    int u = pu + 26, v = pv + 26; const float (*TR)[64] = (const float (*)[64]) ptabr[q];
    for(int a = 0; a < 26; a++){ const float *r = TR[u - a] + 51 - v; float *w = Wf[i][a]; for(int b = 0; b < 26; b++) w[b] += r[b]; }
  }
  float V[32], V2[32];
  for(int b = 0; b < 26; b++) V[b] = Uf[0][0] + Wf[0][0][b] + Uf[1 % P][b];
  for(int i = 1; i < P - 1; i++){
    for(int c = 0; c < 26; c++) V2[c] = -1e30f;
    for(int b = 0; b < 26; b++){ float vb = V[b]; const float *w = Wf[i][b]; for(int c = 0; c < 26; c++){ float s = vb + w[c]; V2[c] = s > V2[c] ? s : V2[c]; } }
    for(int c = 0; c < 26; c++) V[c] = V2[c] + Uf[i+1][c];
  }
  float best = -1e30f; for(int b = 0; b < 26; b++){ float s = V[b] + Wf[P-1][b][0]; if(s > best) best = s; }
  return best;
}
typedef struct { int pos[26]; double s; } St;
int cmpst(const void *a, const void *b){ double x = ((St*)a)->s, z = ((St*)b)->s; return x < z ? 1 : x > z ? -1 : 0; }
int main(int argc, char **argv){
  FILE *f = fopen(argv[1], "r"); char line[20000];
  fgets(line, sizeof line, f); { char *p = strtok(line, " \n"); while(p){ y[N++] = atoi(p); p = strtok(0, " \n"); } }
  fgets(line, sizeof line, f); { char *p = strtok(line, " \n"); while(p){ wl[nw++] = atoi(p); p = strtok(0, " \n"); } }
  fclose(f);
  char fn[512]; sprintf(fn, "%s.bi", argv[2]); loadf(fn, &bi[0][0], 729); sprintf(fn, "%s.q4", argv[2]); loadf(fn, q4, 531441);
  float uni[27]; sprintf(fn, "%s.uni", argv[2]); loadf(fn, uni, 27);
  { double z = 0; for(int i = 0; i < 26; i++) z += exp(uni[i]); for(int i = 0; i < 52; i++) UNI2[i] = uni[i % 26] - log(z); }
  P = 36; int B = atoi(argv[3]), NA = atoi(argv[4]); long a0 = atol(argv[5]), a1 = atol(argv[6]);
  for(int i = 0; i < 52; i++){ S2[i] = bi[26][i % 26]; E2[i] = bi[i % 26][26]; for(int j = 0; j < 52; j++) BB[i][j] = bi[i % 26][j % 26]; }
  { int t = 0; for(int w = 0; w < nw; w++){ for(int j = 0; j < wl[w]; j++, t++){ st[t] = (j == 0); en[t] = (j == wl[w] - 1); if(j < wl[w] - 1){ pa[npair] = t; pcol[npair] = t % P; npair++; } } } }
  setup_model(argv[2]);
  int tpos[26], tkey[64], havetruth = 0;
  if(argc > 7){ FILE *g = fopen(argv[7], "r"); fgets(line, sizeof line, g); fgets(line, sizeof line, g); char *p = strtok(line, ",\n"); for(int i = 0; i < 26; i++){ tpos[i] = atoi(p); p = strtok(0, ",\n"); }
    fgets(line, sizeof line, g); p = strtok(line, ",\n"); for(int i = 0; i < P; i++){ tkey[i] = atoi(p); p = strtok(0, ",\n"); } fclose(g); havetruth = 1;
    int r = tkey[0]; for(int i = 0; i < 26; i++) tpos[i] = (tpos[i] - r + 26) % 26; }
  int cnt[26] = {0}, ord[26]; for(int t = 0; t < N; t++) cnt[y[t]]++; for(int i = 0; i < 26; i++) ord[i] = i;
  for(int i = 0; i < 26; i++) for(int j = i + 1; j < 26; j++) if(cnt[ord[j]] > cnt[ord[i]] || (cnt[ord[j]] == cnt[ord[i]] && ord[j] < ord[i])){ int t = ord[i]; ord[i] = ord[j]; ord[j] = t; }
  if(getenv("ANCH")){ char b[200]; strcpy(b, getenv("ANCH")); char *p = strtok(b, ","); int i = 0; while(p){ int c = atoi(p); /* move c to slot i */ for(int k = 0; k < 26; k++) if(ord[k] == c){ int t = ord[i]; ord[i] = ord[k]; ord[k] = t; } i++; p = strtok(0, ","); } }
  if(getenv("CONN")){ /* reorder codes NA..25 greedily by adjacency to already-ordered codes */
    int adj[26][26] = {{0}}; for(int q = 0; q < npair; q++){ int a = y[pa[q]], b = y[pa[q]+1]; adj[a][b]++; adj[b][a]++; }
    int NA0 = atoi(argv[4]);
    for(int s = NA0; s < 26; s++){ int bi2 = s, bv = -1; for(int k = s; k < 26; k++){ int v = 0; for(int j = 0; j < s; j++) v += adj[ord[k]][ord[j]]; v = v * 100 + cnt[ord[k]]; if(v > bv){ bv = v; bi2 = k; } } int t = ord[s]; ord[s] = ord[bi2]; ord[bi2] = t; } }
  St *beam = malloc(sizeof(St) * B), *cand = malloc(sizeof(St) * B * 26);
  for(long arr = a0; arr < a1; arr++){
    int off[8]; off[0] = 0; long x = arr;
    for(int j = 1; j < NA; j++){ int base = 26 - j; int v = x % base; x /= base; int c = -1;
      for(int val = 1; val < 26; val++){ int used = 0; for(int q = 1; q < j; q++) if(off[q] == val) used = 1; if(!used){ if(v == 0){ c = val; break; } v--; } } off[j] = c; }
    int nb = 1; for(int i = 0; i < 26; i++) beam[0].pos[i] = -1; for(int j = 0; j < NA; j++) beam[0].pos[ord[j]] = off[j]; beam[0].s = 0;
    for(int step = NA; step < 26; step++){
      int c = ord[step], nc = 0;
      for(int bI = 0; bI < nb; bI++){
        int usedv[26] = {0}; for(int i = 0; i < 26; i++) if(beam[bI].pos[i] >= 0) usedv[beam[bI].pos[i]] = 1;
        for(int v = 0; v < 26; v++) if(!usedv[v]){ cand[nc] = beam[bI]; cand[nc].pos[c] = v; cand[nc].s = dppart(cand[nc].pos); nc++; }
      }
      qsort(cand, nc, sizeof(St), cmpst); nb = nc < B ? nc : B; memcpy(beam, cand, sizeof(St) * nb);
    }
    /* polish best few with full swap greedy */
    double gbest = -1e30; int gpos[26];
    for(int bI = 0; bI < (nb < 5 ? nb : 5); bI++){
      int *pos = beam[bI].pos; double s = dpscore(pos); int improved = 1;
      while(improved){ improved = 0; for(int a = 0; a < 26; a++) for(int b = a + 1; b < 26; b++){ int t = pos[a]; pos[a] = pos[b]; pos[b] = t; double s2 = dpscore(pos); if(s2 > s + 1e-6){ s = s2; improved = 1; } else { t = pos[a]; pos[a] = pos[b]; pos[b] = t; } } }
      if(s > gbest){ gbest = s; memcpy(gpos, pos, sizeof gpos); }
    }
    int key[64]; double best = -1e30; int bp[26];
    for(int r = 0; r < 26; r++){ int p2[26]; for(int i = 0; i < 26; i++) p2[i] = (gpos[i] + r) % 26; double s = dp(p2, 0); if(s > best){ best = s; memcpy(bp, p2, sizeof bp); } }
    dp(bp, key); int ca = -1; if(havetruth){ ca = 0; for(int i = 0; i < 26; i++) ca += bp[i] == tpos[i]; }
    printf("arr %ld off", arr); for(int j = 0; j < NA; j++) printf(" %d", off[j]); printf(" dp %.2f q4 %.2f ok %d pos ", best, q4score(bp, key), ca);
    for(int i = 0; i < 26; i++) printf("%d%c", bp[i], i < 25 ? ',' : ' '); printf("key "); for(int i = 0; i < P; i++) printf("%d%c", key[i], i < P - 1 ? ',' : '\n'); fflush(stdout);
  }
}
