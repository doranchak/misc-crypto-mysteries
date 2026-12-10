/* Blind solver for the crypto number table (Syllabary) challenge.
 *
 * Known: the published 10x10 table of cells.  Unknown: which cipher digit labels each row and
 * each column (two permutations of 0-9, 10!^2 ~ 1.3e13 keys).  Simulated annealing over the two
 * permutations; a move swaps two row labels or two column labels.  Score = mean English n-gram
 * byte over the decrypted letters (digit cells removed) minus a penalty per digit cell.
 * The plaintext is never used.
 *
 * build: cc -O3 -o sa sa.c -lm
 * run:   ./sa NGRAMFILE N RESTARTS ITERS SEED [T0 T1 DIGITPEN LENPEN CTFILE]
 * CTFILE (optional): read the cipher numbers from this file instead of the challenge.
 * TRACE=k (env): print the current state every k moves to stderr (up to TRACE_MAX moves).
 * LENPEN (default 0) subtracts LENPEN x mean letters per letter-cell (an optional prior for
 * encipherers who mostly use single letters).
 * prints one line per restart: score rowkey colkey   (key = cipher digit for base rows/cols 1..9,0)
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>

static const char *ROWS[10] = {
    "A 1 AL AN AND AR ARE AS AT ATE",
    "ATI B 2 BE C 3 CA CE CO COM",
    "D 4 DA DE E 5 EA ED EN ENT",
    "ER ERE ERS ES EST F 6 G 7 H",
    "8 HAS HE I 9 IN ING ION IS IT",
    "IVE J 0 K L LA LE M ME N",
    "ND NE NT O OF ON OR OU P Q",
    "R RA RE RED RES RI RO S SE SH",
    "ST STO T TE TED TER TH THE THI THR",
    "TI TO U V VE W WE X Y Z"};
static const char *CT =
    "93 83 03 91 84 92 05 91 83 71 08 51 58 80 83 43 88 66 57 97 55 "
    "02 54 00 66 12 10 49 35 65 33 50 07 83 33 84 20 88 10 59 65 65 59 70 92 10 59 59 91 54 83 97 02 52 97 "
    "97 07 71 12 16 92 10 57 05 91 83 10 90 83 28 52 91 88 69 49 65 59 64 90 91 83 69 37 "
    "00 12 16 91 85 70 81 69 81 50 12 92 70 81 60 10 90 21 59 59 64 90 02 74 52 "
    "70 49 65 65 01 83 25 16 83 54 60 74 12 07 71 53 40 92 25 36 13 55 77 16 49 25 16 44 82 "
    "62 81 65 16 84 40 92 01 80 70 81 65 55 92 16 84 29 16 40 33 92 "
    "29 66 25 16 74 52 70 49 65 65 10 40 31 28 59 72 24 51 83 40 47 10 71 03 92 03 "
    "40 93 03 71 25 73 50 02";

static char cell[10][10][4];
static int isdig[10][10];
static int ncipher, crow[400], ccol[400];   /* cipher digits */
static unsigned char *ng;
static int N;
static double DPEN = 40.0, LPEN = 0.0;

static unsigned long long rs = 88172645463325252ULL;
static inline unsigned long long xr(void) { rs ^= rs << 13; rs ^= rs >> 7; rs ^= rs << 17; return rs; }
static inline double ur(void) { return (xr() >> 11) * (1.0 / 9007199254740992.0); }

/* rinv[d] = base row index for cipher row digit d */
static double score(const int *rinv, const int *cinv) {
    static int buf[2000];
    int L = 0, nd = 0;
    for (int k = 0; k < ncipher; k++) {
        int r = rinv[crow[k]], c = cinv[ccol[k]];
        if (isdig[r][c]) { nd++; continue; }
        for (const char *p = cell[r][c]; *p; p++) buf[L++] = *p - 'A';
    }
    long s = 0; int w = 0;
    for (int i = 0; i + N <= L; i++) {
        int idx = 0;
        for (int j = 0; j < N; j++) idx = idx * 26 + buf[i + j];
        s += ng[idx]; w++;
    }
    return (double)s / w - DPEN * nd / ncipher - LPEN * (double)L / (ncipher - nd);
}

int main(int argc, char **argv) {
    if (argc < 6) { fprintf(stderr, "usage\n"); return 1; }
    const char *fn = argv[1]; N = atoi(argv[2]);
    int restarts = atoi(argv[3]); long iters = atol(argv[4]); rs ^= (unsigned long long)atoll(argv[5]) * 2654435761ULL;
    double T0 = argc > 6 ? atof(argv[6]) : 4.0, T1 = argc > 7 ? atof(argv[7]) : 0.05;
    if (argc > 8) DPEN = atof(argv[8]);
    if (argc > 9) LPEN = atof(argv[9]);
    long sz = 1; for (int i = 0; i < N; i++) sz *= 26;
    ng = malloc(sz); FILE *f = fopen(fn, "rb"); if (!f || fread(ng, 1, sz, f) != (size_t)sz) { fprintf(stderr, "ngram read\n"); return 1; } fclose(f);
    for (int r = 0; r < 10; r++) {
        char tmp[64]; strcpy(tmp, ROWS[r]); int c = 0;
        for (char *t = strtok(tmp, " "); t; t = strtok(NULL, " ")) { strcpy(cell[r][c], t); isdig[r][c] = (t[0] >= '0' && t[0] <= '9'); c++; }
    }
    static char ctbuf[8192]; const char *ctp = CT;
    if (argc > 10) { FILE *g = fopen(argv[10], "r"); size_t m = fread(ctbuf, 1, sizeof ctbuf - 1, g); ctbuf[m] = 0; fclose(g);
        for (char *q = ctbuf; *q; q++) if (*q == '\n' || *q == '\r' || *q == '\t') *q = ' ';
        ctp = ctbuf; }
    for (const char *p = ctp; *p; ) { if (*p == ' ') { p++; continue; } crow[ncipher] = p[0] - '0'; ccol[ncipher] = p[1] - '0'; ncipher++; p += 2; }
    long tr_every = getenv("TRACE") ? atol(getenv("TRACE")) : 0, tr_max = getenv("TRACE_MAX") ? atol(getenv("TRACE_MAX")) : iters;
    for (int rr = 0; rr < restarts; rr++) {
        int rinv[10], cinv[10];
        for (int i = 0; i < 10; i++) rinv[i] = cinv[i] = i;
        for (int i = 9; i > 0; i--) { int j = xr() % (i + 1), t = rinv[i]; rinv[i] = rinv[j]; rinv[j] = t; j = xr() % (i + 1); t = cinv[i]; cinv[i] = cinv[j]; cinv[j] = t; }
        double cur = score(rinv, cinv), best = cur; int br[10], bc[10]; memcpy(br, rinv, sizeof br); memcpy(bc, cinv, sizeof bc);
        double lf = log(T1 / T0);
        for (long it = 0; it < iters; it++) {
            double T = T0 * exp(lf * it / iters);
            int *a = (xr() & 1) ? rinv : cinv;
            if (tr_every && it % tr_every == 0 && it <= tr_max) {   /* trace on stderr: restart it T cur best curkeys */
                char r2[11], c2[11];
                for (int d = 0; d < 10; d++) { r2[rinv[d]] = '0' + d; c2[cinv[d]] = '0' + d; }
                r2[10] = c2[10] = 0;
                fprintf(stderr, "%d %ld %.4f %.3f %.3f %s %s\n", rr, it, T, cur, best, r2, c2);
            }
            int i = xr() % 10, j = xr() % 10; if (i == j) continue;
            int t = a[i]; a[i] = a[j]; a[j] = t;
            double s = score(rinv, cinv);
            if (s >= cur || ur() < exp((s - cur) / T)) {
                cur = s;
                if (s > best) { best = s; memcpy(br, rinv, sizeof br); memcpy(bc, cinv, sizeof bc); }
            } else { t = a[i]; a[i] = a[j]; a[j] = t; }
        }
        /* key = cipher digit written for base row/col labels 1..9,0 (base index 0..9) */
        char rk[11], ck[11];
        for (int d = 0; d < 10; d++) { rk[br[d]] = '0' + d; ck[bc[d]] = '0' + d; }
        rk[10] = ck[10] = 0;
        printf("%.3f %s %s\n", best, rk, ck); fflush(stdout);
    }
    return 0;
}
