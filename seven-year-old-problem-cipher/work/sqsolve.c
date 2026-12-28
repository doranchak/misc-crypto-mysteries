// Simulated-annealing solver for 5x5 square digraphic ciphers (four-square / two-square family).
// Generic decrypt of a ciphertext pair (x,y):
//   (ra,ca) = position of x in S2, (rb,cb) = position of y in S3,
//   p1 = S1[ra][cb], p2 = S4[rb][ca]
// Models (ties between squares):
//   fs  : S1 = S4 = alphabetical (fixed), S2, S3 free     (standard Four-Square)
//   fsk : S1, S2, S3, S4 all free                          (fully keyed Four-Square)
//   tsh : S1 = S3 = L, S2 = S4 = R                         (horizontal Two-Square)
//   tsv : S1 = S2 = T, S3 = S4 = B                         (vertical Two-Square)
//   pf1 : S1 = S2 = S3 = S4 (one square, rectangle rule only; Playfair-like without row/col rules)
//   bf2 : Bifid with period 2: x at (r1,r2), y at (c1,c2) in G; p1 = G[r1][c1], p2 = G[r2][c2]
// Options: -rev (reverse each ciphertext pair before decrypting), -degswap (swap plaintext pair in degenerate same-row/col case
//          for two-square), -drop first|last, -omit K|Z (letter left out of the 25-letter squares).
// Score: AZdecrypt jarlve 5-gram byte table (26^5 bytes) x entropy^0.75.
// Usage: sqsolve <5g.bin> <ciphertext> <model> <omit> <rev 0/1> <drop first|last|none> <restarts> <iters> <seed> [plant]
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <time.h>

static unsigned char *G5;
static int N;            // number of letters used (even)
static int ct[2000];
static int pt[2000];
static int model;        // 0 fs 1 fsk 2 tsh 3 tsv 4 pf1
static int rev = 0, degswap = 0, dblrule = 0, perm[4] = {0, 1, 2, 3}, cfg = 0;
static int alpha[25];    // 25-letter alphabet (0..25 indices)
static int S[4][25];     // squares S1..S4 (index 0..3) cell -> letter
static int P[4][26];     // letter -> cell
static double lg[400];

static unsigned long long rs = 88172645463325252ULL;
static inline unsigned long long xr(void) { rs ^= rs << 13; rs ^= rs >> 7; rs ^= rs << 17; return rs; }
static inline double ur(void) { return (xr() >> 11) * (1.0 / 9007199254740992.0); }

static int tie[4];  // which physical square each Si refers to
static int nfree;   // number of free physical squares
static int freeidx[4];

static void rebuild_pos(void) {
    for (int s = 0; s < 4; s++) { for (int c = 0; c < 26; c++) P[s][c] = -1; for (int i = 0; i < 25; i++) P[s][S[s][i]] = i; }
}
static int Q[4][25]; // physical squares
static void sync(void) {
    for (int s = 0; s < 4; s++) memcpy(S[s], Q[tie[s]], sizeof(S[s]));
    rebuild_pos();
}
static void decrypt(void) {
    for (int i = 0; i < N; i += 2) {
        int x = ct[i], y = ct[i + 1];
        if (rev) { int t = x; x = y; y = t; }
        int a = P[1][x], b = P[2][y];
        int ra = a / 5, ca = a % 5, rb = b / 5, cb = b % 5;
        int p1, p2;
        if (model == 6) { // Playfair, decrypt rules; doubled ct pair = doubled plaintext pair (rule dblrule)
            int ax = P[0][x], ay = P[0][y]; int rx = ax / 5, cx = ax % 5, ry = ay / 5, cy = ay % 5;
            if (x == y) { int r = rx, c = cx;
                if (dblrule == 0) c = (c + 4) % 5; else if (dblrule == 1) r = (r + 4) % 5; else if (dblrule == 2) { r = (r + 4) % 5; c = (c + 4) % 5; }
                p1 = p2 = S[0][r * 5 + c]; }
            else if (rx == ry) { p1 = S[0][rx * 5 + (cx + 4) % 5]; p2 = S[0][ry * 5 + (cy + 4) % 5]; }
            else if (cx == cy) { p1 = S[0][((rx + 4) % 5) * 5 + cx]; p2 = S[0][((ry + 4) % 5) * 5 + cy]; }
            else { p1 = S[0][rx * 5 + cy]; p2 = S[0][ry * 5 + cx]; }
            pt[i] = p1; pt[i + 1] = p2; continue;
        }
        if (model == 7) { // generic fractionation: ct digits D[j] = plain digits Pd[perm[j]]
            int D[4] = {ra, ca, rb, cb}, Pd[4];
            for (int j = 0; j < 4; j++) Pd[perm[j]] = D[j];
            pt[i] = S[0][Pd[0] * 5 + Pd[1]]; pt[i + 1] = S[3][Pd[2] * 5 + Pd[3]]; continue;
        }
        if (model == 5) { p1 = S[0][ra * 5 + rb]; p2 = S[0][ca * 5 + cb]; }   // Bifid period 2: x=(r1,r2), y=(c1,c2)
        else { p1 = S[0][ra * 5 + cb]; p2 = S[3][rb * 5 + ca]; }
        if (degswap) {
            if ((model == 2 && ra == rb) || (model == 3 && ca == cb)) { int t = p1; p1 = p2; p2 = t; }
        }
        pt[i] = p1; pt[i + 1] = p2;
    }
}
static double score(void) {
    double s = 0; int cnt[26] = {0};
    for (int i = 0; i < N; i++) cnt[pt[i]]++;
    for (int i = 0; i + 4 < N; i++) {
        int idx = (((pt[i] * 26 + pt[i + 1]) * 26 + pt[i + 2]) * 26 + pt[i + 3]) * 26 + pt[i + 4];
        s += G5[idx];
    }
    double e = 0; for (int c = 0; c < 26; c++) if (cnt[c]) e -= cnt[c] * lg[cnt[c]] ; // placeholder replaced below
    // entropy of letter distribution
    double H = 0; for (int c = 0; c < 26; c++) if (cnt[c]) { double p = (double)cnt[c] / N; H -= p * log2(p); }
    (void)e;
    return s / (N - 4) * pow(H / 4.17, 0.75);
}
static void shuffle(int *a, int n) { for (int i = n - 1; i > 0; i--) { int j = xr() % (i + 1); int t = a[i]; a[i] = a[j]; a[j] = t; } }

int main(int argc, char **argv) {
    if (argc < 10) { fprintf(stderr, "usage\n"); return 1; }
    FILE *f = fopen(argv[1], "rb"); G5 = malloc(11881376); fread(G5, 1, 11881376, f); fclose(f);
    const char *ctxt = argv[2];
    const char *m = argv[3];
    model = !strcmp(m, "fs") ? 0 : !strcmp(m, "fsk") ? 1 : !strcmp(m, "tsh") ? 2 : !strcmp(m, "tsv") ? 3 : !strcmp(m, "bf2") ? 5 : !strcmp(m, "pf") ? 6 : !strcmp(m, "perm") ? 7 : 4;
    char omit = argv[4][0];
    rev = atoi(argv[5]) & 1; degswap = (atoi(argv[5]) >> 1) & 1; dblrule = (atoi(argv[5]) >> 2) & 3;
    const char *drop = argv[6];
    int restarts = atoi(argv[7]); long iters = atol(argv[8]); rs ^= (unsigned long long)atoll(argv[9]) * 2654435761ULL; for (int i = 0; i < 20; i++) xr();
    int k = 0; for (int c = 0; c < 26; c++) if ('A' + c != omit) alpha[k++] = c;
    int L = strlen(ctxt); int st = 0, en = L;
    if (!strcmp(drop, "first")) st = 1; else if (!strcmp(drop, "last")) en = L - 1;
    N = 0; for (int i = st; i < en; i++) { int c = ctxt[i] - 'A'; if (c == omit - 'A') c = (omit == 'K') ? 2 : 18; ct[N++] = c; }
    if (N & 1) N--;
    for (int i = 0; i < 400; i++) lg[i] = i ? log(i) : 0;
    // ties
    if (model == 0) { tie[0] = 0; tie[3] = 0; tie[1] = 1; tie[2] = 2; nfree = 2; freeidx[0] = 1; freeidx[1] = 2; }
    else if (model == 1) { for (int s = 0; s < 4; s++) tie[s] = s; nfree = 4; for (int s = 0; s < 4; s++) freeidx[s] = s; }
    else if (model == 2) { tie[0] = 0; tie[2] = 0; tie[1] = 1; tie[3] = 1; nfree = 2; freeidx[0] = 0; freeidx[1] = 1; }
    else if (model == 3) { tie[0] = 0; tie[1] = 0; tie[2] = 1; tie[3] = 1; nfree = 2; freeidx[0] = 0; freeidx[1] = 1; }
    else if (model == 7) {
        const char *pe = getenv("PERM"); if (pe) for (int j = 0; j < 4; j++) perm[j] = pe[j] - '0';
        cfg = getenv("CFG") ? atoi(getenv("CFG")) : 0;
        if (cfg == 0) { for (int s = 0; s < 4; s++) tie[s] = 0; nfree = 1; freeidx[0] = 0; }
        else if (cfg == 1) { tie[0] = tie[3] = 0; tie[1] = tie[2] = 1; nfree = 1; freeidx[0] = 1; }
        else { tie[0] = tie[3] = 0; tie[1] = 1; tie[2] = 2; nfree = 2; freeidx[0] = 1; freeidx[1] = 2; }
    }
    else { for (int s = 0; s < 4; s++) tie[s] = 0; nfree = 1; freeidx[0] = 0; }  // pf1 and bf2: one square
    if (getenv("KEY")) { const char *kk = getenv("KEY"); for (int s2 = 0; s2 < 4; s2++) for (int i = 0; i < 25; i++) S[s2][i] = kk[s2 * 26 + i] - 'A';
        rebuild_pos(); decrypt(); printf("KEYSCORE %.3f ", score()); for (int i = 0; i < N; i++) putchar('A' + pt[i]); putchar('\n'); return 0; }
    double gbest = -1; int gQ[4][25]; char gpt[2000];
    for (int r = 0; r < restarts; r++) {
        for (int s = 0; s < 4; s++) memcpy(Q[s], alpha, sizeof(alpha));
        for (int fi = 0; fi < nfree; fi++) shuffle(Q[freeidx[fi]], 25);
        sync(); decrypt(); double cur = score(); double best = cur; int bQ[4][25]; memcpy(bQ, Q, sizeof(Q));
        double T0 = getenv("T0") ? atof(getenv("T0")) : 6.0, T1 = getenv("T1") ? atof(getenv("T1")) : 0.05;
        for (long it = 0; it < iters; it++) {
            double T = T0 * pow(T1 / T0, (double)it / iters);
            int q = freeidx[xr() % nfree];
            int mv = xr() % 20; int saveQ[4][25]; memcpy(saveQ, Q, sizeof(Q));
            if (mv < 16) { int a = xr() % 25, b = xr() % 25; int t = Q[q][a]; Q[q][a] = Q[q][b]; Q[q][b] = t; }
            else if (mv < 18) { // row swap; for two-square horizontal it is applied jointly to both squares
                int a = xr() % 5, b = xr() % 5;
                for (int fi = 0; fi < nfree; fi++) { int qq = freeidx[fi]; if (qq != q && model != 2) continue;
                    for (int j = 0; j < 5; j++) { int t = Q[qq][a * 5 + j]; Q[qq][a * 5 + j] = Q[qq][b * 5 + j]; Q[qq][b * 5 + j] = t; } } }
            else { // column swap; joint for two-square vertical
                int a = xr() % 5, b = xr() % 5;
                for (int fi = 0; fi < nfree; fi++) { int qq = freeidx[fi]; if (qq != q && model != 3) continue;
                    for (int j = 0; j < 5; j++) { int t = Q[qq][j * 5 + a]; Q[qq][j * 5 + a] = Q[qq][j * 5 + b]; Q[qq][j * 5 + b] = t; } } }
            sync(); decrypt(); double sc = score();
            if (sc >= cur || ur() < exp((sc - cur) / T)) { cur = sc; if (cur > best) { best = cur; memcpy(bQ, Q, sizeof(Q)); } }
            else { memcpy(Q, saveQ, sizeof(Q)); }
        }
        memcpy(Q, bQ, sizeof(Q)); sync(); decrypt();
        if (best > gbest) { gbest = best; memcpy(gQ, bQ, sizeof(bQ)); for (int i = 0; i < N; i++) gpt[i] = 'A' + pt[i]; gpt[N] = 0; }
    }
    memcpy(Q, gQ, sizeof(Q)); sync();
    printf("%.3f %s omit=%c rev=%d drop=%s squares=", gbest, m, omit, atoi(argv[5]), drop);
    for (int s = 0; s < 4; s++) { for (int i = 0; i < 25; i++) putchar('A' + S[s][i]); putchar(s < 3 ? '/' : ' '); }
    printf("PT=%s\n", gpt);
    return 0;
}
