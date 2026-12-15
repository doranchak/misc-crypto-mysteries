/* monosa.c - simulated-annealing solver for a monoalphabetic substitution of a short A-Z text,
 * scored with an AZdecrypt 5-gram byte table (26^5 bytes, gunzipped).
 * Usage: monosa <5gram.bin> <restarts> <iters> <seed> < texts.txt
 *   texts.txt: one ciphertext per line (A-Z).  Output per line: best_score<TAB>key<TAB>plaintext
 * Score = mean 5-gram byte value over the text (same scale as cipher_tests.py).
 * Build: cc -O3 -o monosa monosa.c
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
static unsigned char *NG;
static unsigned long long rs = 88172645463325252ULL;
static inline unsigned long long xr(void) { rs ^= rs << 13; rs ^= rs >> 7; rs ^= rs << 17; return rs; }
static inline double ur(void) { return (xr() >> 11) * (1.0 / 9007199254740992.0); }
static double score(const int *ct, int n, const int *key) {
    long s = 0; int p[64];
    for (int i = 0; i < n; i++) p[i] = key[ct[i]];
    for (int i = 0; i + 5 <= n; i++) s += NG[(((p[i] * 26 + p[i + 1]) * 26 + p[i + 2]) * 26 + p[i + 3]) * 26 + p[i + 4]];
    return (double)s / (n - 4);
}
int main(int argc, char **argv) {
    if (argc < 5) { fprintf(stderr, "usage\n"); return 1; }
    FILE *f = fopen(argv[1], "rb"); NG = malloc(11881376); if (fread(NG, 1, 11881376, f) != 11881376) { fprintf(stderr, "bad table\n"); return 1; } fclose(f);
    int R = atoi(argv[2]); long IT = atol(argv[3]); rs ^= (unsigned long long)atoll(argv[4]) * 2654435761ULL;
    char line[256];
    while (fgets(line, sizeof line, stdin)) {
        int ct[64], n = 0;
        for (char *c = line; *c && n < 64; c++) if (*c >= 'A' && *c <= 'Z') ct[n++] = *c - 'A';
        if (n < 6) continue;
        double best = -1; int bk[26];
        for (int r = 0; r < R; r++) {
            int key[26]; for (int i = 0; i < 26; i++) key[i] = i;
            for (int i = 25; i > 0; i--) { int j = xr() % (i + 1); int t = key[i]; key[i] = key[j]; key[j] = t; }
            double cur = score(ct, n, key), T0 = 12.0;
            for (long it = 0; it < IT; it++) {
                double T = T0 * (1.0 - (double)it / IT) + 0.02;
                int a = xr() % 26, b = xr() % 26; if (a == b) continue;
                int t = key[a]; key[a] = key[b]; key[b] = t;
                double s = score(ct, n, key);
                if (s >= cur || ur() < exp((s - cur) / T)) { cur = s; if (s > best) { best = s; memcpy(bk, key, sizeof bk); } }
                else { t = key[a]; key[a] = key[b]; key[b] = t; }
            }
        }
        printf("%.2f\t", best); for (int i = 0; i < 26; i++) putchar('A' + bk[i]); putchar('\t');
        for (int i = 0; i < n; i++) putchar('A' + bk[ct[i]]); putchar('\n'); fflush(stdout);
    }
    return 0;
}
