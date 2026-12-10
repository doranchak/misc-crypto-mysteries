/* Harder variant: the 100 cells of the Syllabary square are known, but not where they sit
 * (e.g. a keyword-mixed square).  Each distinct cipher number is assigned its own cell
 * (injective, 100 cells), so the row/column structure is NOT used.  Simulated annealing; moves
 * = swap the cells of two numbers, or move a number to an unused cell.  Same score as sa.c.
 *
 * build: cc -O3 -o sa_free sa_free.c -lm
 * run:   ./sa_free NGRAMFILE N RESTARTS ITERS SEED T0 T1 DIGITPEN LENPEN
 * prints: score  then 100 entries "number=cell" for the used numbers
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>

static const char *ROWS[10] = {
    "A 1 AL AN AND AR ARE AS AT ATE", "ATI B 2 BE C 3 CA CE CO COM", "D 4 DA DE E 5 EA ED EN ENT",
    "ER ERE ERS ES EST F 6 G 7 H", "8 HAS HE I 9 IN ING ION IS IT", "IVE J 0 K L LA LE M ME N",
    "ND NE NT O OF ON OR OU P Q", "R RA RE RED RES RI RO S SE SH", "ST STO T TE TED TER TH THE THI THR",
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
static char cell[100][4];
static int isdig[100];
static int n, tok[400], nsym, symnum[100];
static unsigned char *ng; static int N;
static double DPEN, LPEN;
static unsigned long long rs = 88172645463325252ULL;
static inline unsigned long long xr(void) { rs ^= rs << 13; rs ^= rs >> 7; rs ^= rs << 17; return rs; }
static inline double ur(void) { return (xr() >> 11) * (1.0 / 9007199254740992.0); }

static double score(const int *asg) {
    static int buf[2000]; int L = 0, nd = 0;
    for (int k = 0; k < n; k++) { int c = asg[tok[k]]; if (isdig[c]) { nd++; continue; } for (const char *p = cell[c]; *p; p++) buf[L++] = *p - 'A'; }
    long s = 0; int w = 0;
    for (int i = 0; i + N <= L; i++) { int idx = 0; for (int j = 0; j < N; j++) idx = idx * 26 + buf[i + j]; s += ng[idx]; w++; }
    return (double)s / w - DPEN * nd / n - LPEN * (double)L / (n - nd);
}

int main(int argc, char **argv) {
    N = atoi(argv[2]); int restarts = atoi(argv[3]); long iters = atol(argv[4]); rs ^= (unsigned long long)atoll(argv[5]) * 2654435761ULL;
    double T0 = atof(argv[6]), T1 = atof(argv[7]); DPEN = atof(argv[8]); LPEN = atof(argv[9]);
    long sz = 1; for (int i = 0; i < N; i++) sz *= 26;
    ng = malloc(sz); FILE *f = fopen(argv[1], "rb"); if (fread(ng, 1, sz, f) != (size_t)sz) return 1; fclose(f);
    int k = 0;
    for (int r = 0; r < 10; r++) { char tmp[64]; strcpy(tmp, ROWS[r]); for (char *t = strtok(tmp, " "); t; t = strtok(NULL, " ")) { strcpy(cell[k], t); isdig[k] = t[0] >= '0' && t[0] <= '9'; k++; } }
    int map[100]; for (int i = 0; i < 100; i++) map[i] = -1;
    for (const char *p = CT; *p;) { if (*p == ' ') { p++; continue; } int v = (p[0] - '0') * 10 + (p[1] - '0'); if (map[v] < 0) { map[v] = nsym; symnum[nsym++] = v; } tok[n++] = map[v]; p += 2; }
    for (int rr = 0; rr < restarts; rr++) {
        int perm[100]; for (int i = 0; i < 100; i++) perm[i] = i;
        for (int i = 99; i > 0; i--) { int j = xr() % (i + 1), t = perm[i]; perm[i] = perm[j]; perm[j] = t; }
        /* asg = perm[0..nsym-1]; perm[nsym..99] = unused cells */
        double cur = score(perm), best = cur; int bp[100]; memcpy(bp, perm, sizeof bp);
        double lf = log(T1 / T0);
        for (long it = 0; it < iters; it++) {
            double T = T0 * exp(lf * it / iters);
            int i = xr() % nsym, j = xr() % 100; if (i == j) continue;
            int t = perm[i]; perm[i] = perm[j]; perm[j] = t;
            double s = score(perm);
            if (s >= cur || ur() < exp((s - cur) / T)) { cur = s; if (s > best) { best = s; memcpy(bp, perm, sizeof bp); } }
            else { t = perm[i]; perm[i] = perm[j]; perm[j] = t; }
        }
        printf("%.3f", best);
        for (int i = 0; i < nsym; i++) printf(" %02d=%s", symnum[i], cell[bp[i]]);
        printf("\n"); fflush(stdout);
    }
    return 0;
}
