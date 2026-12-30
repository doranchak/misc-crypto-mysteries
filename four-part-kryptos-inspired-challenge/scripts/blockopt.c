// Block-decomposed Part 4 solver.
// Plaintext block b = reversed-token indices 40b..40b+39 = a contiguous digit span [a,c) of the digit string
// (block 0 ends at the end of the string). Key phase depends only on the token index, so each block can be
// optimised independently for each candidate span; a DP then chains spans: c_0 = ND, a_b = c_{b+1}, a_last = 0.
// usage: blockopt digits KEY kdom ph nblocks iters restarts seed [nlpen] [Lmin] [Lmax] [rev]
//   prints per-block best (span, score, text) and the DP optimum.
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
static int KL, K[64], KDOM, PH, REV = 1;
static int SP[40];
static double NLPEN = 120.0;
static int u2n(int u) { return u == 39 ? 39 : (5 * ((u - 1 + 39) % 39)) % 39; }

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
static int tokval(int d, int l) {
    if (d < 0 || d + l > ND) return -1;
    int a = D[d] - '0';
    if (l == 1) return (a >= 1 && a <= 9) ? a : -1;
    int b = D[d + 1] - '0';
    if (a == 0 && b == 4) return 0;
    if (b >= 1 && b <= 3) return a + 10 * b;
    return -1;
}
static uint64_t rs = 88172645463325252ULL;
static inline uint64_t xr(void) { rs ^= rs << 13; rs ^= rs >> 7; rs ^= rs << 17; return rs; }
static inline double ur(void) { return (xr() >> 11) * (1.0 / 9007199254740992.0); }

// decode block b from span start a with 40 forward token lengths len[0..39] -> P[40]
static void decode_block(int b, int a, const int *len, int *P) {
    int t[40], d = a, u[40];
    for (int k = 0; k < 40; k++) { t[k] = tokval(d, len[k]); d += len[k]; }
    for (int i = 0; i < 40; i++) u[i] = REV ? t[39 - i] : t[i];  // u[i] has token index j = 40b+i
    if (KDOM == 0) {
        int c[40];
        for (int i = 0; i < 40; i++) c[i] = u2n(((u[i] - K[(40 * b + i + PH) % KL]) % 40 + 40) % 40);
        for (int k = 0; k < 40; k++) P[k] = c[SP[k]];
    } else {
        for (int k = 0; k < 40; k++) P[k] = u2n(((u[SP[k]] - K[(40 * b + k + PH) % KL]) % 40 + 40) % 40);
    }
}
static double score40(const int *P) {
    int L[40], m = 0, nl = 0;
    for (int p = 0; p < 40; p++) { if (P[p] < 26) L[m++] = P[p]; else nl++; }
    double s = 0;
    for (int i = 0; i + 6 <= m; i++)
        s += T6[((((L[i] * 26 + L[i + 1]) * 26 + L[i + 2]) * 26 + L[i + 3]) * 26 + L[i + 4]) * 26 + L[i + 5]];
    return s - NLPEN * nl;
}
// feasibility of covering span [a, a+Lspan) with exactly n tokens from token k on
static int fz[41][100];
static int build_fz(int a, int Lspan) {
    memset(fz, 0, sizeof fz);
    fz[40][Lspan] = 1;
    for (int k = 39; k >= 0; k--)
        for (int o = 0; o < Lspan; o++) {
            if (tokval(a + o, 1) >= 0 && fz[k + 1][o + 1]) fz[k][o] = 1;
            if (o + 2 <= Lspan && tokval(a + o, 2) >= 0 && fz[k + 1][o + 2]) fz[k][o] = 1;
        }
    return fz[0][0];
}
static void rand_seg(int a, int Lspan, int *len) {
    int o = 0;
    for (int k = 0; k < 40; k++) {
        int ok1 = tokval(a + o, 1) >= 0 && fz[k + 1][o + 1];
        int ok2 = o + 2 <= Lspan && tokval(a + o, 2) >= 0 && fz[k + 1][o + 2];
        int l = ok1 && ok2 ? (ur() < 0.5 ? 1 : 2) : (ok1 ? 1 : 2);
        len[k] = l; o += l;
    }
}
static int valid_all(int a, const int *len) {
    int d = a;
    for (int k = 0; k < 40; k++) { if (tokval(d, len[k]) < 0) return 0; d += len[k]; }
    return 1;
}
static long ITERS = 40000; static int RESTARTS = 4;
static double T0 = 60, T1 = 1;
static double opt_block(int b, int a, int Lspan, int *bestlen) {
    if (!build_fz(a, Lspan)) return -1e18;
    double gb = -1e18; int len[40], cand[40], P[40];
    for (int r = 0; r < RESTARTS; r++) {
        rand_seg(a, Lspan, len);
        decode_block(b, a, len, P); double cur = score40(P), bs = cur; int bl[40]; memcpy(bl, len, sizeof bl);
        for (long it = 0; it < ITERS; it++) {
            double T = T0 * pow(T1 / T0, (double)it / ITERS);
            memcpy(cand, len, sizeof cand);
            int mv = xr() % 3;
            if (mv == 0) {
                int i = xr() % 39;
                if (cand[i] == cand[i + 1]) continue;
                int t = cand[i]; cand[i] = cand[i + 1]; cand[i + 1] = t;
            } else {
                int p = xr() % 39, q = xr() % 40;
                if (cand[p] != 1 || cand[p + 1] != 1 || q == p || q == p + 1 || cand[q] != 2) continue;
                int tmp[42], m = 0;
                for (int k = 0; k < 40; k++) {
                    if (k == p) { tmp[m++] = 2; k++; continue; }
                    if (k == q) { tmp[m++] = 1; tmp[m++] = 1; continue; }
                    tmp[m++] = cand[k];
                }
                memcpy(cand, tmp, sizeof cand);
            }
            if (!valid_all(a, cand)) continue;
            decode_block(b, a, cand, P); double s = score40(P);
            if (s >= cur || ur() < exp((s - cur) / T)) { cur = s; memcpy(len, cand, sizeof len); if (s > bs) { bs = s; memcpy(bl, len, sizeof bl); } }
        }
        if (bs > gb) { gb = bs; memcpy(bestlen, bl, sizeof bl); }
    }
    return gb;
}

#define MAXB 12
static double BS[MAXB][2000][100];  // BS[b][c][L]: best score for block b ending at c with span length L
static unsigned char BL[MAXB][2000][100][40];

int main(int argc, char **argv) {
    FILE *f = fopen(argv[1], "r"); int ch;
    while ((ch = fgetc(f)) != EOF) if (ch >= '0' && ch <= '9') D[ND++] = ch;
    fclose(f);
    KL = strlen(argv[2]);
    for (int i = 0; i < KL; i++) K[i] = strchr(ALPHA, argv[2][i]) - ALPHA;
    KDOM = atoi(argv[3]); PH = atoi(argv[4]);
    int NB = atoi(argv[5]); ITERS = atol(argv[6]); RESTARTS = atoi(argv[7]);
    rs ^= (uint64_t)atol(argv[8]) * 2654435761ULL;
    if (argc > 9) NLPEN = atof(argv[9]);
    int Lmin = argc > 10 ? atoi(argv[10]) : 58, Lmax = argc > 11 ? atoi(argv[11]) : 80;
    if (argc > 12) REV = atoi(argv[12]);
    make_spiral();
    int fd = open(getenv("B6") ? getenv("B6") : "b6.bin", O_RDONLY);
    T6 = mmap(NULL, 308915776, PROT_READ, MAP_PRIVATE, fd, 0);
    // reachable end positions per block
    static char reach[MAXB + 1][2000];
    memset(reach, 0, sizeof reach);
    reach[0][ND] = 1;
    for (int b = 0; b < NB; b++) {
        for (int c = 0; c <= ND; c++) {
            if (!reach[b][c]) continue;
            for (int L = Lmin; L <= Lmax; L++) {
                int a = c - L;
                if (a < 0) { BS[b][c][L] = -1e18; continue; }
                // the remaining blocks must fit in a
                int rem = NB - 1 - b;
                if (a < rem * Lmin || a > rem * Lmax) { BS[b][c][L] = -1e18; continue; }
                int len[40];
                double s = opt_block(b, a, L, len);
                BS[b][c][L] = s;
                if (s > -1e17) { for (int k = 0; k < 40; k++) BL[b][c][L][k] = len[k]; reach[b + 1][a] = 1; }
            }
        }
        // report block b best over its spans
        double bb = -1e18; int bc = 0, bLL = 0;
        for (int c = 0; c <= ND; c++) if (reach[b][c]) for (int L = Lmin; L <= Lmax; L++) if (BS[b][c][L] > bb) { bb = BS[b][c][L]; bc = c; bLL = L; }
        int len[40], P[40];
        for (int k = 0; k < 40; k++) len[k] = BL[b][bc][bLL][k];
        decode_block(b, bc - bLL, len, P);
        printf("block %d best %.0f span [%d,%d) ", b, bb, bc - bLL, bc);
        for (int k = 0; k < 40; k++) putchar(ALPHA[P[k]]);
        putchar('\n'); fflush(stdout);
    }
    // DP: V[b][c] = best total for blocks b..NB-1 given block b ends at c
    static double V[MAXB + 1][2000]; static int CH[MAXB][2000];
    for (int c = 0; c <= ND; c++) V[NB][c] = (c == 0) ? 0 : -1e18;
    for (int b = NB - 1; b >= 0; b--)
        for (int c = 0; c <= ND; c++) {
            V[b][c] = -1e18; CH[b][c] = -1;
            if (!reach[b][c]) continue;
            for (int L = Lmin; L <= Lmax; L++) {
                int a = c - L;
                if (a < 0 || BS[b][c][L] < -1e17) continue;
                double v = BS[b][c][L] + V[b + 1][a];
                if (v > V[b][c]) { V[b][c] = v; CH[b][c] = L; }
            }
        }
    printf("DP total %.0f\n", V[0][ND]);
    if (V[0][ND] < -1e17) return 0;
    int c = ND; char full[600]; int fl = 0;
    printf("SEGSPANS");
    for (int b = 0; b < NB; b++) {
        int L = CH[b][c], len[40], P[40];
        for (int k = 0; k < 40; k++) len[k] = BL[b][c][L][k];
        decode_block(b, c - L, len, P);
        for (int k = 0; k < 40; k++) full[fl++] = ALPHA[P[k]];
        printf(" %d:%d:%.0f", c - L, c, BS[b][c][L]);
        c -= L;
    }
    full[fl] = 0;
    printf("\nPLAIN %s\n", full);
    // emit forward-order length string for verification
    c = ND; printf("LENS ");
    char lens[400]; int nl = 0;
    for (int b = 0; b < NB; b++) { int L = CH[b][c]; for (int k = 39; k >= 0; k--) lens[nl++] = '0' + BL[b][c][L][k]; c -= L; }
    for (int i = nl - 1; i >= 0; i--) putchar(lens[i]);
    putchar('\n');
    return 0;
}
