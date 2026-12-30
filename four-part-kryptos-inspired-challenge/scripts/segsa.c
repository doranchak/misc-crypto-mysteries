// Part 4 segmentation annealer: fixed token count N, variants for reversal / key domain / phase.
// usage: segsa digits.txt N KEY rev keydom ph iters restarts seed [nlpen] [T0] [T1] [spiral]
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <stdint.h>
#include <sys/mman.h>
#include <fcntl.h>
#include <unistd.h>

static const char *ALPHA = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789.,!?";
static unsigned char *T6;
static char D[2000]; static int ND;
static int N, KL, K[64], REV, KDOM, PH, SPON = 1;
static int SP[40];
static double NLPEN = 120.0;

static int u2n(int u) { return u == 39 ? 39 : (5 * ((u - 1 + 39) % 39)) % 39; }
static int n2u(int n) { return n == 39 ? 39 : (8 * n + 1) % 39; }

static void make_spiral(void) {
    int W = 5, H = 8, seen[8][5] = {{0}}, r = 0, c = 0, di = 0;
    int dr[4] = {1, 0, -1, 0}, dc[4] = {0, 1, 0, -1};
    for (int k = 0; k < 40; k++) {
        SP[k] = r * W + c; seen[r][c] = 1;
        int nr = r, nc = c;
        for (int t = 0; t < 2; t++) {
            nr = r + dr[di % 4]; nc = c + dc[di % 4];
            if (nr >= 0 && nr < H && nc >= 0 && nc < W && !seen[nr][nc]) break;
            di++;
        }
        r = nr; c = nc;
    }
}

// token value at digit position d with length l; -1 if invalid
static int tokval(int d, int l) {
    int a = D[d] - '0';
    if (l == 1) return (a >= 1 && a <= 9) ? a : -1;
    int b = D[d + 1] - '0';
    if (a == 0 && b == 4) return 0;
    if (b >= 1 && b <= 3) return a + 10 * b;
    return -1;
}

static int feas[400][2000];  // feas[i][d]: tokens i..N-1 can exactly cover digits d..ND-1
static void build_feas(void) {
    memset(feas, 0, sizeof feas);
    feas[N][ND] = 1;
    for (int i = N - 1; i >= 0; i--)
        for (int d = 0; d < ND; d++) {
            if (tokval(d, 1) >= 0 && feas[i + 1][d + 1]) feas[i][d] = 1;
            if (d + 2 <= ND && tokval(d, 2) >= 0 && feas[i + 1][d + 2]) feas[i][d] = 1;
        }
}

static void decode(const int *len, int *P) {
    int u[400], start = 0, t[400];
    for (int i = 0; i < N; i++) { t[i] = tokval(start, len[i]); start += len[i]; }
    for (int j = 0; j < N; j++) u[j] = REV ? t[N - 1 - j] : t[j];
    if (KDOM == 0) {
        int c[400];
        for (int j = 0; j < N; j++) c[j] = u2n(((u[j] - K[(j + PH) % KL]) % 40 + 40) % 40);
        for (int b = 0; b < N / 40; b++)
            for (int k = 0; k < 40; k++) P[b * 40 + k] = SPON ? c[b * 40 + SP[k]] : c[b * 40 + k];
    } else {
        int v[400];
        for (int b = 0; b < N / 40; b++)
            for (int k = 0; k < 40; k++) v[b * 40 + k] = SPON ? u[b * 40 + SP[k]] : u[b * 40 + k];
        for (int p = 0; p < N; p++) P[p] = u2n(((v[p] - K[(p + PH) % KL]) % 40 + 40) % 40);
    }
}

static double score(const int *P) {
    int L[400], m = 0, nl = 0;
    for (int p = 0; p < N; p++) { if (P[p] < 26) L[m++] = P[p]; else nl++; }
    double s = 0;
    for (int i = 0; i + 6 <= m; i++) {
        int idx = ((((L[i] * 26 + L[i + 1]) * 26 + L[i + 2]) * 26 + L[i + 3]) * 26 + L[i + 4]) * 26 + L[i + 5];
        s += T6[idx];
    }
    return s - NLPEN * nl;
}

static uint64_t rs = 88172645463325252ULL;
static inline uint64_t xr(void) { rs ^= rs << 13; rs ^= rs >> 7; rs ^= rs << 17; return rs; }
static inline double ur(void) { return (xr() >> 11) * (1.0 / 9007199254740992.0); }

static void random_seg(int *len) {
    int d = 0;
    for (int i = 0; i < N; i++) {
        int ok1 = tokval(d, 1) >= 0 && feas[i + 1][d + 1];
        int ok2 = d + 2 <= ND && tokval(d, 2) >= 0 && feas[i + 1][d + 2];
        int l = ok1 && ok2 ? (ur() < 0.5 ? 1 : 2) : (ok1 ? 1 : 2);
        len[i] = l; d += l;
    }
}

static int valid_range(const int *len, int a, int b) {  // check tokens a..b
    int d = 0;
    for (int i = 0; i < a; i++) d += len[i];
    for (int i = a; i <= b; i++) { if (tokval(d, len[i]) < 0) return 0; d += len[i]; }
    return 1;
}

int main(int argc, char **argv) {
    if (argc < 10) { fprintf(stderr, "usage\n"); return 1; }
    FILE *f = fopen(argv[1], "r"); ND = 0; int ch;
    while ((ch = fgetc(f)) != EOF) if (ch >= '0' && ch <= '9') D[ND++] = ch;
    fclose(f);
    N = atoi(argv[2]);
    KL = strlen(argv[3]);
    for (int i = 0; i < KL; i++) K[i] = strchr(ALPHA, argv[3][i]) - ALPHA;
    REV = atoi(argv[4]); KDOM = atoi(argv[5]); PH = atoi(argv[6]);
    long iters = atol(argv[7]); int restarts = atoi(argv[8]); rs ^= (uint64_t)atol(argv[9]) * 2654435761ULL;
    if (argc > 10) NLPEN = atof(argv[10]);
    double T0 = argc > 11 ? atof(argv[11]) : 200, T1 = argc > 12 ? atof(argv[12]) : 2;
    if (argc > 13) SPON = atoi(argv[13]);
    make_spiral();
    int fd = open(getenv("B6") ? getenv("B6") : "b6.bin", O_RDONLY);
    T6 = mmap(NULL, 308915776, PROT_READ, MAP_PRIVATE, fd, 0);
    build_feas();
    if (!feas[0][0]) { printf("infeasible N=%d\n", N); return 0; }
    int len[400], best[400], P[400]; double gbest = -1e18; int gbl[400];
    for (int r = 0; r < restarts; r++) {
        random_seg(len);
        decode(len, P); double cur = score(P), bs = cur; memcpy(best, len, sizeof(int) * N);
        for (long it = 0; it < iters; it++) {
            double T = T0 * pow(T1 / T0, (double)it / iters);
            int cand[400], ok = 0, mv = xr() % 3;
            memcpy(cand, len, sizeof(int) * N);
            if (mv == 0) {  // local re-split: adjacent (1,2)<->(2,1)
                int i = xr() % (N - 1);
                if (cand[i] != cand[i + 1]) { int t = cand[i]; cand[i] = cand[i + 1]; cand[i + 1] = t; ok = valid_range(cand, i, i + 1); }
            } else {  // merge at p (two singles -> double), split at q (double -> two singles)
                int p = xr() % (N - 1);
                int w = 1 + xr() % ((xr() & 3) == 0 ? N : 20);
                int q = (xr() & 1) ? p + w : p - w;
                if (q < 0 || q >= N || cand[p] != 1 || cand[p + 1] != 1 || q == p || q == p + 1) goto rej;
                if (cand[q] != 2) goto rej;
                int tmp[402], m = 0;
                for (int k = 0; k < N; k++) {
                    if (k == p) { tmp[m++] = 2; k++; continue; }
                    if (k == q) { tmp[m++] = 1; tmp[m++] = 1; continue; }
                    tmp[m++] = cand[k];
                }
                memcpy(cand, tmp, sizeof(int) * N);
                int a = p < q ? p : q, b = (p < q ? q : p) + 1;
                if (b >= N) b = N - 1;
                // validity only changes for merged/split tokens, but check the span
                ok = valid_range(cand, a, b);
            }
            if (!ok) goto rej;
            decode(cand, P); double s = score(P);
            if (s >= cur || ur() < exp((s - cur) / T)) { cur = s; memcpy(len, cand, sizeof(int) * N); if (s > bs) { bs = s; memcpy(best, len, sizeof(int) * N); } }
            rej:;
        }
        decode(best, P);
        printf("r%d %.0f ", r, bs);
        for (int p = 0; p < N; p++) putchar(ALPHA[P[p]]);
        putchar('\n'); fflush(stdout);
        if (bs > gbest) { gbest = bs; memcpy(gbl, best, sizeof(int) * N); }
    }
    printf("BEST %.0f SEG ", gbest);
    for (int i = 0; i < N; i++) putchar('0' + gbl[i]);
    putchar('\n');
    return 0;
}
