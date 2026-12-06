/* hsolve.c - homophonic substitution solver (simulated annealing) scored with
 * AZdecrypt's English 5-gram table (Jarlve reddit v1912, 26^5 log bytes) and
 * AZdecrypt's entropy weighting  score = sum5 * (H/4.17)^0.75.
 *
 * usage: hsolve <ngramfile_raw> <iters> <restarts> <seed>  < symbols
 * stdin: whitespace-separated integer symbol ids (0..K-1), one cipher text.
 * stdout: best mean score per 5-gram, then the plaintext, then key (sym:letter).
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>

static unsigned char *G5;
static int n, K;
static int *ct, *pt;
static int npos[4096], *pos[4096];

static inline int g(const int *p, int j) {
    return G5[(((p[j] * 26 + p[j + 1]) * 26 + p[j + 2]) * 26 + p[j + 3]) * 26 + p[j + 4]];
}
static double ent(const int *cnt, int len) {
    double h = 0;
    for (int i = 0; i < 26; i++) if (cnt[i]) { double q = (double)cnt[i] / len; h -= q * log2(q); }
    return h;
}
static double total(long s5, const int *cnt) { return s5 * pow(ent(cnt, n) / 4.17, 0.75); }

static unsigned long long rs;
static inline unsigned long long rnd(void) { rs ^= rs << 13; rs ^= rs >> 7; rs ^= rs << 17; return rs; }
static inline double urand(void) { return (rnd() >> 11) * (1.0 / 9007199254740992.0); }

int main(int argc, char **argv) {
    if (argc < 5) { fprintf(stderr, "usage\n"); return 1; }
    FILE *f = fopen(argv[1], "rb");
    G5 = malloc(11881376); if (fread(G5, 1, 11881376, f) != 11881376) { fprintf(stderr, "ngram read\n"); return 1; }
    fclose(f);
    long iters = atol(argv[2]); int restarts = atoi(argv[3]); rs = 88172645463325252ULL ^ (unsigned long long)atoll(argv[4]) * 2654435761ULL;
    int cap = 1 << 16; ct = malloc(cap * sizeof(int)); n = 0; K = 0; int x;
    while (scanf("%d", &x) == 1) { ct[n++] = x; if (x + 1 > K) K = x + 1; }
    pt = malloc(n * sizeof(int));
    for (int s = 0; s < K; s++) { npos[s] = 0; pos[s] = malloc(n * sizeof(int)); }
    for (int i = 0; i < n; i++) pos[ct[i]][npos[ct[i]]++] = ct[i] >= 0 ? i : 0;
    /* touched 5-gram starts per symbol */
    int **touch = malloc(K * sizeof(int *)); int *nt = calloc(K, sizeof(int));
    char *mark = calloc(n, 1);
    for (int s = 0; s < K; s++) {
        touch[s] = malloc(5 * npos[s] * sizeof(int) + 1);
        for (int a = 0; a < npos[s]; a++) for (int j = pos[s][a] - 4; j <= pos[s][a]; j++)
            if (j >= 0 && j < n - 4 && !mark[j]) { mark[j] = 1; touch[s][nt[s]++] = j; }
        for (int a = 0; a < nt[s]; a++) mark[touch[s][a]] = 0;
    }
    int *key = malloc(K * sizeof(int)), *bestkey = malloc(K * sizeof(int)), *gbest = malloc(K * sizeof(int));
    double gscore = -1e300;
    static const double uni[26] = {8.2,1.5,2.8,4.3,12.7,2.2,2.0,6.1,7.0,0.15,0.77,4.0,2.4,6.7,7.5,1.9,0.1,6.0,6.3,9.1,2.8,1.0,2.4,0.15,2.0,0.07};
    double cum[26]; double tot = 0; for (int i = 0; i < 26; i++) { tot += uni[i]; cum[i] = tot; }
    double t0 = 200.0, t1 = 2.0;
    for (int r = 0; r < restarts; r++) {
        for (int s = 0; s < K; s++) { double u = urand() * tot; int L = 0; while (cum[L] < u) L++; key[s] = L; }
        int cnt[26] = {0};
        for (int i = 0; i < n; i++) { pt[i] = key[ct[i]]; cnt[pt[i]]++; }
        long s5 = 0; for (int j = 0; j < n - 4; j++) s5 += g(pt, j);
        double cur = total(s5, cnt), best = cur; memcpy(bestkey, key, K * sizeof(int));
        for (long it = 0; it < iters; it++) {
            double T = t0 * pow(t1 / t0, (double)it / iters);
            int s = rnd() % K; if (!npos[s]) continue;
            int old = key[s], nw = rnd() % 26; if (nw == old) continue;
            long before = 0, after = 0;
            for (int a = 0; a < nt[s]; a++) before += g(pt, touch[s][a]);
            for (int a = 0; a < npos[s]; a++) pt[pos[s][a]] = nw;
            for (int a = 0; a < nt[s]; a++) after += g(pt, touch[s][a]);
            cnt[old] -= npos[s]; cnt[nw] += npos[s];
            long ns5 = s5 - before + after; double sc = total(ns5, cnt), d = sc - cur;
            if (d >= 0 || urand() < exp(d / T)) {
                key[s] = nw; s5 = ns5; cur = sc;
                if (cur > best) { best = cur; memcpy(bestkey, key, K * sizeof(int)); }
            } else {
                for (int a = 0; a < npos[s]; a++) pt[pos[s][a]] = old;
                cnt[old] += npos[s]; cnt[nw] -= npos[s];
            }
        }
        if (best > gscore) { gscore = best; memcpy(gbest, bestkey, K * sizeof(int)); }
    }
    for (int i = 0; i < n; i++) pt[i] = gbest[ct[i]];
    printf("%.3f\n", gscore / (n - 4));
    for (int i = 0; i < n; i++) putchar('A' + pt[i]);
    putchar('\n');
    for (int s = 0; s < K; s++) printf("%d:%c ", s, 'A' + gbest[s]);
    putchar('\n');
    return 0;
}
