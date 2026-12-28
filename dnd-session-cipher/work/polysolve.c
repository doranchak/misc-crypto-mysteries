// Polyphonic (many-to-one) substitution solver with word breaks.
// State: one plaintext letter per cipher position, constrained so that each plaintext
// letter is used under only ONE cipher letter (encryption plain->cipher is a function).
// Score: AZdecrypt 5-gram table with spaces (27^5 bytes, alphabet A-Z + space).
// usage: polysolve <g5s.bin> <cipherfile> [restarts=20] [iters=2000000] [seed=1] [truthfile] [entw=0]
// cipherfile: one line, lowercase letters and single spaces (punctuation already removed).
// Prints per restart: score, accuracy (if truth), key (cipher letter -> set of plain letters), plaintext.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <math.h>

#define A 27
static unsigned char *G;
static int N;            // padded length (with leading/trailing space)
static int cs[512];      // cipher symbol per padded position (-1 = space)
static int pl[512];      // plaintext per padded position (26 = space)
static int truth[512]; static int have_truth = 0;
static int nletters = 0;

typedef struct { uint64_t s; } Rng;
static inline uint64_t rnd(Rng *r) { r->s ^= r->s >> 12; r->s ^= r->s << 25; r->s ^= r->s >> 27; return r->s * 2685821657736338717ULL; }
static inline uint32_t rndi(Rng *r, uint32_t n) { return (uint32_t)((rnd(r) >> 32) * (uint64_t)n >> 32); }
static inline double rndu(Rng *r) { return (rnd(r) >> 11) * (1.0 / 9007199254740992.0); }

static double entw = 0.0;
static double score_full(const int *p) {
    long s = 0;
    for (int j = 0; j + 5 <= N; j++) {
        long idx = 0; for (int k = 0; k < 5; k++) idx = idx * A + p[j + k];
        s += G[idx];
    }
    double sc = (double)s;
    if (entw > 0) {
        int f[26] = {0}; for (int j = 0; j < N; j++) if (p[j] < 26) f[p[j]]++;
        double e = 0; for (int a = 0; a < 26; a++) if (f[a]) { double q = (double)f[a] / nletters; e -= q * log2(q); }
        sc *= pow(e / 4.17, entw);
    }
    return sc;
}

int main(int argc, char **argv) {
    if (argc < 3) { fprintf(stderr, "usage\n"); return 1; }
    FILE *f = fopen(argv[1], "rb"); long sz = 14348907; G = malloc(sz);
    if (fread(G, 1, sz, f) != (size_t)sz) { fprintf(stderr, "table\n"); return 1; } fclose(f);
    char buf[2048]; f = fopen(argv[2], "r"); if (!fgets(buf, sizeof buf, f)) return 1; fclose(f);
    int restarts = argc > 3 ? atoi(argv[3]) : 20;
    long iters = argc > 4 ? atol(argv[4]) : 2000000;
    uint64_t seed = argc > 5 ? strtoull(argv[5], 0, 10) : 1;
    char tbuf[2048] = {0};
    if (argc > 6 && strcmp(argv[6], "-") != 0) { FILE *g = fopen(argv[6], "r"); if (g) { if (fgets(tbuf, sizeof tbuf, g)) have_truth = 1; fclose(g); } }
    if (argc > 7) entw = atof(argv[7]);
    N = 0; cs[N++] = -1;
    for (char *c = buf; *c; c++) {
        if (*c >= 'a' && *c <= 'z') { cs[N++] = *c - 'a'; nletters++; }
        else if (*c == ' ' && cs[N - 1] != -1) cs[N++] = -1;
    }
    if (cs[N - 1] != -1) cs[N++] = -1;
    if (have_truth) { int k = 0; truth[k++] = 26; for (char *c = tbuf; *c; c++) { if (*c >= 'a' && *c <= 'z') truth[k++] = *c - 'a'; else if (*c == ' ' && truth[k - 1] != 26) truth[k++] = 26; } }
    int pos[512], np = 0; for (int j = 0; j < N; j++) if (cs[j] >= 0) pos[np++] = j;
    int used[26] = {0}; for (int j = 0; j < N; j++) if (cs[j] >= 0) used[cs[j]] = 1;
    int syms[26], ns = 0; for (int a = 0; a < 26; a++) if (used[a]) syms[ns++] = a;

    for (int r = 0; r < restarts; r++) {
        Rng rng; rng.s = seed * 0x9E3779B97F4A7C15ULL + (uint64_t)(r + 1) * 0xD1B54A32D192ED03ULL; for (int i = 0; i < 20; i++) rnd(&rng);
        int owner[26], cnt[26];
        for (int a = 0; a < 26; a++) { owner[a] = -1; cnt[a] = 0; }
        // init: give each cipher symbol a distinct random plaintext letter
        int perm[26]; for (int a = 0; a < 26; a++) perm[a] = a;
        for (int a = 25; a > 0; a--) { int b = rndi(&rng, a + 1); int t = perm[a]; perm[a] = perm[b]; perm[b] = t; }
        int init[26]; for (int s = 0; s < ns; s++) init[syms[s]] = perm[s];
        for (int j = 0; j < N; j++) { if (cs[j] < 0) pl[j] = 26; else { pl[j] = init[cs[j]]; owner[pl[j]] = cs[j]; cnt[pl[j]]++; } }
        double cur = score_full(pl), best = cur; int bestpl[512]; memcpy(bestpl, pl, sizeof(int) * N);
        double t0 = 60.0, t1 = 0.5;
        int tmp[512];
        for (long it = 0; it < iters; it++) {
            double T = t0 * pow(t1 / t0, (double)it / iters);
            int mt = rndi(&rng, 10);
            memcpy(tmp, pl, sizeof(int) * N);
            int nowner[26]; memcpy(nowner, owner, sizeof owner); int ncnt[26]; memcpy(ncnt, cnt, sizeof cnt);
            if (mt < 6) { // single position change
                int j = pos[rndi(&rng, np)]; int c = cs[j]; int b = rndi(&rng, 26);
                if (b == pl[j]) continue;
                if (nowner[b] != -1 && nowner[b] != c) continue;
                int a = pl[j]; tmp[j] = b; ncnt[a]--; if (!ncnt[a]) nowner[a] = -1; ncnt[b]++; nowner[b] = c;
            } else if (mt < 8) { // rename/merge a letter inside its class
                int j = pos[rndi(&rng, np)]; int c = cs[j]; int a = pl[j]; int b = rndi(&rng, 26);
                if (b == a) continue; if (nowner[b] != -1 && nowner[b] != c) continue;
                for (int k = 0; k < N; k++) if (tmp[k] == a) tmp[k] = b;
                ncnt[b] += ncnt[a]; ncnt[a] = 0; nowner[a] = -1; nowner[b] = c;
            } else { // global swap of two plaintext letters (exchange classes)
                int j = pos[rndi(&rng, np)]; int a = pl[j]; int b = rndi(&rng, 26);
                if (b == a) continue;
                for (int k = 0; k < N; k++) { if (pl[k] == a) tmp[k] = b; else if (pl[k] == b) tmp[k] = a; }
                int oa = nowner[a], ob = nowner[b]; nowner[a] = ob; nowner[b] = oa; int ca = ncnt[a]; ncnt[a] = ncnt[b]; ncnt[b] = ca;
            }
            double ns_ = score_full(tmp);
            if (ns_ >= cur || rndu(&rng) < exp((ns_ - cur) / T)) {
                memcpy(pl, tmp, sizeof(int) * N); memcpy(owner, nowner, sizeof owner); memcpy(cnt, ncnt, sizeof cnt); cur = ns_;
                if (cur > best) { best = cur; memcpy(bestpl, pl, sizeof(int) * N); }
            }
        }
        double acc = -1; if (have_truth) { int ok = 0, tot = 0; for (int j = 0; j < N; j++) if (cs[j] >= 0) { tot++; ok += bestpl[j] == truth[j]; } acc = (double)ok / tot; }
        printf("%.0f\t%.3f\t", best, acc);
        // key: cipher letter -> plaintext letters
        for (int s = 0; s < ns; s++) {
            int seen[26] = {0}; for (int j = 0; j < N; j++) if (cs[j] == syms[s]) seen[bestpl[j]] = 1;
            printf("%c=", 'a' + syms[s]); for (int a = 0; a < 26; a++) if (seen[a]) putchar('a' + a); putchar(' ');
        }
        putchar('\t');
        for (int j = 1; j < N - 1; j++) putchar(bestpl[j] == 26 ? ' ' : 'a' + bestpl[j]);
        putchar('\n'); fflush(stdout);
    }
    return 0;
}
