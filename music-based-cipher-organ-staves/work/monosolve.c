/* Injective (mono-alphabetic) substitution SA solver with AZdecrypt 5-gram byte tables.
 * usage: monosolve CIPHER TABLE -A 26|27 [-r restarts] [-i iters] [-t0 T0] [-t1 T1] [-seed s] [-fix sym=letter ...]
 * CIPHER: whitespace-separated symbol ids (0..S-1). A=27: letter 26 = space ('_'), table has 27^5 entries.
 * Output: one line per restart: score <tab> plaintext, sorted by caller. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <stdint.h>
static unsigned char *T; static int A = 26, L = 0, S = 0, cip[4096];
static uint64_t rs = 88172645463325252ULL;
static inline uint64_t rnd(void) { rs ^= rs << 13; rs ^= rs >> 7; rs ^= rs << 17; return rs; }
static inline double rndu(void) { return (rnd() >> 11) * (1.0 / 9007199254740992.0); }
static int fixedsym[256], fixedlet[256], nfix = 0;
static double score(const int *key) {
    double s = 0; int pt[4096];
    for (int i = 0; i < L; i++) pt[i] = key[cip[i]];
    for (int i = 0; i + 5 <= L; i++) {
        long idx = 0; for (int k = 0; k < 5; k++) idx = idx * A + pt[i + k];
        s += T[idx];
    }
    return s;
}
int main(int argc, char **argv) {
    if (argc < 3) { fprintf(stderr, "usage\n"); return 1; }
    int R = 50; long iters = 200000; double t0 = 40, t1 = 0.5;
    for (int i = 3; i < argc; i++) {
        if (!strcmp(argv[i], "-A")) A = atoi(argv[++i]);
        else if (!strcmp(argv[i], "-r")) R = atoi(argv[++i]);
        else if (!strcmp(argv[i], "-i")) iters = atol(argv[++i]);
        else if (!strcmp(argv[i], "-t0")) t0 = atof(argv[++i]);
        else if (!strcmp(argv[i], "-t1")) t1 = atof(argv[++i]);
        else if (!strcmp(argv[i], "-seed")) rs = strtoull(argv[++i], 0, 10) * 2654435761ULL + 1;
        else if (!strcmp(argv[i], "-fix")) { int a; char c; sscanf(argv[++i], "%d=%c", &a, &c); fixedsym[nfix] = a; fixedlet[nfix++] = (c == '_') ? 26 : c - 'A'; }
    }
    FILE *f = fopen(argv[1], "r"); int v; while (fscanf(f, "%d", &v) == 1) { cip[L++] = v; if (v + 1 > S) S = v + 1; } fclose(f);
    long n = 1; for (int k = 0; k < 5; k++) n *= A;
    T = malloc(n); f = fopen(argv[2], "rb"); if (fread(T, 1, n, f) != (size_t)n) { fprintf(stderr, "table size\n"); return 1; } fclose(f);
    if (S > A) { fprintf(stderr, "too many symbols %d > %d\n", S, A); return 1; }
    for (int r = 0; r < R; r++) {
        int perm[32]; for (int i = 0; i < A; i++) perm[i] = i;
        for (int i = A - 1; i > 0; i--) { int j = rnd() % (i + 1); int t = perm[i]; perm[i] = perm[j]; perm[j] = t; }
        /* apply fixes: symbol fixedsym -> letter fixedlet, by swapping */
        int isfixed[32] = {0};
        for (int q = 0; q < nfix; q++) { int s = fixedsym[q], l = fixedlet[q]; for (int j = 0; j < A; j++) if (perm[j] == l) { perm[j] = perm[s]; perm[s] = l; break; } isfixed[s] = 1; }
        double cur = score(perm), best = cur; int bk[32]; memcpy(bk, perm, sizeof perm);
        for (long it = 0; it < iters; it++) {
            double T_ = t0 * pow(t1 / t0, (double)it / iters);
            int a = rnd() % S; if (isfixed[a]) continue;
            int b = rnd() % A; if (b == a || (b < S && isfixed[b])) continue;
            int t = perm[a]; perm[a] = perm[b]; perm[b] = t;
            double ns = score(perm);
            if (ns >= cur || rndu() < exp((ns - cur) / T_)) { cur = ns; if (cur > best) { best = cur; memcpy(bk, perm, sizeof perm); } }
            else { t = perm[a]; perm[a] = perm[b]; perm[b] = t; }
        }
        printf("%.0f\t", best);
        for (int i = 0; i < L; i++) putchar(bk[cip[i]] == 26 ? '_' : 'A' + bk[cip[i]]);
        printf("\tkey=");
        for (int s = 0; s < S; s++) putchar(bk[s] == 26 ? '_' : 'A' + bk[s]);
        putchar('\n'); fflush(stdout);
    }
    return 0;
}
