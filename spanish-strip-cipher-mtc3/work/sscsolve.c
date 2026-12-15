/* sscsolve: azsolve + Spanish-Strip-Cipher table constraints.
 *   -dec      symbols with the same tens digit (same row of a decade-structured SSC table) may not share a letter
 *   -maxh N   at most N distinct symbols per letter (SSC columns hold 3-5 homophones)
 *   proposals that hit a same-decade symbol holding the new letter become swaps (both symbols exchange letters).
 * Alphabet-size-generic variant (A=27 for AZdecrypt's letters+space tables; letter 26 = space '_').
 * Port of AZdecrypt's homophonic substitution solver core (Jarl Van Eycke's AZdecrypt 1.24 source):
 *   score = sum(n-gram byte values) * ngf/al * entropy^ew   (entropy over n-gram-coverage-weighted letter counts)
 *   proposal: best letter for one random occurrence's n-gram context (argmax table), random letter late in the
 *             last level; symbols visited in shuffled cyclic order
 *   acceptance: better -> accept; worse -> lower the threshold: old -= temp*nocc*(1.7/l)*old/new; temp linear -> 0
 *   3 sub-restart levels (3,2,1 runs), each level starts from the previous level's best key, temp /= 3/(1+s/l).
 * usage: azsolve CIPHER NGRAMS(raw bytes, 26^n) -n N [-factor f] [-ew w] [-temp T] [-iters I] [-r R] [-t threads]
 *               [-truth FILE] [-fix pos=letter] [-seed s] [-out FILE] [-q]
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <stdint.h>
#include <pthread.h>

#define MAXL 4096
#define MAXS 2048
static int NG = 5; static long NGS;
static unsigned char *G; static unsigned char *GB; /* GB[k*26^(n-1)+ctx] = best letter+1 for offset k */
static int L, S, cip[MAXL], symnum[MAXS], nocc[MAXS], *occ[MAXS];
static int *wins[MAXS], *woff[MAXS], nwin[MAXS];   /* windows touching symbol, with offset of the symbol in window */
static int mape2[MAXS]; static double *enttable; static double ent_norm;
static double factor = 35.98885206799495, ew = 0.85, temp1 = 800; static long iters_total = 5000000;
static int restarts = 18, nthreads = 18, quiet = 0; static uint64_t seed0 = 1;
static int fixedl[MAXS]; static int truth[MAXL], have_truth = 0; static double initf = -1; static int tkey[MAXS]; static int ikey[MAXS], have_ikey = 0; static int (*ikeys)[MAXS] = NULL; static int nikeys = 0; static double pert = 0, tmul = 1;
static long P26[8]; static int A = 27; static int use_dec = 0, maxh = 999, grp[MAXS];
static int lidx(char c) { if (c == '_' || c == ' ') return 26; return (c | 32) - 'a'; }
static char lchr(int l) { return l >= 26 ? '_' : 'a' + l; }

typedef struct { uint64_t s; } Rng;
static inline uint64_t rnd(Rng *r) { r->s ^= r->s >> 12; r->s ^= r->s << 25; r->s ^= r->s >> 27; return r->s * 2685821657736338717ULL; }
static inline uint32_t rndi(Rng *r, uint32_t n) { return (uint32_t)((rnd(r) >> 32) * (uint64_t)n >> 32); }
static inline double rndu(Rng *r) { return (rnd(r) >> 11) * (1.0 / 9007199254740992.0); }

static inline int gval(const unsigned char *sol, int j) {
    long idx = 0; for (int k = 0; k < NG; k++) idx = idx * A + sol[j + k];
    return G[idx];
}
static inline int bestletter(const unsigned char *sol, int j, int off) {
    long ctx = 0; for (int k = 0; k < NG; k++) if (k != off) ctx = ctx * A + sol[j + k];
    return GB[(long)off * P26[NG - 1] + ctx] - 1;
}
typedef struct { double score; int key[MAXS]; double acc; } Res;
static Res *res; static int nextr = 0; static pthread_mutex_t mu = PTHREAD_MUTEX_INITIALIZER;

static double accuracy(const int *key) {
    if (!have_truth) return -1; int ok = 0; for (int i = 0; i < L; i++) ok += key[cip[i]] == truth[i]; return (double)ok / L;
}
static void *worker(void *arg) {
    (void)arg;
    int al = L - (NG - 1);
    unsigned char *sol = malloc(L + 8); int *ng = malloc(sizeof(int) * L);
    int key[MAXS], key1[MAXS], key2[MAXS], maps[MAXS], frq[32], cntl[32];
    int *stamp = calloc(L, sizeof(int)); int stampv = 0;
    for (;;) {
        pthread_mutex_lock(&mu); int rs = nextr++; pthread_mutex_unlock(&mu);
        if (rs >= restarts) break;
        Rng rng; rng.s = seed0 * 0x9E3779B97F4A7C15ULL + (uint64_t)(rs + 1) * 0xD1B54A32D192ED03ULL; for (int i = 0; i < 20; i++) rnd(&rng);
        double ioc = 0; { /* m_ioc2 n=2 */ double sc = 0; for (int s = 0; s < S; s++) sc += (double)nocc[s] * (nocc[s] - 1); ioc = (((double)L / S) * ((double)L / S - 1) * S) / sc; }
        double curr_temp = (temp1 / 4.61538) / (((double)S / L) / log(L)); curr_temp /= pow(ioc, 0.75); curr_temp *= tmul;
        double ngf = (factor / 1.4) * ent_norm, ngfal = ngf / al, best_score = 0, onesixl = 1.7 / L;
        int lvmax = 3, sr[4] = {0, 3, 2, 1};
        for (int s = 0; s < S; s++) key1[s] = 0;
        for (int lv = 1; lv <= lvmax; lv++) {
            for (int lr = 1; lr <= sr[lv]; lr++) {
                long iterations = (iters_total / sr[lv]) / lvmax;
                memset(frq, 0, sizeof frq); memset(cntl, 0, sizeof cntl);
                for (int s = 0; s < S; s++) {
                    int l = (lv == 1) ? (int)rndi(&rng, A) : key2[s];
                    if (lv == 1 && initf >= 0 && have_truth && rndu(&rng) < initf) l = tkey[s];
                    if (lv == 1 && have_ikey && ikey[s] >= 0 && rndu(&rng) >= pert) l = ikey[s];
                    if (lv == 1 && nikeys && ikeys[rs % nikeys][s] >= 0 && rndu(&rng) >= pert) l = ikeys[rs % nikeys][s];
                    if (fixedl[s] >= 0) l = fixedl[s];
                    if (lv == 1 && fixedl[s] < 0) { /* repair constraint violations of the random/initial key */
                        for (int tries = 0; tries < 200; tries++) {
                            int bad = cntl[l] >= maxh;
                            if (use_dec) for (int t = 0; t < s; t++) if (grp[t] == grp[s] && key[t] == l) { bad = 1; break; }
                            if (!bad) break;
                            l = (int)rndi(&rng, A);
                        }
                    }
                    key[s] = l; cntl[l]++; frq[l] += mape2[s]; for (int j = 0; j < nocc[s]; j++) sol[occ[s][j]] = l;
                }
                double entropy = 0; for (int i = 0; i < A; i++) entropy += enttable[frq[i]];
                long ngs = 0; for (int j = 0; j < al; j++) { ng[j] = gval(sol, j); ngs += ng[j]; }
                for (int i = 0; i < S; i++) maps[i] = i;
                for (int i = S - 1; i > 0; i--) { int j = rndi(&rng, i + 1); int t = maps[i]; maps[i] = maps[j]; maps[j] = t; }
                int mi = 0;
                double old_score = 0, temp = curr_temp, temp_min = temp / iterations, mc = 5, mc_minus = (mc - 1) / iterations;
                for (long it = 0; it < iterations; it++) {
                    int cs = maps[mi]; mi++; if (mi == S) { mi = 0; for (int i = S - 1; i > 0; i--) { int j = rndi(&rng, i + 1); int t = maps[i]; maps[i] = maps[j]; maps[j] = t; } }
                    if (lv == lvmax) mc -= mc_minus;
                    if (fixedl[cs] >= 0) { temp -= temp_min; continue; }
                    int old = key[cs], nl = -1;
                    int d = rndi(&rng, 4);
                    if (d <= mc && nwin[cs] > 0) { int k = rndi(&rng, nwin[cs]); nl = bestletter(sol, wins[cs][k], woff[cs][k]); }
                    if (nl < 0 || nl == old) { nl = rndi(&rng, A - 1); if (nl == old) nl = A - 1; }
                    int pt = -1; /* swap partner */
                    if (use_dec) for (int t = 0; t < S; t++) if (t != cs && grp[t] == grp[cs] && key[t] == nl) { pt = t; break; }
                    if (pt >= 0 && fixedl[pt] >= 0) { temp -= temp_min; continue; }
                    if (pt < 0 && cntl[nl] >= maxh) { temp -= temp_min; continue; }
                    for (int j = 0; j < nocc[cs]; j++) sol[occ[cs][j]] = nl;
                    if (pt >= 0) for (int j = 0; j < nocc[pt]; j++) sol[occ[pt][j]] = old;
                    double oe = entropy;
                    int dm = mape2[cs] - (pt >= 0 ? mape2[pt] : 0);
                    entropy += enttable[frq[old] - dm] - enttable[frq[old]];
                    entropy += enttable[frq[nl] + dm] - enttable[frq[nl]];
                    stampv++;
                    long nngs = ngs; for (int w = 0; w < nwin[cs]; w++) { int j = wins[cs][w]; stamp[j] = stampv; nngs += gval(sol, j) - ng[j]; }
                    if (pt >= 0) for (int w = 0; w < nwin[pt]; w++) { int j = wins[pt][w]; if (stamp[j] != stampv) nngs += gval(sol, j) - ng[j]; }
                    double new_score = nngs * ngfal * pow(entropy, ew);
                    if (new_score > old_score) {
                        frq[old] -= dm; frq[nl] += dm; key[cs] = nl; ngs = nngs;
                        if (pt >= 0) key[pt] = old; else { cntl[old]--; cntl[nl]++; }
                        for (int w = 0; w < nwin[cs]; w++) { int j = wins[cs][w]; ng[j] = gval(sol, j); }
                        if (pt >= 0) for (int w = 0; w < nwin[pt]; w++) { int j = wins[pt][w]; ng[j] = gval(sol, j); }
                        old_score = new_score;
                        if (new_score > best_score) { best_score = new_score + 0.00001; memcpy(key1, key, sizeof(int) * S); }
                    } else {
                        entropy = oe; for (int j = 0; j < nocc[cs]; j++) sol[occ[cs][j]] = old;
                        if (pt >= 0) for (int j = 0; j < nocc[pt]; j++) sol[occ[pt][j]] = nl;
                        old_score -= temp * nocc[cs] * onesixl * old_score / new_score;
                    }
                    temp -= temp_min;
                }
            }
            memcpy(key2, key1, sizeof(int) * S);
            curr_temp /= 3.0 / (1.0 + (double)S / L);
        }
        res[rs].score = best_score; memcpy(res[rs].key, key1, sizeof(int) * S); res[rs].acc = accuracy(key1);
        if (!quiet) fprintf(stderr, "RESTART %d score %.2f acc %.3f\n", rs, best_score, res[rs].acc);
    }
    free(sol); free(ng); free(stamp); return NULL;
}
static double score_key(const int *key) {
    int al = L - (NG - 1); unsigned char sol[MAXL + 8]; int frq[32] = {0};
    for (int i = 0; i < L; i++) sol[i] = key[cip[i]];
    for (int s = 0; s < S; s++) frq[key[s]] += mape2[s];
    double e = 0; for (int i = 0; i < A; i++) e += enttable[frq[i]];
    long g = 0; for (int j = 0; j < al; j++) g += gval(sol, j);
    return g * ((factor / 1.4) * ent_norm / al) * pow(e, ew);
}
int main(int argc, char **argv) {
    const char *truthfn = NULL, *outfn = NULL, *ikeyfn = NULL, *ikeysfn = NULL; char *fixes[64]; int nfix = 0; char *fixsyms[256]; int nfixs = 0;
    for (int i = 3; i < argc; i++) {
        if (!strcmp(argv[i], "-n")) NG = atoi(argv[++i]);
        else if (!strcmp(argv[i], "-factor")) factor = atof(argv[++i]);
        else if (!strcmp(argv[i], "-ew")) ew = atof(argv[++i]);
        else if (!strcmp(argv[i], "-temp")) temp1 = atof(argv[++i]);
        else if (!strcmp(argv[i], "-iters")) iters_total = atol(argv[++i]);
        else if (!strcmp(argv[i], "-r")) restarts = atoi(argv[++i]);
        else if (!strcmp(argv[i], "-t")) nthreads = atoi(argv[++i]);
        else if (!strcmp(argv[i], "-truth")) truthfn = argv[++i];
        else if (!strcmp(argv[i], "-fix")) fixes[nfix++] = argv[++i];
        else if (!strcmp(argv[i], "-seed")) seed0 = atoll(argv[++i]);
        else if (!strcmp(argv[i], "-out")) outfn = argv[++i];
        else if (!strcmp(argv[i], "-q")) quiet = 1;
        else if (!strcmp(argv[i], "-init")) initf = atof(argv[++i]);
        else if (!strcmp(argv[i], "-initkey")) ikeyfn = argv[++i];
        else if (!strcmp(argv[i], "-initkeys")) ikeysfn = argv[++i];
        else if (!strcmp(argv[i], "-pert")) pert = atof(argv[++i]);
        else if (!strcmp(argv[i], "-tmul")) tmul = atof(argv[++i]);
        else if (!strcmp(argv[i], "-A")) A = atoi(argv[++i]);
        else if (!strcmp(argv[i], "-dec")) use_dec = 1;
        else if (!strcmp(argv[i], "-maxh")) maxh = atoi(argv[++i]);
        else if (!strcmp(argv[i], "-fixsym")) fixsyms[nfixs++] = argv[++i];
        else { fprintf(stderr, "unknown %s\n", argv[i]); return 1; }
    }
    P26[0] = 1; for (int i = 1; i < 8; i++) P26[i] = P26[i - 1] * A; NGS = P26[NG];
    FILE *f = fopen(argv[1], "r"); int x; L = 0; S = 0;
    while (fscanf(f, "%d", &x) == 1) {
        int s; for (s = 0; s < S; s++) if (symnum[s] == x) break;
        if (s == S) { symnum[S] = x; nocc[S] = 0; S++; }
        cip[L++] = s; nocc[s]++;
    }
    fclose(f);
    for (int s = 0; s < S; s++) grp[s] = symnum[s] / 10;
    for (int s = 0; s < S; s++) { occ[s] = malloc(sizeof(int) * nocc[s]); nocc[s] = 0; fixedl[s] = -1; }
    for (int i = 0; i < L; i++) occ[cip[i]][nocc[cip[i]]++] = i;
    for (int i = 0; i < nfix; i++) { int pos; char c; if (sscanf(fixes[i], "%d=%c", &pos, &c) == 2) fixedl[cip[pos]] = lidx(c); }
    for (int i = 0; i < nfixs; i++) { int num; char c; if (sscanf(fixsyms[i], "%d=%c", &num, &c) == 2) for (int s = 0; s < S; s++) if (symnum[s] == num) fixedl[s] = lidx(c); }
    if (ikeyfn) { FILE *g = fopen(ikeyfn, "r"); char tok[64]; for (int s = 0; s < S; s++) ikey[s] = -1;
        while (fscanf(g, "%63s", tok) == 1) { int num; char c; if (sscanf(tok, "%d=%c", &num, &c) == 2) for (int s = 0; s < S; s++) if (symnum[s] == num) ikey[s] = lidx(c); }
        fclose(g); have_ikey = 1; }
    if (ikeysfn) { FILE *g = fopen(ikeysfn, "r"); static char line[200000]; int cap = 0; int snum[100000]; for (int i = 0; i < 100000; i++) snum[i] = -1; for (int s = 0; s < S; s++) if (symnum[s] < 100000) snum[symnum[s]] = s;
        while (fgets(line, sizeof line, g)) { if (strncmp(line, "KEY", 3)) continue;
            if (nikeys == cap) { cap = cap ? cap * 2 : 1024; ikeys = realloc(ikeys, sizeof(*ikeys) * cap); }
            for (int s = 0; s < S; s++) ikeys[nikeys][s] = -1;
            char *p = line + 3; int num; char c; int nread;
            while (sscanf(p, " %d=%c%n", &num, &c, &nread) == 2) { if (num < 100000 && snum[num] >= 0) ikeys[nikeys][snum[num]] = lidx(c); p += nread; }
            nikeys++; }
        fclose(g); fprintf(stderr, "loaded %d keys\n", nikeys); }
    int al = L - (NG - 1);
    for (int s = 0; s < S; s++) { wins[s] = malloc(sizeof(int) * nocc[s] * NG); woff[s] = malloc(sizeof(int) * nocc[s] * NG); nwin[s] = 0; }
    for (int j = 0; j < al; j++) for (int k = 0; k < NG; k++) {
        int s = cip[j + k]; int dup = 0;
        for (int w = 0; w < nwin[s]; w++) if (wins[s][w] == j) { dup = 1; break; }
        if (!dup) { wins[s][nwin[s]] = j; woff[s][nwin[s]] = k; nwin[s]++; }
    }
    int *mape1 = calloc(L, sizeof(int)); long sm = 0;
    for (int j = 0; j < al; j++) for (int k = 0; k < NG; k++) mape1[j + k]++;
    for (int i = 0; i < L; i++) { mape2[cip[i]] += mape1[i]; sm += mape1[i]; }
    ent_norm = (double)(L * NG) / sm;
    enttable = calloc(L * NG + 2, sizeof(double));
    for (int i = 1; i <= L * NG; i++) { double p = (double)i / (L * NG); enttable[i] = fabs(log2(p) * p); }
    G = malloc(NGS); f = fopen(argv[2], "rb"); if (fread(G, 1, NGS, f) != (size_t)NGS) { fprintf(stderr, "short ngram file\n"); return 1; } fclose(f);
    /* argmax tables */
    GB = calloc((size_t)NG * P26[NG - 1], 1); unsigned char *GBv = calloc((size_t)NG * P26[NG - 1], 1);
    for (long idx = 0; idx < NGS; idx++) {
        int v = G[idx]; if (!v) continue;
        long t = idx; int dig[8]; for (int k = NG - 1; k >= 0; k--) { dig[k] = t % A; t /= A; }
        for (int k = 0; k < NG; k++) {
            long ctx = 0; for (int m = 0; m < NG; m++) if (m != k) ctx = ctx * A + dig[m];
            long gi = (long)k * P26[NG - 1] + ctx;
            if (v > GBv[gi]) { GBv[gi] = v; GB[gi] = dig[k] + 1; }
        }
    }
    free(GBv);
    if (truthfn) { FILE *g = fopen(truthfn, "r"); int p = 0, c; while ((c = fgetc(g)) != EOF && p < L) { if (c == '_' || c == ' ') truth[p++] = 26; else { c |= 32; if (c >= 'a' && c <= 'z') truth[p++] = c - 'a'; } } fclose(g); have_truth = 1;
        int tk[MAXS]; for (int i = 0; i < L; i++) { tk[cip[i]] = truth[i]; tkey[cip[i]] = truth[i]; } printf("TRUTH score %.2f\n", score_key(tk)); }
    fprintf(stderr, "L=%d S=%d n=%d\n", L, S, NG);
    res = calloc(restarts, sizeof(Res));
    pthread_t th[64]; for (int t = 0; t < nthreads; t++) pthread_create(&th[t], NULL, worker, NULL);
    for (int t = 0; t < nthreads; t++) pthread_join(th[t], NULL);
    int *ord = malloc(sizeof(int) * restarts); for (int i = 0; i < restarts; i++) ord[i] = i;
    for (int i = 0; i < restarts; i++) for (int j = i + 1; j < restarts; j++) if (res[ord[j]].score > res[ord[i]].score) { int t = ord[i]; ord[i] = ord[j]; ord[j] = t; }
    FILE *o = outfn ? fopen(outfn, "w") : NULL;
    for (int r = 0; r < restarts; r++) {
        Res *R = &res[ord[r]];
        printf("RANK %d restart %d score %.2f acc %.3f\n", r, ord[r], R->score, R->acc);
        if (o) { fprintf(o, "RANK %d score %.2f acc %.3f\nPLAIN ", r, R->score, R->acc); for (int i = 0; i < L; i++) fputc(lchr(R->key[cip[i]]), o);
            fprintf(o, "\nKEY"); for (int s = 0; s < S; s++) fprintf(o, " %d=%c", symnum[s], lchr(R->key[s])); fprintf(o, "\n"); }
    }
    if (o) fclose(o);
    return 0;
}
