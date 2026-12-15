/* wsolve: homophonic / Spanish-Strip-Cipher solver whose objective is a WORD-SEGMENTATION score.
 *
 *   F(key) = seg(pt)/n + wng * mean5(pt)/100 - whom * homophone_penalty
 *     seg    = Viterbi best sum of log10 P(word) over a unigram dictionary; an out-of-dictionary chunk
 *              of length k costs oov0 + oov1*k (lets names/abbreviations through at a price)
 *     mean5  = mean AZdecrypt 5-gram byte score over the plaintext (guides the search)
 *   SSC constraints: -dec (symbols sharing a tens digit = same table row cannot share a letter),
 *                    -maxh N (at most N symbols per letter). Moves: re-letter one symbol (a same-row
 *                    clash becomes a swap), or swap the letters of two symbols.
 *   -digraph adds letters 26=CH and 27=LL (one symbol -> two plaintext characters).
 *   Metropolis annealing T0 -> T1 (geometric) per restart; -initkeys FILE starts restarts from saved keys.
 *
 * usage: wsolve CIPHER NGRAM5.bin DICT [-iters N] [-r R] [-t T] [-dec] [-maxh H] [-wng w] [-oov0 a] [-oov1 b]
 *               [-T0 t] [-T1 t] [-seed s] [-truth F] [-out F] [-digraph] [-initkeys F] [-pert p] [-fixsym NUM=c]
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <stdint.h>
#include <pthread.h>

#define MAXL 1024
#define MAXS 128
#define MAXP (2 * MAXL)
#define MAXW 24
static int L, S, NA = 26, cip[MAXL], symnum[MAXS], nocc[MAXS], grp[MAXS], fixedl[MAXS];
static unsigned char *G5;
static int (*trie)[26]; static float *tlp; static int ntrie = 1, captrie = 0;
static long iters = 2000000; static int restarts = 18, nthreads = 18, use_dec = 0, maxh = 99, digraph = 0;
static double wng = 0.3, oov0 = -4.0, oov1 = -1.5, T0 = 0.03, T1 = 0.001, whom = 0, pert = 0.0;
static uint64_t seed0 = 1; static int truth[MAXP], tlen = 0;
static int (*ikeys)[MAXS] = NULL; static int nikeys = 0;
/* word-placement proposals: top dictionary words (len 2..14), sampled with weight p^0.5 */
static char *cribword = NULL;
static int NWP = 0; static unsigned char (*wp)[16]; static int *wplen; static double *wpcum; static double pword = 0.1; static int nwtop = 30000;

typedef struct { uint64_t s; } Rng;
static inline uint64_t rnd(Rng *r) { r->s ^= r->s >> 12; r->s ^= r->s << 25; r->s ^= r->s >> 27; return r->s * 2685821657736338717ULL; }
static inline uint32_t rndi(Rng *r, uint32_t n) { return (uint32_t)((rnd(r) >> 32) * (uint64_t)n >> 32); }
static inline double rndu(Rng *r) { return (rnd(r) >> 11) * (1.0 / 9007199254740992.0); }

static void trie_add(const char *w, float lp) {
    int node = 0;
    for (const char *p = w; *p; p++) {
        int c = *p - 'A'; if (c < 0 || c >= 26) return;
        if (!trie[node][c]) {
            if (ntrie == captrie) { captrie *= 2; trie = realloc(trie, sizeof(*trie) * captrie); tlp = realloc(tlp, sizeof(float) * captrie); }
            memset(trie[ntrie], 0, sizeof(*trie)); tlp[ntrie] = -1e9f; trie[node][c] = ntrie++;
        }
        node = trie[node][c];
    }
    if (lp > tlp[node]) tlp[node] = lp;
}
/* expand key to plaintext chars (0..25); returns length */
static int expand(const int *key, unsigned char *pt) {
    int n = 0;
    for (int i = 0; i < L; i++) {
        int l = key[cip[i]];
        if (l < 26) pt[n++] = l;
        else if (l == 26) { pt[n++] = 'C' - 'A'; pt[n++] = 'H' - 'A'; }
        else { pt[n++] = 'L' - 'A'; pt[n++] = 'L' - 'A'; }
    }
    return n;
}
static double seg_score(const unsigned char *pt, int n) {
    double best[MAXP + 1];
    for (int i = 0; i <= n; i++) best[i] = -1e18; best[0] = 0;
    for (int i = 0; i < n; i++) {
        double b = best[i]; if (b < -1e17) continue;
        int node = 0;
        for (int k = 1; k <= MAXW && i + k <= n; k++) {
            if (node >= 0) { node = trie[node][pt[i + k - 1]]; if (!node) node = -1; }
            double s = b + oov0 + oov1 * k;
            if (node > 0 && tlp[node] > -1e8f && b + tlp[node] > s) s = b + tlp[node];
            if (s > best[i + k]) best[i + k] = s;
        }
    }
    return best[n];
}
static double ng_mean(const unsigned char *pt, int n) {
    if (n < 5) return 0; long s = 0;
    for (int j = 0; j + 5 <= n; j++) s += G5[((((long)pt[j] * 26 + pt[j + 1]) * 26 + pt[j + 2]) * 26 + pt[j + 3]) * 26 + pt[j + 4]];
    return (double)s / (n - 4);
}
static double score(const int *key, double *segout) {
    unsigned char pt[MAXP]; int n = expand(key, pt);
    double sg = seg_score(pt, n) / n;
    double f = sg + wng * ng_mean(pt, n) / 100.0;
    if (whom > 0) { /* - mean log(#homophones of the letter) per character (selection likelihood) */
        int cnt[32] = {0}; for (int s = 0; s < S; s++) cnt[key[s]]++;
        double h = 0; for (int i = 0; i < L; i++) { int c = cnt[key[cip[i]]]; h += log(c < 3 ? 3 : c); }
        f -= whom * h / L;
    }
    if (segout) *segout = sg;
    return f;
}
static int valid_change(const int *key, const int *cntl, int s, int nl, int *partner) {
    *partner = -1;
    if (use_dec) for (int t = 0; t < S; t++) if (t != s && grp[t] == grp[s] && key[t] == nl) { *partner = t; break; }
    if (*partner >= 0) return fixedl[*partner] < 0;
    return cntl[nl] < maxh;
}
static int key_valid(const int *key) {
    int cnt[32] = {0};
    for (int s = 0; s < S; s++) { if (++cnt[key[s]] > maxh) return 0; }
    if (use_dec) for (int s = 0; s < S; s++) for (int t = s + 1; t < S; t++) if (grp[s] == grp[t] && key[s] == key[t]) return 0;
    return 1;
}
typedef struct { double score, seg; int key[MAXS]; double acc; } Res;
static Res *res; static int nextr = 0; static pthread_mutex_t mu = PTHREAD_MUTEX_INITIALIZER;
static double accuracy(const int *key) {
    if (!tlen) return -1; unsigned char pt[MAXP]; int n = expand(key, pt); int ok = 0;
    for (int i = 0; i < n && i < tlen; i++) ok += pt[i] == truth[i];
    return (double)ok / tlen;
}
static void *worker(void *arg) {
    (void)arg;
    int key[MAXS], best[MAXS], cntl[32];
    for (;;) {
        pthread_mutex_lock(&mu); int rs = nextr++; pthread_mutex_unlock(&mu);
        if (rs >= restarts) break;
        Rng rng; rng.s = seed0 * 0x9E3779B97F4A7C15ULL + (uint64_t)(rs + 1) * 0xD1B54A32D192ED03ULL; for (int i = 0; i < 20; i++) rnd(&rng);
        memset(cntl, 0, sizeof cntl);
        for (int s = 0; s < S; s++) {
            int l = fixedl[s] >= 0 ? fixedl[s] : (int)rndi(&rng, NA);
            if (nikeys && fixedl[s] < 0 && ikeys[rs % nikeys][s] >= 0 && rndu(&rng) >= pert) l = ikeys[rs % nikeys][s];
            for (int tries = 0; tries < 300 && fixedl[s] < 0; tries++) {
                int bad = cntl[l] >= maxh;
                if (use_dec) for (int t = 0; t < s; t++) if (grp[t] == grp[s] && key[t] == l) { bad = 1; break; }
                if (!bad) break; l = (int)rndi(&rng, NA);
            }
            key[s] = l; cntl[l]++;
        }
        double cur = score(key, NULL), bs = cur; memcpy(best, key, sizeof(int) * S);
        for (long it = 0; it < iters; it++) {
            double T = T0 * pow(T1 / T0, (double)it / iters);
            int s = rndi(&rng, S); if (fixedl[s] >= 0) continue;
            int old = key[s], t = -1, nl;
            double ur = rndu(&rng);
            if (NWP && ur < pword) { /* place a dictionary word at a random position */
                double u = rndu(&rng) * wpcum[NWP - 1]; int lo = 0, hi = NWP - 1;
                while (lo < hi) { int m = (lo + hi) / 2; if (wpcum[m] < u) lo = m + 1; else hi = m; }
                int k = wplen[lo]; if (k > L) continue;
                int i0 = rndi(&rng, L - k + 1);
                int saved[MAXS]; memcpy(saved, key, sizeof(int) * S);
                int setl[MAXS]; for (int q = 0; q < S; q++) setl[q] = -1;
                int ok = 1;
                for (int j = 0; j < k && ok; j++) { int sy = cip[i0 + j], l = wp[lo][j];
                    if (fixedl[sy] >= 0 && fixedl[sy] != l) ok = 0;
                    else if (setl[sy] >= 0 && setl[sy] != l) ok = 0;
                    else setl[sy] = l; }
                if (!ok) continue;
                int changed = 0;
                for (int q = 0; q < S; q++) if (setl[q] >= 0 && key[q] != setl[q]) {
                    int ol = key[q]; key[q] = setl[q]; changed++;
                    if (use_dec) for (int r = 0; r < S; r++) if (r != q && setl[r] < 0 && grp[r] == grp[q] && key[r] == setl[q]) { key[r] = ol; break; }
                }
                if (!changed || !key_valid(key)) { memcpy(key, saved, sizeof(int) * S); continue; }
                double nsco = score(key, NULL);
                if (nsco >= cur || rndu(&rng) < exp((nsco - cur) / T)) {
                    cur = nsco; memset(cntl, 0, sizeof(int) * 32); for (int q = 0; q < S; q++) cntl[key[q]]++;
                    if (cur > bs) { bs = cur; memcpy(best, key, sizeof(int) * S); }
                } else memcpy(key, saved, sizeof(int) * S);
                continue;
            }
            if (ur < pword + (1 - pword) * 0.8) {
                nl = rndi(&rng, NA - 1); if (nl >= old) nl++;
                if (!valid_change(key, cntl, s, nl, &t)) continue;
                key[s] = nl; if (t >= 0) key[t] = old;
            } else { /* swap letters of two symbols (keeps counts; check rows) */
                t = rndi(&rng, S); if (t == s || fixedl[t] >= 0 || key[t] == old) continue;
                nl = key[t];
                if (use_dec) { int bad = 0;
                    for (int u = 0; u < S && !bad; u++) { if (u == s || u == t) continue;
                        if (grp[u] == grp[s] && key[u] == nl) bad = 1; if (grp[u] == grp[t] && key[u] == old) bad = 1; }
                    if (bad) continue; }
                key[s] = nl; key[t] = old;
            }
            double nsco = score(key, NULL);
            if (nsco >= cur || rndu(&rng) < exp((nsco - cur) / T)) {
                cur = nsco;
                if (t < 0) { cntl[old]--; cntl[nl]++; }
                if (cur > bs) { bs = cur; memcpy(best, key, sizeof(int) * S); }
            } else { key[s] = old; if (t >= 0) key[t] = nl; }
        }
        double sg; res[rs].score = score(best, &sg); res[rs].seg = sg; memcpy(res[rs].key, best, sizeof(int) * S); res[rs].acc = accuracy(best);
    }
    return NULL;
}
static char lch(int l) { return l < 26 ? 'a' + l : (l == 26 ? '1' : '2'); }
static int lidx(char c) { if (c == '1') return 26; if (c == '2') return 27; return (c | 32) - 'a'; }
int main(int argc, char **argv) {
    if (argc < 4) { fprintf(stderr, "usage: wsolve CIPHER NGRAM5 DICT [opts]\n"); return 1; }
    const char *truthfn = NULL, *outfn = NULL, *ikeysfn = NULL; char *fixsyms[64]; int nfixs = 0;
    for (int i = 4; i < argc; i++) {
        if (!strcmp(argv[i], "-iters")) iters = atol(argv[++i]);
        else if (!strcmp(argv[i], "-r")) restarts = atoi(argv[++i]);
        else if (!strcmp(argv[i], "-t")) nthreads = atoi(argv[++i]);
        else if (!strcmp(argv[i], "-dec")) use_dec = 1;
        else if (!strcmp(argv[i], "-maxh")) maxh = atoi(argv[++i]);
        else if (!strcmp(argv[i], "-wng")) wng = atof(argv[++i]);
        else if (!strcmp(argv[i], "-whom")) whom = atof(argv[++i]);
        else if (!strcmp(argv[i], "-oov0")) oov0 = atof(argv[++i]);
        else if (!strcmp(argv[i], "-oov1")) oov1 = atof(argv[++i]);
        else if (!strcmp(argv[i], "-T0")) T0 = atof(argv[++i]);
        else if (!strcmp(argv[i], "-T1")) T1 = atof(argv[++i]);
        else if (!strcmp(argv[i], "-seed")) seed0 = atoll(argv[++i]);
        else if (!strcmp(argv[i], "-truth")) truthfn = argv[++i];
        else if (!strcmp(argv[i], "-out")) outfn = argv[++i];
        else if (!strcmp(argv[i], "-digraph")) digraph = 1;
        else if (!strcmp(argv[i], "-initkeys")) ikeysfn = argv[++i];
        else if (!strcmp(argv[i], "-pert")) pert = atof(argv[++i]);
        else if (!strcmp(argv[i], "-fixsym")) fixsyms[nfixs++] = argv[++i];
        else if (!strcmp(argv[i], "-pword")) pword = atof(argv[++i]);
        else if (!strcmp(argv[i], "-crib")) cribword = argv[++i];
        else if (!strcmp(argv[i], "-nwtop")) nwtop = atoi(argv[++i]);
        else { fprintf(stderr, "unknown %s\n", argv[i]); return 1; }
    }
    NA = digraph ? 28 : 26;
    FILE *f = fopen(argv[1], "r"); int x;
    while (fscanf(f, "%d", &x) == 1) {
        int s; for (s = 0; s < S; s++) if (symnum[s] == x) break;
        if (s == S) { symnum[S] = x; nocc[S] = 0; S++; }
        cip[L++] = s; nocc[s]++;
    }
    fclose(f);
    for (int s = 0; s < S; s++) { grp[s] = symnum[s] / 10; fixedl[s] = -1; }
    for (int i = 0; i < nfixs; i++) { int num; char c; if (sscanf(fixsyms[i], "%d=%c", &num, &c) == 2) for (int s = 0; s < S; s++) if (symnum[s] == num) fixedl[s] = lidx(c); }
    G5 = malloc(11881376); f = fopen(argv[2], "rb"); if (fread(G5, 1, 11881376, f) != 11881376) { fprintf(stderr, "bad ngram file\n"); return 1; } fclose(f);
    captrie = 1 << 20; trie = calloc(captrie, sizeof(*trie)); tlp = malloc(sizeof(float) * captrie); tlp[0] = -1e9f;
    f = fopen(argv[3], "r"); char w[256]; float lp; int nw = 0;
    wp = malloc(sizeof(*wp) * nwtop); wplen = malloc(sizeof(int) * nwtop); wpcum = malloc(sizeof(double) * nwtop);
    while (fscanf(f, "%255s %f", w, &lp) == 2) { trie_add(w, lp); nw++;
        int k = strlen(w);
        if (NWP < nwtop && k >= 2 && k <= 14) { for (int j = 0; j < k; j++) wp[NWP][j] = w[j] - 'A'; wplen[NWP] = k;
            wpcum[NWP] = (NWP ? wpcum[NWP - 1] : 0) + pow(10.0, lp * 0.5); NWP++; } }
    fclose(f);
    if (truthfn) { FILE *g = fopen(truthfn, "r"); int c; while ((c = fgetc(g)) != EOF) { c |= 32; if (c >= 'a' && c <= 'z' && tlen < MAXP) truth[tlen++] = c - 'a'; } fclose(g); }
    if (ikeysfn) { /* lines "KEY 23=a 22=b ..." */
        FILE *g = fopen(ikeysfn, "r"); static char line[100000]; int cap = 0;
        while (fgets(line, sizeof line, g)) { if (strncmp(line, "KEY", 3)) continue;
            if (nikeys == cap) { cap = cap ? cap * 2 : 256; ikeys = realloc(ikeys, sizeof(*ikeys) * cap); }
            for (int s = 0; s < S; s++) ikeys[nikeys][s] = -1;
            char *p = line + 3; int num, nr; char c;
            while (sscanf(p, " %d=%c%n", &num, &c, &nr) == 2) { for (int s = 0; s < S; s++) if (symnum[s] == num) ikeys[nikeys][s] = lidx(c); p += nr; }
            nikeys++; }
        fclose(g); fprintf(stderr, "loaded %d init keys\n", nikeys); }
    fprintf(stderr, "L=%d S=%d words=%d trie=%d\n", L, S, nw, ntrie);
    if (tlen) { /* truth key score (only meaningful without digraphs) */
        int tk[MAXS]; for (int i = 0; i < L && i < tlen; i++) tk[cip[i]] = truth[i]; double sg; double sc = score(tk, &sg);
        printf("TRUTH score %.4f seg %.4f\n", sc, sg); }
    res = calloc(restarts, sizeof(Res));
    if (cribword) { /* crib scan: fix the crib at every consistent position, anneal, report best score per position */
        int k = strlen(cribword); int base[MAXS]; memcpy(base, fixedl, sizeof(int) * S);
        FILE *o = outfn ? fopen(outfn, "w") : NULL;
        for (int p0 = 0; p0 + k <= L; p0++) {
            memcpy(fixedl, base, sizeof(int) * S); int ok = 1;
            for (int j = 0; j < k && ok; j++) { int sy = cip[p0 + j], l = (cribword[j] | 32) - 'a';
                if (fixedl[sy] >= 0 && fixedl[sy] != l) ok = 0; else fixedl[sy] = l; }
            if (ok && use_dec) for (int a = 0; a < S && ok; a++) for (int b = a + 1; b < S; b++)
                if (fixedl[a] >= 0 && fixedl[a] == fixedl[b] && grp[a] == grp[b]) { ok = 0; break; }
            if (ok) { int cnt[32] = {0}; for (int a = 0; a < S; a++) if (fixedl[a] >= 0 && ++cnt[fixedl[a]] > maxh) ok = 0; }
            if (!ok) { printf("POS %d inconsistent\n", p0); continue; }
            nextr = 0; pthread_t th[64];
            for (int t = 0; t < nthreads; t++) pthread_create(&th[t], NULL, worker, NULL);
            for (int t = 0; t < nthreads; t++) pthread_join(th[t], NULL);
            int bi = 0; for (int r = 1; r < restarts; r++) if (res[r].score > res[bi].score) bi = r;
            printf("POS %d score %.4f seg %.4f acc %.3f\n", p0, res[bi].score, res[bi].seg, res[bi].acc); fflush(stdout);
            if (o) { unsigned char pt[MAXP]; int n = expand(res[bi].key, pt);
                fprintf(o, "RANK %d score %.4f seg %.4f acc %.3f\nPLAIN ", p0, res[bi].score, res[bi].seg, res[bi].acc);
                for (int i = 0; i < n; i++) fputc('a' + pt[i], o);
                fprintf(o, "\nKEY"); for (int q = 0; q < S; q++) fprintf(o, " %d=%c", symnum[q], lch(res[bi].key[q])); fprintf(o, "\n"); }
        }
        if (o) fclose(o);
        return 0;
    }
    pthread_t th[64]; for (int t = 0; t < nthreads; t++) pthread_create(&th[t], NULL, worker, NULL);
    for (int t = 0; t < nthreads; t++) pthread_join(th[t], NULL);
    int *ord = malloc(sizeof(int) * restarts); for (int i = 0; i < restarts; i++) ord[i] = i;
    for (int i = 0; i < restarts; i++) for (int j = i + 1; j < restarts; j++) if (res[ord[j]].score > res[ord[i]].score) { int t = ord[i]; ord[i] = ord[j]; ord[j] = t; }
    FILE *o = outfn ? fopen(outfn, "w") : NULL;
    for (int r = 0; r < restarts; r++) {
        Res *R = &res[ord[r]];
        printf("RANK %d restart %d score %.4f seg %.4f acc %.3f\n", r, ord[r], R->score, R->seg, R->acc);
        if (o) { unsigned char pt[MAXP]; int n = expand(R->key, pt);
            fprintf(o, "RANK %d score %.4f seg %.4f acc %.3f\nPLAIN ", r, R->score, R->seg, R->acc);
            for (int i = 0; i < n; i++) fputc('a' + pt[i], o);
            fprintf(o, "\nKEY"); for (int s = 0; s < S; s++) fprintf(o, " %d=%c", symnum[s], lch(R->key[s])); fprintf(o, "\n"); }
    }
    if (o) fclose(o);
    return 0;
}
