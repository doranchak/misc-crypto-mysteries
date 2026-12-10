/* polysolve: periodic / grouped polyalphabetic substitution solver.
 * Each position i uses alphabet grp[i] (0..K-1); each alphabet is a bijection glyph(0..25) -> letter(0..25).
 * Score = sum of 5-gram log bytes (AZdecrypt raw 26^5 table). SA over swaps inside one alphabet.
 * usage: polysolve CIPHER_IDS GROUPS NGRAM5 [-r restarts] [-t threads] [-iters N] [-t0 T0] [-t1 T1] [-truth FILE] [-seed s]
 *   CIPHER_IDS: whitespace-separated glyph ids 0..25;  GROUPS: whitespace-separated alphabet index per position.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <stdint.h>
#include <pthread.h>
#define MAXL 8192
#define MAXK 64
static int L, K, cip[MAXL], grp[MAXL], truth[MAXL], have_truth;
static unsigned char *G;
static int *occ[MAXK][26], nocc[MAXK][26];
static long iters = 2000000; static int restarts = 16, nthreads = 16; static double t0 = 30, t1 = 1; static uint64_t seed0 = 1;
typedef struct { uint64_t s; } Rng;
static inline uint64_t rnd(Rng *r) { r->s ^= r->s >> 12; r->s ^= r->s << 25; r->s ^= r->s >> 27; return r->s * 2685821657736338717ULL; }
static inline uint32_t rndi(Rng *r, uint32_t n) { return (uint32_t)((rnd(r) >> 32) * (uint64_t)n >> 32); }
static inline double rndu(Rng *r) { return (rnd(r) >> 11) * (1.0 / 9007199254740992.0); }
static inline int g5(const unsigned char *p) { return G[(((p[0] * 26 + p[1]) * 26 + p[2]) * 26 + p[3]) * 26 + p[4]]; }
typedef struct { long score; int key[MAXK][26]; double acc; } Res;
static Res *res; static int nextr; static pthread_mutex_t mu = PTHREAD_MUTEX_INITIALIZER;
static long full(const unsigned char *pt) { long s = 0; for (int j = 0; j + 5 <= L; j++) s += g5(pt + j); return s; }
static void *worker(void *a) {
    (void)a; unsigned char pt[MAXL]; static __thread int mark[MAXL]; int stamp = 0; memset(mark, 0, sizeof mark);
    int key[MAXK][26]; int win[MAXL];
    for (;;) {
        pthread_mutex_lock(&mu); int r = nextr++; pthread_mutex_unlock(&mu); if (r >= restarts) break;
        Rng rng = { seed0 * 0x9E3779B97F4A7C15ULL + (r + 1) * 0xD1B54A32D192ED03ULL }; for (int i = 0; i < 20; i++) rnd(&rng);
        for (int k = 0; k < K; k++) { for (int g = 0; g < 26; g++) key[k][g] = g; for (int g = 25; g > 0; g--) { int j = rndi(&rng, g + 1); int t = key[k][g]; key[k][g] = key[k][j]; key[k][j] = t; } }
        for (int i = 0; i < L; i++) pt[i] = key[grp[i]][cip[i]];
        long cur = full(pt), best = cur; int bkey[MAXK][26]; memcpy(bkey, key, sizeof key);
        for (long it = 0; it < iters; it++) {
            double T = t0 * pow(t1 / t0, (double)it / iters);
            int k = rndi(&rng, K), a = rndi(&rng, 26), b = rndi(&rng, 25); if (b >= a) b++;
            /* windows touched */
            stamp++; int nw = 0;
            for (int q = 0; q < 2; q++) { int g = q ? b : a; for (int o = 0; o < nocc[k][g]; o++) { int p = occ[k][g][o];
                for (int j = p - 4; j <= p; j++) if (j >= 0 && j + 5 <= L && mark[j] != stamp) { mark[j] = stamp; win[nw++] = j; } } }
            long old = 0; for (int w = 0; w < nw; w++) old += g5(pt + win[w]);
            int la = key[k][a], lb = key[k][b];
            for (int o = 0; o < nocc[k][a]; o++) pt[occ[k][a][o]] = lb;
            for (int o = 0; o < nocc[k][b]; o++) pt[occ[k][b][o]] = la;
            long nw_ = 0; for (int w = 0; w < nw; w++) nw_ += g5(pt + win[w]);
            long d = nw_ - old;
            if (d >= 0 || rndu(&rng) < exp(d / T)) { key[k][a] = lb; key[k][b] = la; cur += d; if (cur > best) { best = cur; memcpy(bkey, key, sizeof key); } }
            else { for (int o = 0; o < nocc[k][a]; o++) pt[occ[k][a][o]] = la; for (int o = 0; o < nocc[k][b]; o++) pt[occ[k][b][o]] = lb; }
        }
        res[r].score = best; memcpy(res[r].key, bkey, sizeof bkey);
        if (have_truth) { int ok = 0; for (int i = 0; i < L; i++) ok += bkey[grp[i]][cip[i]] == truth[i]; res[r].acc = (double)ok / L; } else res[r].acc = -1;
    }
    return NULL;
}
int main(int argc, char **argv) {
    if (argc < 4) { fprintf(stderr, "usage\n"); return 1; }
    char *truthfn = NULL;
    for (int i = 4; i < argc; i++) {
        if (!strcmp(argv[i], "-r")) restarts = atoi(argv[++i]); else if (!strcmp(argv[i], "-t")) nthreads = atoi(argv[++i]);
        else if (!strcmp(argv[i], "-iters")) iters = atol(argv[++i]); else if (!strcmp(argv[i], "-t0")) t0 = atof(argv[++i]);
        else if (!strcmp(argv[i], "-t1")) t1 = atof(argv[++i]); else if (!strcmp(argv[i], "-truth")) truthfn = argv[++i];
        else if (!strcmp(argv[i], "-seed")) seed0 = atoll(argv[++i]); else { fprintf(stderr, "unknown %s\n", argv[i]); return 1; }
    }
    FILE *f = fopen(argv[1], "r"); L = 0; while (fscanf(f, "%d", &cip[L]) == 1) L++; fclose(f);
    f = fopen(argv[2], "r"); int n = 0; K = 0; while (n < L && fscanf(f, "%d", &grp[n]) == 1) { if (grp[n] + 1 > K) K = grp[n] + 1; n++; } fclose(f);
    if (n != L) { fprintf(stderr, "group len %d != %d\n", n, L); return 1; }
    for (int k = 0; k < K; k++) for (int g = 0; g < 26; g++) { occ[k][g] = malloc(sizeof(int) * L); nocc[k][g] = 0; }
    for (int i = 0; i < L; i++) occ[grp[i]][cip[i]][nocc[grp[i]][cip[i]]++] = i;
    G = malloc(11881376); f = fopen(argv[3], "rb"); if (fread(G, 1, 11881376, f) != 11881376) { fprintf(stderr, "short\n"); return 1; } fclose(f);
    if (truthfn) { f = fopen(truthfn, "r"); int p = 0, c; while ((c = fgetc(f)) != EOF && p < L) { c |= 32; if (c >= 'a' && c <= 'z') truth[p++] = c - 'a'; } fclose(f); have_truth = 1;
        unsigned char tp[MAXL]; for (int i = 0; i < L; i++) tp[i] = truth[i]; printf("TRUTH %ld\n", full(tp)); }
    res = calloc(restarts, sizeof(Res)); pthread_t th[64];
    for (int t = 0; t < nthreads; t++) pthread_create(&th[t], NULL, worker, NULL);
    for (int t = 0; t < nthreads; t++) pthread_join(th[t], NULL);
    int ord[1024]; for (int i = 0; i < restarts; i++) ord[i] = i;
    for (int i = 0; i < restarts; i++) for (int j = i + 1; j < restarts; j++) if (res[ord[j]].score > res[ord[i]].score) { int t = ord[i]; ord[i] = ord[j]; ord[j] = t; }
    for (int q = 0; q < restarts; q++) { Res *R = &res[ord[q]];
        printf("RANK %d score %ld perchar %.2f acc %.3f\n", q, R->score, (double)R->score / (L - 4), R->acc);
        if (q < 3) { printf("PLAIN "); for (int i = 0; i < L; i++) putchar('a' + R->key[grp[i]][cip[i]]); printf("\nKEYS");
            for (int k = 0; k < K; k++) { printf(" "); for (int g = 0; g < 26; g++) putchar('a' + R->key[k][g]); } printf("\n"); } }
    return 0;
}
