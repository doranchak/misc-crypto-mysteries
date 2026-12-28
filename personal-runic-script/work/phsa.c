/* phsa: simulated-annealing solver for a one-to-one symbol -> phoneme substitution, scored with an
 * interpolated phoneme 4-gram LM (tables from phon_lm.py). Phrases (input lines) are scored separately.
 * usage: phsa CIPHER LMPREFIX [-r restarts] [-i iters] [-s seed] [-T t0] [-fix SYM=PH ...] [-hom] [-q]
 *   CIPHER: one phrase per line, tokens separated by spaces.  LMPREFIX: e.g. lm/split  (reads .alph .lp1-.lp4)
 *   -hom: allow many symbols -> same phoneme (homophonic) instead of one-to-one.
 * prints per restart: score  key(sym=ph ...)  ; best restart's decoding at the end. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <stdint.h>
#define MAXP 64
#define MAXL 512
#define MAXS 64
static int A, S, NP, plen[MAXP], ph[MAXP][MAXL];
static char symname[MAXS][8], phname[64][8];
static float *lp1, *lp2, *lp3, *lp4;
static int fixed[MAXS]; static int hom = 0;
static uint64_t rs = 88172645463325252ULL;
static inline uint64_t rnd(void) { rs ^= rs << 13; rs ^= rs >> 7; rs ^= rs << 17; return rs; }
static inline double rndu(void) { return (rnd() >> 11) * (1.0 / 9007199254740992.0); }
static float *loadf(const char *pre, const char *ext, long n) {
    char fn[512]; snprintf(fn, sizeof fn, "%s.%s", pre, ext); FILE *f = fopen(fn, "rb");
    if (!f) { fprintf(stderr, "no %s\n", fn); exit(1); }
    float *p = malloc(n * sizeof(float)); if (fread(p, sizeof(float), n, f) != (size_t)n) { fprintf(stderr, "short %s\n", fn); exit(1); }
    fclose(f); return p;
}
static double score(const int *key) {
    double s = 0;
    for (int p = 0; p < NP; p++) {
        const int *c = ph[p]; int n = plen[p];
        int a = key[c[0]]; s += lp1[a];
        if (n > 1) { int b = key[c[1]]; s += lp2[a * A + b];
            if (n > 2) { int d = key[c[2]]; s += lp3[(a * A + b) * A + d];
                long ctx = (a * A + b) * A + d;
                for (int i = 3; i < n; i++) { int e = key[c[i]]; s += lp4[ctx * A + e]; ctx = (ctx * A + e) % ((long)A * A * A); } } }
    }
    return s;
}
int main(int argc, char **argv) {
    if (argc < 3) { fprintf(stderr, "usage\n"); return 1; }
    int R = 20; long IT = 400000; double T0 = 4.0; int quiet = 0; char *fixes[64]; int nf = 0;
    for (int i = 3; i < argc; i++) {
        if (!strcmp(argv[i], "-r")) R = atoi(argv[++i]);
        else if (!strcmp(argv[i], "-i")) IT = atol(argv[++i]);
        else if (!strcmp(argv[i], "-s")) rs = 0x9E3779B97F4A7C15ULL * (atoll(argv[++i]) + 1);
        else if (!strcmp(argv[i], "-T")) T0 = atof(argv[++i]);
        else if (!strcmp(argv[i], "-fix")) fixes[nf++] = argv[++i];
        else if (!strcmp(argv[i], "-hom")) hom = 1;
        else if (!strcmp(argv[i], "-q")) quiet = 1;
    }
    char fn[512]; snprintf(fn, sizeof fn, "%s.alph", argv[2]); FILE *f = fopen(fn, "r"); A = 0;
    while (A < 64 && fscanf(f, "%7s", phname[A]) == 1) A++; fclose(f);
    long A4 = (long)A * A * A * A;
    lp1 = loadf(argv[2], "lp1", A); lp2 = loadf(argv[2], "lp2", (long)A * A); lp3 = loadf(argv[2], "lp3", (long)A * A * A); lp4 = loadf(argv[2], "lp4", A4);
    f = fopen(argv[1], "r"); char line[8192]; NP = 0; S = 0;
    while (fgets(line, sizeof line, f)) {
        char *t = strtok(line, " \t\r\n"); int n = 0;
        while (t) { int k; for (k = 0; k < S; k++) if (!strcmp(symname[k], t)) break;
            if (k == S) { strncpy(symname[S], t, 7); S++; }
            ph[NP][n++] = k; t = strtok(NULL, " \t\r\n"); }
        if (n) plen[NP++] = n;
    }
    fclose(f);
    for (int k = 0; k < S; k++) fixed[k] = -1;
    for (int j = 0; j < nf; j++) { char sy[16], pn[16]; if (sscanf(fixes[j], "%15[^=]=%15s", sy, pn) != 2) continue;
        int k, q; for (k = 0; k < S; k++) if (!strcmp(symname[k], sy)) break; for (q = 0; q < A; q++) if (!strcmp(phname[q], pn)) break;
        if (k < S && q < A) fixed[k] = q; else fprintf(stderr, "bad fix %s\n", fixes[j]); }
    if (!hom && S > A) { fprintf(stderr, "S %d > A %d: use -hom\n", S, A); return 1; }
    int best[MAXS]; double bestsc = -1e18;
    for (int r = 0; r < R; r++) {
        int key[MAXS], used[64] = {0};
        for (int k = 0; k < S; k++) if (fixed[k] >= 0) { key[k] = fixed[k]; used[fixed[k]]++; }
        for (int k = 0; k < S; k++) if (fixed[k] < 0) {
            int q; if (hom) q = rnd() % A; else { do q = rnd() % A; while (used[q]); } key[k] = q; used[q]++; }
        double cur = score(key), rb = cur; int rkey[MAXS]; memcpy(rkey, key, sizeof key);
        for (long it = 0; it < IT; it++) {
            double T = T0 * (1.0 - (double)it / IT) + 0.02;
            int k = rnd() % S; if (fixed[k] >= 0) continue;
            int q = rnd() % A; if (q == key[k]) continue;
            int other = -1;
            if (!hom && used[q]) { for (int m = 0; m < S; m++) if (key[m] == q) { other = m; break; } if (fixed[other] >= 0) continue; }
            int old = key[k]; key[k] = q; if (other >= 0) key[other] = old;
            double ns = score(key);
            if (ns >= cur || rndu() < exp((ns - cur) / T)) { cur = ns; if (other < 0) { used[old]--; used[q]++; }
                if (cur > rb) { rb = cur; memcpy(rkey, key, sizeof key); } }
            else { key[k] = old; if (other >= 0) key[other] = q; }
        }
        if (!quiet) { printf("%.2f ", rb); for (int k = 0; k < S; k++) printf(" %s=%s", symname[k], phname[rkey[k]]); printf("\n"); fflush(stdout); }
        if (rb > bestsc) { bestsc = rb; memcpy(best, rkey, sizeof best); }
    }
    printf("BEST %.2f\n", bestsc);
    for (int p = 0; p < NP; p++) { for (int i = 0; i < plen[p]; i++) printf("%s ", phname[best[ph[p][i]]]); printf("|\n"); }
    return 0;
}
