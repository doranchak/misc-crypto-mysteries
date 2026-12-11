// Simulated annealing for rayaman's additive-permutation cipher:
//   c[i] = p[i] + k[i],  k = permutation of 1..n,  p[i] printable ASCII.
// State = the permutation k; move = swap (or 3-cycle) of two additives,
// accepted only if every plaintext byte stays printable.
// Score = interpolated cased character 5-gram log-probability.
// usage: solve corpus.txt HEX restarts iters seed [T0 T1]
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <stdint.h>

#define NG 5
typedef struct { uint64_t key; uint32_t cnt; } ent;
static ent *H; static uint64_t HM;
static uint32_t U[128], B[128 * 128];
static double total;

static inline uint64_t mix(uint64_t x) { x ^= x >> 33; x *= 0xff51afd7ed558ccdULL; x ^= x >> 33; x *= 0xc4ceb9fe1a85ec53ULL; x ^= x >> 33; return x; }
static void add(uint64_t key) { uint64_t h = mix(key) & HM; while (H[h].key && H[h].key != key) h = (h + 1) & HM; H[h].key = key; H[h].cnt++; }
static uint32_t get(uint64_t key) { uint64_t h = mix(key) & HM; while (H[h].key) { if (H[h].key == key) return H[h].cnt; h = (h + 1) & HM; } return 0; }
static inline uint64_t mk(const unsigned char *s, int n) { uint64_t k = n; for (int i = 0; i < n; i++) k = (k << 7) | s[i]; return k | (1ULL << 62); }

static const double LAM[NG + 1] = {0, 0.04, 0.10, 0.18, 0.28, 0.40};
// P(s[n-1] | s[0..n-2]) interpolated, n = NG (window of 5 chars)
static double cprob(const unsigned char *w) {
    double p = LAM[1] * (U[w[4]] + 0.5) / (total + 48);
    { uint32_t ctx = U[w[3]]; if (ctx) p += LAM[2] * (double)B[w[3] * 128 + w[4]] / ctx; else p += LAM[2] * (U[w[4]] + 0.5) / (total + 48); }
    for (int n = 3; n <= 5; n++) {
        const unsigned char *s = w + 5 - n;
        uint32_t ctx = (n - 1 == 2) ? B[s[0] * 128 + s[1]] : get(mk(s, n - 1));
        if (ctx) p += LAM[n] * (double)get(mk(s, n)) / ctx;
        else p += LAM[n] * (U[w[4]] + 0.5) / (total + 48);
    }
    return log(p);
}

static int n; static int c[512], lo[512], hi[512];
static unsigned char P[512 + 8]; // padded: 4 spaces, plaintext, 1 space
static double win[512 + 8];
static int k[512];

static double winscore(int e) { return cprob(P + e - 4); } // window ending at padded index e
static double fullscore(void) { double s = 0; for (int e = 4; e < n + 5; e++) { win[e] = winscore(e); s += win[e]; } return s; }

static uint64_t rs;
static inline uint64_t rnd(void) { rs ^= rs << 13; rs ^= rs >> 7; rs ^= rs << 17; return rs; }
static inline double urand(void) { return (rnd() >> 11) * (1.0 / 9007199254740992.0); }

// random perfect matching position -> additive via Kuhn with random order
static int own[512], seen[512], ord[512];
static int tryk(int i) {
    int m = hi[i] - lo[i] + 1, st = rnd() % m;
    for (int t = 0; t < m; t++) { int v = lo[i] + (st + t) % m; if (seen[v]) continue; seen[v] = 1;
        if (own[v] < 0 || tryk(own[v])) { own[v] = i; k[i] = v; return 1; } }
    return 0;
}
static void randinit(void) {
    for (int v = 0; v <= n; v++) own[v] = -1;
    for (int i = 0; i < n; i++) ord[i] = i;
    for (int i = n - 1; i > 0; i--) { int j = rnd() % (i + 1); int t = ord[i]; ord[i] = ord[j]; ord[j] = t; }
    for (int t = 0; t < n; t++) { memset(seen, 0, sizeof seen); if (!tryk(ord[t])) { fprintf(stderr, "no matching\n"); exit(1); } }
    for (int i = 0; i < n; i++) P[4 + i] = c[i] - k[i];
}

// rescore windows affected by positions set; return delta
static int touched[64], nt;
static double rescore(int *pos, int np, double *neww) {
    nt = 0; double d = 0;
    for (int a = 0; a < np; a++) for (int e = 4 + pos[a]; e <= 4 + pos[a] + 4 && e < n + 5; e++) {
        int dup = 0; for (int b = 0; b < nt; b++) if (touched[b] == e) { dup = 1; break; }
        if (!dup) touched[nt++] = e;
    }
    for (int b = 0; b < nt; b++) { neww[b] = winscore(touched[b]); d += neww[b] - win[touched[b]]; }
    return d;
}

int main(int argc, char **argv) {
    if (argc < 5) { fprintf(stderr, "usage\n"); return 1; }
    FILE *f = fopen(argv[1], "rb"); fseek(f, 0, SEEK_END); long L = ftell(f); fseek(f, 0, SEEK_SET);
    unsigned char *T = malloc(L + 8); fread(T, 1, L, f); fclose(f);
    HM = (1ULL << 26) - 1; H = calloc(HM + 1, sizeof(ent));
    for (long i = 0; i < L; i++) { U[T[i]]++; if (i + 1 < L) B[T[i] * 128 + T[i + 1]]++;
        for (int m = 3; m <= NG; m++) if (i + m <= L) add(mk(T + i, m)); }
    total = L;
    const char *hex = argv[2]; n = strlen(hex) / 2;
    for (int i = 0; i < n; i++) { unsigned v; sscanf(hex + 2 * i, "%2x", &v); c[i] = v;
        lo[i] = c[i] - 126 > 1 ? c[i] - 126 : 1; hi[i] = c[i] - 32 < n ? c[i] - 32 : n; }
    fprintf(stderr, "corpus %ld chars, n=%d\n", L, n);
    if (!strcmp(argv[3], "count")) { const unsigned char *q = (const unsigned char *)argv[4]; int m = strlen(argv[4]);
        printf("%u\n", m == 1 ? U[q[0]] : m == 2 ? B[q[0] * 128 + q[1]] : get(mk(q, m))); return 0; }
    if (!strcmp(argv[3], "score")) { memset(P, ' ', sizeof P); const char *q = argv[4]; for (int i = 0; i < n; i++) P[4 + i] = q[i];
        printf("%.2f\n", fullscore()); return 0; }
    int R = atoi(argv[3]); long iters = atol(argv[4]); rs = strtoull(argv[5], 0, 10) * 2654435761ULL + 12345;
    double T0 = argc > 6 ? atof(argv[6]) : 6.0, T1 = argc > 7 ? atof(argv[7]) : 0.15;
    memset(P, ' ', sizeof P);
    double gbest = -1e18; int gk[512];
    for (int r = 0; r < R; r++) {
        randinit(); double cur = fullscore(), best = cur; int bk[512]; memcpy(bk, k, sizeof(int) * n);
        double neww[64];
        for (long it = 0; it < iters; it++) {
            double Tt = T0 * pow(T1 / T0, (double)it / iters);
            int pos[3], np;
            if (urand() < 0.8) {
                int i = rnd() % n, j = rnd() % n; if (i == j) continue;
                if (k[j] < lo[i] || k[j] > hi[i] || k[i] < lo[j] || k[i] > hi[j]) continue;
                int t = k[i]; k[i] = k[j]; k[j] = t; pos[0] = i; pos[1] = j; np = 2;
            } else {
                int i = rnd() % n, j = rnd() % n, l = rnd() % n; if (i == j || j == l || i == l) continue;
                // k[i]<-k[j], k[j]<-k[l], k[l]<-k[i]
                if (k[j] < lo[i] || k[j] > hi[i] || k[l] < lo[j] || k[l] > hi[j] || k[i] < lo[l] || k[i] > hi[l]) continue;
                int t = k[i]; k[i] = k[j]; k[j] = k[l]; k[l] = t; pos[0] = i; pos[1] = j; pos[2] = l; np = 3;
            }
            unsigned char old[3]; for (int a = 0; a < np; a++) { old[a] = P[4 + pos[a]]; P[4 + pos[a]] = c[pos[a]] - k[pos[a]]; }
            double d = rescore(pos, np, neww);
            if (d >= 0 || urand() < exp(d / Tt)) {
                for (int b = 0; b < nt; b++) win[touched[b]] = neww[b];
                cur += d; if (cur > best) { best = cur; memcpy(bk, k, sizeof(int) * n); }
            } else {
                for (int a = 0; a < np; a++) P[4 + pos[a]] = old[a];
                if (np == 2) { int t = k[pos[0]]; k[pos[0]] = k[pos[1]]; k[pos[1]] = t; }
                else { int t = k[pos[2]]; k[pos[2]] = k[pos[1]]; k[pos[1]] = k[pos[0]]; k[pos[0]] = t; }
            }
        }
        // report restart best
        memcpy(k, bk, sizeof(int) * n); for (int i = 0; i < n; i++) P[4 + i] = c[i] - k[i];
        double s = fullscore();
        printf("%.2f\t", s); fwrite(P + 4, 1, n, stdout); printf("\n"); fflush(stdout);
        if (s > gbest) { gbest = s; memcpy(gk, k, sizeof(int) * n); }
    }
    printf("BEST %.2f K", gbest); for (int i = 0; i < n; i++) printf(" %d", gk[i]); printf("\n");
    return 0;
}
