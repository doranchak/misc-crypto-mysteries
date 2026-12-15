/* Blind periodic-key solver (Vigenere P=C-K, or Beaufort P=K-C) with German quadgrams.
   Iterated local search: per-column exhaustive coordinate ascent + random kicks.
   usage: periodic_sa quadbin CIPHERTEXT variant(0=vig,1=beau) pmin pmax restarts kicks seed
   prints one line per period: p score key plaintext   (plaintext only printed when asked via env SHOWPT=1) */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static float *Q;
static int N, V;
static int ct[512];
static unsigned long long rs = 88172645463325252ULL;
static unsigned long long xr(void){ rs ^= rs << 13; rs ^= rs >> 7; rs ^= rs << 17; return rs; }
static void dec(const int *key, int p, int *pt){
  for (int i = 0; i < N; i++){ int k = key[i % p];
    pt[i] = V ? ((k - ct[i]) % 26 + 26) % 26 : ((ct[i] - k) % 26 + 26) % 26; }
}
static double score(const int *pt){
  double s = 0; for (int i = 0; i + 3 < N; i++) s += Q[((pt[i]*26 + pt[i+1])*26 + pt[i+2])*26 + pt[i+3]]; return s;
}
static double climb(int *key, int p){
  int pt[512]; dec(key, p, pt); double best = score(pt); int improved = 1;
  while (improved){ improved = 0;
    for (int j = 0; j < p; j++){ int keep = key[j];
      for (int v = 0; v < 26; v++){ if (v == keep) continue; key[j] = v; dec(key, p, pt); double s = score(pt);
        if (s > best + 1e-9){ best = s; keep = v; improved = 1; } }
      key[j] = keep; } }
  return best;
}
int main(int argc, char **argv){
  if (argc < 9){ fprintf(stderr, "usage\n"); return 1; }
  FILE *f = fopen(argv[1], "rb"); Q = malloc(sizeof(float) * 456976); fread(Q, sizeof(float), 456976, f); fclose(f);
  const char *c = argv[2]; N = 0; for (; *c; c++) if (*c >= 'A' && *c <= 'Z') ct[N++] = *c - 'A';
  V = atoi(argv[3]); int pmin = atoi(argv[4]), pmax = atoi(argv[5]), R = atoi(argv[6]), K = atoi(argv[7]);
  rs ^= (unsigned long long)atoll(argv[8]) * 2654435761ULL + 1;
  int showpt = getenv("SHOWPT") != NULL;
  for (int p = pmin; p <= pmax; p++){
    int gk[64]; double gbest = -1e18;
    for (int r = 0; r < R; r++){
      int key[64]; for (int j = 0; j < p; j++) key[j] = xr() % 26;
      double b = climb(key, p); int bk[64]; memcpy(bk, key, sizeof(int) * p);
      for (int t = 0; t < K; t++){
        memcpy(key, bk, sizeof(int) * p);
        int m = 1 + xr() % 3; for (int q = 0; q < m; q++) key[xr() % p] = xr() % 26;
        double s = climb(key, p); if (s > b){ b = s; memcpy(bk, key, sizeof(int) * p); }
      }
      if (b > gbest){ gbest = b; memcpy(gk, bk, sizeof(int) * p); }
    }
    printf("%d %.3f ", p, gbest); for (int j = 0; j < p; j++) putchar('A' + gk[j]);
    if (showpt){ int pt[512]; dec(gk, p, pt); putchar(' '); for (int i = 0; i < N; i++) putchar('A' + pt[i]); }
    putchar('\n'); fflush(stdout);
  }
  return 0;
}
