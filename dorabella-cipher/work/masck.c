// Simulated-annealing solver for short simple-substitution ciphers.
// Score = mean AZdecrypt-style 5-gram byte score of the decryption
// (optionally x (H/4.17)^w letter-entropy factor for non-injective keys).
//
// usage: masc -lm table26^5.bin -in cases.tsv -out results.tsv
//             [-restarts 60] [-iters 30000] [-t0 2.0] [-t1 0.05] [-inj 1]
//             [-ent 0.75] [-seed 1]
// cases.tsv : id<TAB>ciphertext (each distinct byte = one symbol)
// results   : id<TAB>score<TAB>plaintext<TAB>key(symbol=letter list)
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <stdint.h>

static unsigned char *T; static int K = 26; static long TS = 11881376;
static int N, NS;              // length, number of distinct symbols
static int ct[512];            // ciphertext as symbol ids
static char symch[256];        // symbol id -> original char

static uint64_t rs = 88172645463325252ULL;
static inline uint64_t xr(void){ rs ^= rs << 13; rs ^= rs >> 7; rs ^= rs << 17; return rs; }
static inline double ur(void){ return (xr() >> 11) * (1.0 / 9007199254740992.0); }

static const char *ALPH = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789abcdefghijklmnopqrstuvwxyz";
static double entw = 0.0;
static int inj = 1;

static double score(const int *key){
    int p[512];
    for (int i = 0; i < N; i++) p[i] = key[ct[i]];
    long s = 0;
    for (int i = 0; i + 4 < N; i++)
        s += T[(((p[i]*K + p[i+1])*K + p[i+2])*K + p[i+3])*K + p[i+4]];
    double sc = (double)s / (N - 4);
    if (entw > 0) {
        int c[64] = {0};
        for (int i = 0; i < N; i++) c[p[i]]++;
        double h = 0;
        for (int k = 0; k < K; k++) if (c[k]) { double q = (double)c[k] / N; h -= q * log2(q); }
        sc *= pow(h / 4.17, entw);
    }
    return sc;
}

int main(int argc, char **argv){
    const char *lmf = 0, *inf = 0, *outf = 0;
    int R = 60, I = 30000; double t0 = 2.0, t1 = 0.05; unsigned seed = 1;
    for (int i = 1; i < argc; i++) {
        if (!strcmp(argv[i], "-lm")) lmf = argv[++i];
        else if (!strcmp(argv[i], "-in")) inf = argv[++i];
        else if (!strcmp(argv[i], "-out")) outf = argv[++i];
        else if (!strcmp(argv[i], "-restarts")) R = atoi(argv[++i]);
        else if (!strcmp(argv[i], "-iters")) I = atoi(argv[++i]);
        else if (!strcmp(argv[i], "-t0")) t0 = atof(argv[++i]);
        else if (!strcmp(argv[i], "-t1")) t1 = atof(argv[++i]);
        else if (!strcmp(argv[i], "-inj")) inj = atoi(argv[++i]);
        else if (!strcmp(argv[i], "-ent")) entw = atof(argv[++i]);
        else if (!strcmp(argv[i], "-K")) { K = atoi(argv[++i]); TS = (long)K*K*K*K*K; }
        else if (!strcmp(argv[i], "-seed")) seed = (unsigned)atoi(argv[++i]);
    }
    rs ^= (uint64_t)seed * 0x9E3779B97F4A7C15ULL; for (int i = 0; i < 20; i++) xr();
    FILE *f = fopen(lmf, "rb"); if (!f) { perror(lmf); return 1; }
    T = malloc(TS); if ((long)fread(T, 1, TS, f) != TS) { fprintf(stderr, "short lm\n"); return 1; } fclose(f);
    FILE *in = fopen(inf, "r"), *out = fopen(outf, "w");
    if (!in || !out) { perror("io"); return 1; }
    char line[4096];
    while (fgets(line, sizeof line, in)) {
        char *tab = strchr(line, '\t'); if (!tab) continue; *tab = 0;
        char *txt = tab + 1; txt[strcspn(txt, "\r\n")] = 0;
        int map[256]; for (int i = 0; i < 256; i++) map[i] = -1;
        NS = 0; N = 0;
        for (char *q = txt; *q; q++) {
            unsigned char c = (unsigned char)*q;
            if (map[c] < 0) { map[c] = NS; symch[NS] = c; NS++; }
            ct[N++] = map[c];
        }
        if (inj && NS > K) { fprintf(stderr, "too many symbols for injective\n"); continue; }
        int best[256]; double bestsc = -1e9;
        for (int r = 0; r < R; r++) {
            int key[256], owner[64];
            for (int k = 0; k < K; k++) owner[k] = -1;
            if (inj) {
                int perm[64]; for (int k = 0; k < K; k++) perm[k] = k;
                for (int k = K - 1; k > 0; k--) { int j = xr() % (k + 1); int t = perm[k]; perm[k] = perm[j]; perm[j] = t; }
                for (int s = 0; s < NS; s++) { key[s] = perm[s]; owner[perm[s]] = s; }
            } else for (int s = 0; s < NS; s++) key[s] = xr() % K;
            double cur = score(key), rb = cur; int rbk[256]; memcpy(rbk, key, sizeof(int) * NS);
            for (int it = 0; it < I; it++) {
                double T_ = t0 * pow(t1 / t0, (double)it / I);
                int s = xr() % NS, l = xr() % K; if (l == key[s]) continue;
                int old = key[s], t = inj ? owner[l] : -1;
                key[s] = l; if (t >= 0) key[t] = old;
                double ns = score(key);
                if (ns >= cur || ur() < exp((ns - cur) / T_)) {
                    cur = ns;
                    if (inj) { owner[l] = s; owner[old] = t; }
                    if (cur > rb) { rb = cur; memcpy(rbk, key, sizeof(int) * NS); }
                } else { key[s] = old; if (t >= 0) key[t] = l; }
            }
            if (rb > bestsc) { bestsc = rb; memcpy(best, rbk, sizeof(int) * NS); }
        }
        fprintf(out, "%s\t%.4f\t", line, bestsc);
        for (int i = 0; i < N; i++) fputc(ALPH[best[ct[i]]], out);
        fputc('\t', out);
        for (int s = 0; s < NS; s++) fprintf(out, "%c=%c%s", symch[s], ALPH[best[s]], s + 1 < NS ? "," : "");
        fputc('\n', out); fflush(out);
    }
    fclose(out);
    return 0;
}
