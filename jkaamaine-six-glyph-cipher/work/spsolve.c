/* Constrained substitution solver for the jkaamaine six-glyph pair cipher.
 * Each cipher symbol (glyph pair) maps to one plaintext letter (one-to-one) or to a word space.
 * Up to MAXSP symbols may be spaces ("four kinds of space"); each space symbol must have ONE
 * consistent context type (vowel/consonant before x vowel/consonant after), and different space
 * symbols should have different types. Score = AZdecrypt spaced 5-gram table (27^5 bytes,
 * alphabet A-Z + space) over " " + text + " ", minus penalties.
 * usage: spsolve CIPHER(letters A..) TABLE restarts iters maxsp typepen seed [yvowel]
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <stdint.h>

static unsigned char *G; static int L, S, cip[512];
static int MAXSP = 4; static double TYPEPEN = 60; static int YV = 0;
static uint64_t rs;
static inline uint64_t rnd(void) { rs ^= rs >> 12; rs ^= rs << 25; rs ^= rs >> 27; return rs * 2685821657736338717ULL; }
static inline int rndi(int n) { return (int)((rnd() >> 33) % (uint64_t)n); }
static inline double rndu(void) { return (rnd() >> 11) * (1.0 / 9007199254740992.0); }
static int isv(int l) { return l == 0 || l == 4 || l == 8 || l == 14 || l == 20 || (YV && l == 24); }

static double score(const int *key, double *pen_out) {
    int t[520]; t[0] = 26; for (int i = 0; i < L; i++) t[i + 1] = key[cip[i]]; t[L + 1] = 26;
    int n = L + 2; long s = 0;
    for (int j = 0; j + 5 <= n; j++) { long idx = 0; for (int k = 0; k < 5; k++) idx = idx * 27 + t[j + k]; s += G[idx]; }
    /* space-type consistency */
    double pen = 0; int mtype[64]; int nsp = 0;
    for (int sy = 0; sy < S; sy++) {
        if (key[sy] != 26) continue; nsp++;
        int c[4] = {0, 0, 0, 0}, tot = 0;
        for (int i = 0; i < L; i++) if (cip[i] == sy) {
            int p = i > 0 ? key[cip[i - 1]] : -1, q = i + 1 < L ? key[cip[i + 1]] : -1;
            if (p < 0 || q < 0 || p == 26 || q == 26) continue;
            c[isv(p) * 2 + isv(q)]++; tot++;
        }
        int mx = 0, mi = 0; for (int k = 0; k < 4; k++) if (c[k] > mx) { mx = c[k]; mi = k; }
        pen += (tot - mx); mtype[sy] = mi;
    }
    for (int a = 0; a < S; a++) if (key[a] == 26) for (int b = a + 1; b < S; b++) if (key[b] == 26 && mtype[a] == mtype[b]) pen += 1;
    if (pen_out) *pen_out = pen;
    return (double)s - TYPEPEN * pen;
}

int main(int argc, char **argv) {
    if (argc < 8) { fprintf(stderr, "usage\n"); return 1; }
    FILE *f = fopen(argv[1], "r"); char buf[1024]; if (!fgets(buf, sizeof buf, f)) return 1; fclose(f);
    L = 0; S = 0; for (char *p = buf; *p; p++) if (*p >= 'A' && *p <= 'Z') { cip[L] = *p - 'A'; if (cip[L] + 1 > S) S = cip[L] + 1; L++; }
    f = fopen(argv[2], "rb"); G = malloc(14348907); if (fread(G, 1, 14348907, f) != 14348907) return 1; fclose(f);
    int R = atoi(argv[3]); long IT = atol(argv[4]); MAXSP = atoi(argv[5]); TYPEPEN = atof(argv[6]); rs = strtoull(argv[7], 0, 10) * 0x9E3779B97F4A7C15ULL + 7; if (argc > 8) YV = atoi(argv[8]);
    for (int i = 0; i < 20; i++) rnd();
    int key[64], best[64], gbest[64]; double gbs = -1e18;
    for (int r = 0; r < R; r++) {
        /* random init: random letters unique, random number of spaces 1..MAXSP */
        int perm[26]; for (int i = 0; i < 26; i++) perm[i] = i; for (int i = 25; i > 0; i--) { int j = rndi(i + 1); int t = perm[i]; perm[i] = perm[j]; perm[j] = t; }
        for (int s = 0; s < S; s++) key[s] = perm[s];
        int nsp = 1 + rndi(MAXSP); for (int k = 0; k < nsp; k++) key[rndi(S)] = 26;
        double cur = score(key, 0), bs = cur; memcpy(best, key, sizeof key);
        double T0 = 120, T1 = 2;
        for (long it = 0; it < IT; it++) {
            double T = T0 * pow(T1 / T0, (double)it / IT);
            int nk[64]; memcpy(nk, key, sizeof key);
            int a = rndi(S), mv = rndi(10);
            if (mv < 5) { int b = rndi(S); if (a == b) continue; int t = nk[a]; nk[a] = nk[b]; nk[b] = t; }
            else if (mv < 8) { /* to unused letter */
                int used[27] = {0}; for (int s = 0; s < S; s++) used[nk[s]] = 1; int l = rndi(26); if (used[l]) continue; nk[a] = l; }
            else { /* toggle space */
                if (nk[a] == 26) { int used[27] = {0}; for (int s = 0; s < S; s++) used[nk[s]] = 1; int l = rndi(26); if (used[l]) continue; nk[a] = l; }
                else { int c = 0; for (int s = 0; s < S; s++) c += nk[s] == 26; if (c >= MAXSP) continue; nk[a] = 26; }
            }
            double ns = score(nk, 0);
            if (ns >= cur || rndu() < exp((ns - cur) / T)) { memcpy(key, nk, sizeof key); cur = ns; if (cur > bs) { bs = cur; memcpy(best, key, sizeof key); } }
        }
        double pen; double sc = score(best, &pen);
        printf("%.0f pen=%.0f ", sc, pen);
        for (int i = 0; i < L; i++) putchar(best[cip[i]] == 26 ? '_' : 'A' + best[cip[i]]);
        printf(" key=");
        for (int s = 0; s < S; s++) putchar(best[s] == 26 ? '_' : 'a' + best[s]);
        printf("\n");
        if (sc > gbs) { gbs = sc; memcpy(gbest, best, sizeof best); }
    }
    return 0;
}
