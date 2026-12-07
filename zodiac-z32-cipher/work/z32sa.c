// z32sa.c - key search for very short homophonic ciphers (built for Zodiac's Z32).
//
// Score of a plaintext p (length n):
//   ng   = mean AZdecrypt 5-gram byte over the n-4 windows (English ~140-150, junk ~50)
//   ws   = best word segmentation log-prob / n. With dict2.txt + bigram.idx this is a
//          beam Viterbi over a word-bigram model (interpolated with unigrams); with a
//          plain dict.txt it is a unigram model. Unknown characters cost UNK each.
//   total = ng + W * ws
//
// Modes (argv[1]):
//   sa    : simulated annealing over the key. stdin: line 1 = symbol ids of the cipher,
//           line 2 = one allowed-letter string per symbol id ('*' = A-Z).
//           args: ng5.bin dict W iters restarts seed topk [t0 t1 distinct]
//           distinct=1: different classes must take different letters (swap moves)
//   exh   : exhaustive enumeration of every key allowed (same stdin), keep topk.
//           args: ng5.bin dict W topk [distinct]
//   score : stdin = plaintext lines; prints total ng ws segmentation.
//   perm  : known letters + wildcard classes, many reading orders (see code). args: W topk
//   best  : stdin = blocks "K\n" + K plaintext lines; prints the best total of each block.
// Output lines: total ng ws plaintext segmented-plaintext
#include <fcntl.h>
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/mman.h>
#include <sys/stat.h>
#include <unistd.h>

#define MAXN 128
#define MAXS 128
#define BEAM 6
static unsigned char *NG;
typedef struct { int ch[26]; int wid; float lp, lpb; } Node;
static Node *T; static int nT = 0, capT = 0;
static double UNK = -12.0, W = 10.0;
static int BIG = 0; static const uint32_t *BOFF, *BW2; static const float *BLP; static uint32_t NW;
static float *ULP, *UBK; static char **WORDS;

static int newnode(void) {
    if (nT == capT) { capT = capT ? capT * 2 : 1 << 16; T = realloc(T, sizeof(Node) * capT); }
    memset(&T[nT], 0, sizeof(Node)); T[nT].wid = -1; T[nT].lp = -1e30f; return nT++;
}
static void load(const char *ngf, const char *df) {
    FILE *f = fopen(ngf, "rb"); if (!f) { perror(ngf); exit(1); }
    NG = malloc(11881376); if (fread(NG, 1, 11881376, f) != 11881376) { fprintf(stderr, "short ng\n"); exit(1); } fclose(f);
    newnode();
    BIG = strstr(df, "dict2") != NULL;
    f = fopen(df, "r"); if (!f) { perror(df); exit(1); }
    char line[256], w[64]; float lp, lpb; int id = 0, cap = 1 << 17;
    ULP = malloc(cap * sizeof(float)); UBK = malloc(cap * sizeof(float)); WORDS = malloc(cap * sizeof(char *));
    while (fgets(line, sizeof line, f)) {
        int k = sscanf(line, "%63s %f %f", w, &lp, &lpb); if (k < 2) continue; if (k < 3) lpb = lp;
        int nd = 0;
        for (char *c = w; *c; c++) { int q = *c - 'A'; if (q < 0 || q > 25) { nd = -1; break; }
            if (!T[nd].ch[q]) { int x = newnode(); T[nd].ch[q] = x; } nd = T[nd].ch[q]; }
        if (nd > 0) { T[nd].wid = id; T[nd].lp = lp; T[nd].lpb = lpb; }
        ULP[id] = lp; UBK[id] = lpb; WORDS[id] = strdup(w); id++;
    }
    fclose(f);
    if (BIG) {
        char bp[1024]; strcpy(bp, df); char *sl = strrchr(bp, '/'); strcpy(sl ? sl + 1 : bp, "bigram.idx");
        int fd = open(bp, O_RDONLY); if (fd < 0) { perror(bp); exit(1); }
        struct stat st; fstat(fd, &st);
        const uint32_t *m = mmap(NULL, st.st_size, PROT_READ, MAP_SHARED, fd, 0);
        NW = m[0]; BOFF = m + 1; uint32_t nb = BOFF[NW]; BW2 = BOFF + NW + 1; BLP = (const float *)(BW2 + nb);
    }
}
static inline double bigram(int a, int b) {  // ln P(b | a), a < 0 = no context
    if (a < 0) return ULP[b];
    uint32_t lo = BOFF[a], hi = BOFF[a + 1];
    while (lo < hi) { uint32_t mid = (lo + hi) >> 1; if (BW2[mid] < (uint32_t)b) lo = mid + 1; else hi = mid; }
    if (lo < BOFF[a + 1] && BW2[lo] == (uint32_t)b) return BLP[lo];
    return UBK[b];
}
static double ngmean(const int *p, int n) {
    if (n < 5) return 0; long s = 0;
    for (int i = 0; i + 5 <= n; i++) s += NG[(((p[i] * 26 + p[i + 1]) * 26 + p[i + 2]) * 26 + p[i + 3]) * 26 + p[i + 4]];
    return (double)s / (n - 4);
}
typedef struct { double sc; int w, bpos, bk; } St;
static St BM[MAXN + 1][BEAM]; static int NB[MAXN + 1];
static inline void push(int pos, double sc, int w, int bpos, int bk) {
    St *b = BM[pos]; int n = NB[pos];
    for (int i = 0; i < n; i++) if (b[i].w == w) { if (sc <= b[i].sc) return; b[i].sc = sc; b[i].bpos = bpos; b[i].bk = bk; goto fix; }
    if (n < BEAM) { b[n].sc = sc; b[n].w = w; b[n].bpos = bpos; b[n].bk = bk; NB[pos] = ++n; }
    else { int wi = 0; for (int i = 1; i < n; i++) if (b[i].sc < b[wi].sc) wi = i; if (sc <= b[wi].sc) return;
        b[wi].sc = sc; b[wi].w = w; b[wi].bpos = bpos; b[wi].bk = bk; }
fix:;
}
static double wseg_full(const int *p, int n) {  // fills BM/NB
    for (int i = 0; i <= n; i++) NB[i] = 0;
    BM[0][0].sc = 0; BM[0][0].w = -2; NB[0] = 1;
    for (int s = 0; s < n; s++) {
        for (int k = 0; k < NB[s]; k++) {
            St cur = BM[s][k];
            push(s + 1, cur.sc + UNK, -1, s, k);
            int nd = 0;
            for (int e = s; e < n; e++) { nd = T[nd].ch[p[e]]; if (!nd) break;
                if (T[nd].wid >= 0) { double lp = BIG ? bigram(cur.w, T[nd].wid) : T[nd].lp; push(e + 1, cur.sc + lp, T[nd].wid, s, k); } }
            if (!BIG) break;  // unigram: one state per position is exact
        }
        if (!BIG && NB[s + 1] > 1) { int bi = 0; for (int i = 1; i < NB[s + 1]; i++) if (BM[s + 1][i].sc > BM[s + 1][bi].sc) bi = i; BM[s + 1][0] = BM[s + 1][bi]; NB[s + 1] = 1; }
    }
    double b = -1e18; for (int k = 0; k < NB[n]; k++) if (BM[n][k].sc > b) b = BM[n][k].sc;
    return b;
}
static double wseg(const int *p, int n) { return wseg_full(p, n) / n; }
static double total(const int *p, int n, double *ng, double *ws) {
    double a = ngmean(p, n), b = wseg(p, n);
    if (ng) *ng = a; if (ws) *ws = b; return a + W * b;
}
static void segstr(const int *p, int n, char *out) {
    wseg_full(p, n);
    int k = 0; for (int i = 1; i < NB[n]; i++) if (BM[n][i].sc > BM[n][k].sc) k = i;
    int cut[MAXN + 1], unk[MAXN + 1], m = 0, pos = n;
    while (pos > 0) { St st = BM[pos][k]; cut[m] = st.bpos; unk[m++] = (st.w == -1); pos = st.bpos; k = st.bk; }
    char *o = out; int prevunk = 0;
    for (int q = m - 1; q >= 0; q--) {
        int s = cut[q], e = (q == 0) ? n : cut[q - 1];
        if (o != out && !(unk[q] && prevunk)) *o++ = ' ';
        for (int j = s; j < e; j++) *o++ = unk[q] ? ('a' + p[j]) : ('A' + p[j]);
        prevunk = unk[q];
    }
    *o = 0;
}

// ---------- top-k store ----------
typedef struct { double t, ng, ws; char s[MAXN + 1]; } Cand;
static Cand *TOP; static int ntop = 0, topk = 20;
static void offer(const int *p, int n, double t, double ng, double ws) {
    char s[MAXN + 1]; for (int i = 0; i < n; i++) s[i] = 'A' + p[i]; s[n] = 0;
    for (int i = 0; i < ntop; i++) if (!strcmp(TOP[i].s, s)) return;
    if (ntop == topk && t <= TOP[ntop - 1].t) return;
    int i = (ntop < topk) ? ntop++ : ntop - 1;
    while (i > 0 && TOP[i - 1].t < t) { TOP[i] = TOP[i - 1]; i--; }
    TOP[i].t = t; TOP[i].ng = ng; TOP[i].ws = ws; strcpy(TOP[i].s, s);
}
static void dump(void) {
    char seg[3 * MAXN]; int p[MAXN];
    for (int i = 0; i < ntop; i++) { int n = strlen(TOP[i].s); for (int j = 0; j < n; j++) p[j] = TOP[i].s[j] - 'A';
        segstr(p, n, seg); printf("%.3f %.3f %.4f %s %s\n", TOP[i].t, TOP[i].ng, TOP[i].ws, TOP[i].s, seg); }
}

// ---------- cipher + constraints ----------
static int N, S, seq[MAXN], nal[MAXS], al[MAXS][26];
static uint64_t rs = 88172645463325252ULL;
static inline uint64_t rnd(void) { rs ^= rs << 13; rs ^= rs >> 7; rs ^= rs << 17; return rs; }
static inline double urand(void) { return (rnd() >> 11) * (1.0 / 9007199254740992.0); }
static void readjob(void) {
    char line[8192]; N = 0; S = 0;
    if (!fgets(line, sizeof line, stdin)) exit(1);
    for (char *t = strtok(line, " \t\n"); t; t = strtok(NULL, " \t\n")) { seq[N++] = atoi(t); if (seq[N - 1] + 1 > S) S = seq[N - 1] + 1; }
    if (!fgets(line, sizeof line, stdin)) exit(1);
    int s = 0;
    for (char *t = strtok(line, " \t\n"); t && s < S; t = strtok(NULL, " \t\n"), s++) {
        nal[s] = 0;
        if (!strcmp(t, "*")) { for (int k = 0; k < 26; k++) al[s][nal[s]++] = k; }
        else for (char *c = t; *c; c++) al[s][nal[s]++] = *c - 'A';
    }
    for (; s < S; s++) { nal[s] = 26; for (int k = 0; k < 26; k++) al[s][k] = k; }
}
static void decode(const int *key, int *p) { for (int i = 0; i < N; i++) p[i] = key[seq[i]]; }
static int distinct = 0;
static int okl(int s, int l) { for (int a = 0; a < nal[s]; a++) if (al[s][a] == l) return 1; return 0; }

int main(int argc, char **argv) {
    if (argc < 5) { fprintf(stderr, "usage: z32sa sa|exh|score|best ng5.bin dict.txt W ...\n"); return 1; }
    load(argv[2], argv[3]); W = atof(argv[4]);
    const char *mode = argv[1];
    if (!strcmp(mode, "score")) {
        char line[1024]; int p[MAXN]; char seg[3 * MAXN];
        while (fgets(line, sizeof line, stdin)) { int n = 0;
            for (char *c = line; *c && n < MAXN; c++) if (*c >= 'A' && *c <= 'Z') p[n++] = *c - 'A';
            if (!n) continue; double ng, ws, t = total(p, n, &ng, &ws); segstr(p, n, seg);
            printf("%.3f %.3f %.4f ", t, ng, ws); for (int i = 0; i < n; i++) putchar('A' + p[i]); printf(" %s\n", seg); }
        return 0;
    }
    if (!strcmp(mode, "best")) {
        char line[1024]; int p[MAXN];
        while (fgets(line, sizeof line, stdin)) { int K = atoi(line); double bt = -1e18; char bs[MAXN + 1] = "";
            for (int k = 0; k < K; k++) { if (!fgets(line, sizeof line, stdin)) break; int n = 0;
                for (char *c = line; *c && n < MAXN; c++) if (*c >= 'A' && *c <= 'Z') p[n++] = *c - 'A';
                double t = total(p, n, NULL, NULL); if (t > bt) { bt = t; for (int i = 0; i < n; i++) bs[i] = 'A' + p[i]; bs[n] = 0; } }
            printf("%.3f %s\n", bt, bs); }
        return 0;
    }
    if (!strcmp(mode, "multi")) {
        // each stdin line: tag then N tokens (letter = fixed, number = wildcard class).
        // Wildcards optimised by coordinate ascent; prints "tag total plaintext seg".
        char line[8192]; int tok[MAXN], p[MAXN], wl[10]; char seg[3 * MAXN], tag[256];
        while (fgets(line, sizeof line, stdin)) {
            int n = 0, nwc = 0; char *t = strtok(line, " \t\n"); if (!t) continue; strncpy(tag, t, 255); tag[255] = 0;
            for (t = strtok(NULL, " \t\n"); t && n < MAXN; t = strtok(NULL, " \t\n")) {
                if (*t >= 'A' && *t <= 'Z') tok[n++] = *t - 'A'; else { int c = atoi(t); tok[n++] = -1 - c; if (c + 1 > nwc) nwc = c + 1; } }
            for (int c = 0; c < nwc; c++) wl[c] = 4;
            for (int pass = 0; pass < (nwc ? 2 : 0); pass++) for (int c = 0; c < nwc; c++) { int bl = wl[c]; double bt = -1e18;
                for (int a = 0; a < 26; a++) { wl[c] = a; for (int k = 0; k < n; k++) p[k] = tok[k] >= 0 ? tok[k] : wl[-1 - tok[k]];
                    double tt = total(p, n, NULL, NULL); if (tt > bt) { bt = tt; bl = a; } }
                wl[c] = bl; }
            for (int k = 0; k < n; k++) p[k] = tok[k] >= 0 ? tok[k] : wl[-1 - tok[k]];
            double ng, ws, tt = total(p, n, &ng, &ws); segstr(p, n, seg);
            printf("%s %.3f ", tag, tt); for (int k = 0; k < n; k++) putchar('A' + p[k]); printf(" %s\n", seg);
        }
        return 0;
    }
    if (!strcmp(mode, "perm")) {
        // stdin line 1: N tokens, each a letter A-Z (fixed) or a wildcard class number 0-9.
        // following lines: permutations (N ints): plaintext[k] = token[perm[k]].
        // Wildcards are optimised by coordinate ascent. Prints "#max <best>" then topk.
        topk = argc > 5 ? atoi(argv[5]) : 10; TOP = calloc(topk, sizeof(Cand));
        char line[8192]; int tok[MAXN], n = 0, nwc = 0;
        if (!fgets(line, sizeof line, stdin)) return 1;
        for (char *t = strtok(line, " \t\n"); t; t = strtok(NULL, " \t\n")) {
            if (*t >= 'A' && *t <= 'Z') tok[n++] = *t - 'A'; else { int c = atoi(t); tok[n++] = -1 - c; if (c + 1 > nwc) nwc = c + 1; } }
        int perm[MAXN], p[MAXN], wl[10]; long np = 0; double gmax = -1e18;
        while (fgets(line, sizeof line, stdin)) {
            int m = 0; for (char *t = strtok(line, " \t\n"); t && m < n; t = strtok(NULL, " \t\n")) perm[m++] = atoi(t);
            if (m != n) continue; np++;
            for (int c = 0; c < nwc; c++) wl[c] = 4;
            double best = -1e18;
            for (int pass = 0; pass < 2; pass++) for (int c = 0; c < nwc; c++) { int bl = wl[c];
                for (int a = 0; a < 26; a++) { wl[c] = a;
                    for (int k = 0; k < n; k++) { int v = tok[perm[k]]; p[k] = v >= 0 ? v : wl[-1 - v]; }
                    double t = total(p, n, NULL, NULL); if (t > best) { best = t; bl = a; } }
                wl[c] = bl; }
            if (!nwc) { for (int k = 0; k < n; k++) p[k] = tok[perm[k]]; best = total(p, n, NULL, NULL); }
            for (int k = 0; k < n; k++) { int v = tok[perm[k]]; p[k] = v >= 0 ? v : wl[-1 - v]; }
            double ng, ws, t = total(p, n, &ng, &ws); offer(p, n, t, ng, ws); if (t > gmax) gmax = t;
        }
        printf("#max %.3f %ld\n", gmax, np); dump(); return 0;
    }
    readjob();
    if (!strcmp(mode, "exh")) {
        topk = argc > 5 ? atoi(argv[5]) : 20; TOP = calloc(topk, sizeof(Cand)); distinct = argc > 6 ? atoi(argv[6]) : 0;
        int key[MAXS], idx[MAXS] = {0}, p[MAXN];
        for (int s = 0; s < S; s++) key[s] = al[s][0];
        long long count = 0;
        for (;;) {
            int dup = 0; if (distinct) { int used[26] = {0}; for (int s2 = 0; s2 < S; s2++) { if (used[key[s2]]) dup = 1; used[key[s2]] = 1; } }
            if (!dup) { decode(key, p); double ng, ws, t = total(p, N, &ng, &ws); offer(p, N, t, ng, ws); count++; }
            int s = 0; while (s < S) { idx[s]++; if (idx[s] < nal[s]) { key[s] = al[s][idx[s]]; break; } idx[s] = 0; key[s] = al[s][0]; s++; }
            if (s == S) break;
        }
        fprintf(stderr, "enumerated %lld keys\n", count); dump(); return 0;
    }
    if (!strcmp(mode, "sa")) {
        long iters = atol(argv[5]); int restarts = atoi(argv[6]); rs ^= (uint64_t)atol(argv[7]) * 0x9E3779B97F4A7C15ULL; rnd();
        topk = atoi(argv[8]); TOP = calloc(topk, sizeof(Cand));
        double t0 = argc > 9 ? atof(argv[9]) : 12.0, t1 = argc > 10 ? atof(argv[10]) : 0.3;
        distinct = argc > 11 ? atoi(argv[11]) : 0;
        int free_s[MAXS], nf = 0; for (int s = 0; s < S; s++) if (nal[s] > 1) free_s[nf++] = s;
        int key[MAXS], bkey[MAXS], p[MAXN];
        for (int r = 0; r < restarts; r++) {
            if (distinct) { int used[26] = {0};
                for (int s = 0; s < S; s++) if (nal[s] == 1) used[al[s][0]] = 1;
                for (int s = 0; s < S; s++) { if (nal[s] == 1) { key[s] = al[s][0]; continue; }
                    int tries = 0, l; do { l = al[s][rnd() % nal[s]]; } while (used[l] && ++tries < 500); key[s] = l; used[l] = 1; } }
            else for (int s = 0; s < S; s++) key[s] = al[s][rnd() % nal[s]];
            decode(key, p); double ng, ws, cur = total(p, N, &ng, &ws), best = cur; memcpy(bkey, key, sizeof key);
            if (!nf) { offer(p, N, cur, ng, ws); continue; }
            for (long it = 0; it < iters; it++) {
                double T = t0 * pow(t1 / t0, (double)it / iters);
                int s = free_s[rnd() % nf], old = key[s], nw = al[s][rnd() % nal[s]];
                if (nw == old) continue;
                int tt2 = -1;
                if (distinct) { for (int u = 0; u < S; u++) if (u != s && key[u] == nw) { tt2 = u; break; }
                    if (tt2 >= 0 && !okl(tt2, old)) continue; if (tt2 >= 0) key[tt2] = old; }
                key[s] = nw; decode(key, p); double t = total(p, N, &ng, &ws);
                if (t >= cur || urand() < exp((t - cur) / T)) { cur = t; if (cur > best) { best = cur; memcpy(bkey, key, sizeof key); } }
                else { key[s] = old; if (tt2 >= 0) key[tt2] = nw; }
            }
            // greedy polish of the best key
            memcpy(key, bkey, sizeof key);
            for (int pass = 0, imp = 1; imp && pass < 20; pass++) { imp = 0;
                for (int f = 0; f < nf; f++) { int s = free_s[f];
                    for (int a = 0; a < nal[s]; a++) { int old = key[s], nw = al[s][a]; if (nw == old) continue; int u2 = -1;
                        if (distinct) { for (int u = 0; u < S; u++) if (u != s && key[u] == nw) { u2 = u; break; }
                            if (u2 >= 0 && !okl(u2, old)) continue; if (u2 >= 0) key[u2] = old; }
                        key[s] = nw; decode(key, p); double t = total(p, N, NULL, NULL);
                        if (t > best + 1e-9) { best = t; imp = 1; } else { key[s] = old; if (u2 >= 0) key[u2] = nw; } } } }
            decode(key, p); double tt = total(p, N, &ng, &ws); offer(p, N, tt, ng, ws);
        }
        dump(); return 0;
    }
    fprintf(stderr, "unknown mode\n"); return 1;
}
