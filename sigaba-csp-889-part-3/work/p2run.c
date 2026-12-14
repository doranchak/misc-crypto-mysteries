/* p2run: phase 2 + full key recovery for phase-1 candidates.
 * input lines: cfgindex score lane ...  (best first)
 * usage: p2run lanesfile candfile maxcand threads delta [CT PT]
 * For each candidate: rebuild the cipher DAG, take the near-optimal sub-DAG
 * (lane from phase 1, all paths within delta of the best), test all relaxed
 * control settings (fast/medium/rightmost control rotor), then for survivors
 * recover the stepping path, the two left control rotors, the index rotors,
 * and decrypt the whole ciphertext.
 */
#include "phase2.h"
#include <pthread.h>
#include <sys/time.h>

static double now(void) { struct timeval tv; gettimeofday(&tv, 0); return tv.tv_sec + tv.tv_usec * 1e-6; }
static const double SCALE = 8.0;
static int16_t LWt[32][MAXLANES]; static int NLn = 0;
static int N = 100, NC = 0;
static int P[MAXN], C[400], CT_ALL[400];
static int TUP[30240][5];
static double DELTA = 8;

static void load_lanes(const char *fn) {
    FILE *f = fopen(fn, "r"); double v[32];
    while (NLn < MAXLANES) {
        int ok = 1; for (int S = 0; S < 32; S++) if (fscanf(f, "%lf", &v[S]) != 1) { ok = 0; break; }
        if (!ok) break;
        for (int S = 0; S < 32; S++) LWt[S][NLn] = (S == 0 || S == 31) ? -8000 : (int16_t)lrint(v[S] > 0 && log(v[S] * 30) > -10 ? SCALE * log(v[S] * 30) : -10 * SCALE);
        NLn++;
    }
    fclose(f);
}
static void cfg_from_index(long idx, cfg_t *c) {
    int tu = (int)(idx / 32), o = (int)(idx % 32);
    for (int i = 0; i < 5; i++) { c->r[i] = TUP[tu][i]; c->rev[i] = o >> i & 1; }
}

/* ---------- index rotor table: function code -> settings ---------- */
/* code: for inputs 1..9, magnet (0..4) in 3 bits each => 27 bits */
typedef struct { uint32_t code; uint32_t setting; } idxent_t;   /* setting: perm index*100000 + positions */
static idxent_t *IDXT; static int NIDX = 0;
static int PERM5[120][5];
static int cmp_idx(const void *a, const void *b) { uint32_t x = ((const idxent_t *)a)->code, y = ((const idxent_t *)b)->code; return (x > y) - (x < y); }
static void build_index_table(void) {
    int np = 0;
    for (int a = 0; a < 5; a++) for (int b = 0; b < 5; b++) for (int c = 0; c < 5; c++) for (int d = 0; d < 5; d++) for (int e = 0; e < 5; e++) {
        if (a == b || a == c || a == d || a == e || b == c || b == d || b == e || c == d || c == e || d == e) continue;
        PERM5[np][0] = a; PERM5[np][1] = b; PERM5[np][2] = c; PERM5[np][3] = d; PERM5[np][4] = e; np++;
    }
    IDXT = malloc(sizeof(idxent_t) * 120 * 100000);
    for (int p = 0; p < 120; p++) for (int pos = 0; pos < 100000; pos++) {
        int ip[5] = {pos / 10000, pos / 1000 % 10, pos / 100 % 10, pos / 10 % 10, pos % 10};
        uint32_t code = 0;
        for (int in = 1; in <= 9; in++) {
            int c = in;
            for (int r = 0; r < 5; r++) c = (SG_IDXW[PERM5[p][r]][(c + ip[r]) % 10] - ip[r] + 10) % 10;
            code |= (uint32_t)(SG_INDEX_OUT[c] - 1) << (3 * (in - 1));
        }
        IDXT[NIDX].code = code; IDXT[NIDX].setting = p * 100000 + pos; NIDX++;
    }
    qsort(IDXT, NIDX, sizeof(idxent_t), cmp_idx);
}

static pthread_mutex_t mu = PTHREAD_MUTEX_INITIALIZER;
static int found_any = 0;

/* ---------- survivor handling ---------- */
typedef struct {
    sub_t *G; const cfg_t *cfg; int cfgidx; const int *W1; int ctlset[5];
    long nsurv;
} p2ctx_t;

/* edges of the sub-DAG computed on demand */
static int dfs_path(sub_t *G, int t, int j, uint8_t *Cm, uint8_t (*F)[4], const int *reset, int *pat_out, int *node_out, long *budget) {
    node_out[t] = j;
    if (t == G->n - 1) return 1;
    if (--(*budget) < 0) return 0;
    int z = G->pos[t][j]; int wm = dig25mask(z);
    for (int kk = 0; kk < 30; kk++) {
        int pat = PATS[kk];
        if (!(G->A[t] >> pat & 1)) continue;
        int y = z + STEPD[pat][wm & pat];
        int k = find_pos(G->pos[t + 1], G->cnt[t + 1], y);
        if (k < 0 || !G->in[t + 1][k]) continue;
        uint8_t C2[26]; memcpy(C2, Cm, 26);
        if (reset[t]) memset(C2, 31, 26);
        int ok = 1; uint8_t cov = 0;
        for (int q = 0; q < 4; q++) { C2[F[t][q]] &= pat; if (!C2[F[t][q]]) { ok = 0; break; } cov |= C2[F[t][q]]; }
        if (!ok || (pat & ~cov)) continue;
        pat_out[t] = pat;
        if (dfs_path(G, t + 1, k, C2, F, reset, pat_out, node_out, budget)) return 1;
    }
    return 0;
}

static void try_full_key(p2ctx_t *X, const rctl_t *r, const int *pats, int startpos, uint8_t (*F)[4]) {
    /* remaining two control rotors */
    int rem[2], nr = 0;
    for (int i = 0; i < 5; i++) { int v = X->ctlset[i]; if (v != r->r4 && v != r->r3 && v != r->r2) rem[nr++] = v; }
    int n = X->G->n; long nsol_here = 0;
    /* control positions over time for slow-rotor stepping: compute times */
    for (int ord = 0; ord < 2; ord++) for (int v1 = 0; v1 < 2; v1++) for (int v0 = 0; v0 < 2; v0++)
    for (int p1 = 0; p1 < 26; p1++) for (int p0 = 0; p0 < 26; p0++) {
        int r1 = rem[ord], r0 = rem[1 - ord];
        /* simulate stepping with unknown index: derive required magnet per index input */
        int need[10]; for (int i = 0; i < 10; i++) need[i] = 31;  /* candidate magnet set per index input */
        int k2 = r->p2, k3 = r->p3, k1 = p1, ok = 1;
        for (int t = 0; t + 1 < n && ok; t++) {
            int grp[4];
            for (int q = 0; q < 4; q++) {
                int c = sg_r2l(r->r4, r->v4, r->p4, 5 + q);
                c = sg_r2l(r->r3, r->v3, k3, c); c = sg_r2l(r->r2, r->v2, k2, c);
                c = sg_r2l(r1, v1, k1, c); c = sg_r2l(r0, v0, p0, c);
                grp[q] = SG_INDEX_IN_889[c];
            }
            for (int q = 0; q < 4; q++) { need[grp[q]] &= pats[t]; if (!need[grp[q]]) ok = 0; }
            if (k2 == 14) { if (k3 == 14) k1 = sg_adv(v1, 0, k1); k3 = sg_adv(r->v3, 0, k3); }
            k2 = sg_adv(r->v2, 0, k2);
        }
        if (!ok) continue;
        /* search index settings consistent with need[] (inputs 1..9) */
        for (int e = 0; e < NIDX; e++) {
            uint32_t code = IDXT[e].code; int good = 1;
            for (int in = 1; in <= 9 && good; in++) { int m = code >> (3 * (in - 1)) & 7; if (!(need[in] >> m & 1)) good = 0; }
            if (!good) continue;
            /* full key and decryption test */
            sg_key K; K.model = 889;
            for (int i = 0; i < 5; i++) { K.cr[i] = X->cfg->r[i]; K.crev[i] = X->cfg->rev[i]; }
            int zz = startpos, dg[5];
            dg[4] = zz % 26; zz /= 26; dg[3] = zz % 26; zz /= 26; dg[2] = zz % 26; zz /= 26; dg[1] = zz % 26; dg[0] = zz / 26;
            for (int i = 0; i < 5; i++) K.cp[i] = z2p(K.crev[i], dg[i]);
            K.kr[0] = r0; K.krev[0] = v0; K.kp[0] = p0;
            K.kr[1] = r1; K.krev[1] = v1; K.kp[1] = p1;
            K.kr[2] = r->r2; K.krev[2] = r->v2; K.kp[2] = r->p2;
            K.kr[3] = r->r3; K.krev[3] = r->v3; K.kp[3] = r->p3;
            K.kr[4] = r->r4; K.krev[4] = r->v4; K.kp[4] = r->p4;
            int st = IDXT[e].setting, pi = st / 100000, pos = st % 100000;
            int ipv[5] = {pos / 10000, pos / 1000 % 10, pos / 100 % 10, pos / 10 % 10, pos % 10};
            for (int i = 0; i < 5; i++) { K.ir[i] = PERM5[pi][i]; K.ip[i] = ipv[i]; }
            int out[400]; sg_crypt(&K, 1, CT_ALL, out, NC, NULL);
            int match = 0; for (int t = 0; t < N; t++) match += out[t] == P[t];
            if (match == N) {
                char ks[64]; sg_key_str(&K, ks);
                pthread_mutex_lock(&mu);
                if (nsol_here < (getenv("P2_ALL") ? 1000000 : 3)) {
                    printf("SOLUTION key %s\n  plaintext: ", ks);
                    for (int t = 0; t < NC; t++) putchar('A' + out[t]);
                    printf("\n"); fflush(stdout);
                }
                nsol_here++; found_any++;
                pthread_mutex_unlock(&mu);
            }
        }
    }
    if (nsol_here) { pthread_mutex_lock(&mu); printf("  (%ld equivalent full keys reproduce the known plaintext)\n", nsol_here); fflush(stdout); pthread_mutex_unlock(&mu); }
}

static void surv_cb(const rctl_t *r, void *ud) {
    p2ctx_t *X = (p2ctx_t *)ud;
    X->nsurv++;
    sub_t *G = X->G; int n = G->n;
    /* precompute F_t and reset flags */
    uint8_t F[MAXN][4]; int reset[MAXN]; memset(reset, 0, sizeof reset);
    int k2 = r->p2, k3 = r->p3;
    for (int t = 0; t + 1 < n; t++) {
        for (int q = 0; q < 4; q++) {
            int c = sg_r2l(r->r4, r->v4, r->p4, 5 + q);
            c = sg_r2l(r->r3, r->v3, k3, c); F[t][q] = sg_r2l(r->r2, r->v2, k2, c);
        }
        if (k2 == 14) { if (k3 == 14) reset[t + 1] = 1; k3 = sg_adv(r->v3, 0, k3); }
        k2 = sg_adv(r->v2, 0, k2);
    }
    pthread_mutex_lock(&mu);
    printf("  cfg %d survivor r4=%d%c%c r3=%d%c%c r2=%d%c%c\n", X->cfgidx, r->r4, r->v4 ? 'R' : 'N', 'A' + r->p4, r->r3, r->v3 ? 'R' : 'N', 'A' + r->p3,
           r->r2, r->v2 ? 'R' : 'N', 'A' + r->p2);
    fflush(stdout);
    pthread_mutex_unlock(&mu);
    /* DFS from every start node of the subgraph */
    int pats[MAXN], nodes[MAXN];
    for (int j = 0; j < G->cnt[0]; j++) {
        if (!G->in[0][j]) continue;
        uint8_t Cm[26]; memset(Cm, 31, 26);
        long budget = 2000000;
        if (dfs_path(G, 0, j, Cm, F, reset, pats, nodes, &budget)) {
            pthread_mutex_lock(&mu); printf("    consistent path from start %d\n", G->pos[0][j]); fflush(stdout); pthread_mutex_unlock(&mu);
            try_full_key(X, r, pats, G->pos[0][j], F);
        }
    }
}

static char **CANDL; static int NCAND; static volatile int nextc = 0; static int NT;
static double t_start;

static void *worker(void *arg) {
    (void)arg;
    uint32_t *L = malloc((size_t)N * NW * 4), *tmp = malloc(NW * 4);
    for (;;) {
        pthread_mutex_lock(&mu); int ci = nextc++; pthread_mutex_unlock(&mu);
        if (ci >= NCAND) break;
        long cfgidx; double sc; int lane;
        if (sscanf(CANDL[ci], "%ld %lf %d", &cfgidx, &sc, &lane) != 3) continue;
        double t0 = now();
        cfg_t c; cfg_from_index(cfgidx, &c);
        for (int t = 0; t < N; t++) build_layer(&c, P[t], C[t], L + (size_t)t * NW);
        backward(L, L, N, tmp);
        int W1[32]; for (int S = 0; S < 32; S++) W1[S] = LWt[S][lane];
        sub_t G; sub_forward(L, N, W1, &G);
        int best = sub_backward(&G, W1, -1, (int)(DELTA * SCALE));
        int ctl[5], k = 0; int used[10] = {0}; for (int i = 0; i < 5; i++) used[c.r[i]] = 1;
        for (int i = 0; i < 10; i++) if (!used[i]) ctl[k++] = i;
        p2ctx_t X; X.G = &G; X.cfg = &c; X.cfgidx = (int)cfgidx; X.W1 = W1; memcpy(X.ctlset, ctl, sizeof ctl); X.nsurv = 0;
        int amb = 0; for (int t = 0; t + 1 < N; t++) if (__builtin_popcount(G.A[t]) > 1) amb++;
        long wk; long sv = relaxed_search(ctl, G.A, N - 1, surv_cb, &X, &wk);
        pthread_mutex_lock(&mu);
        printf("cand %d cfg %ld score %.2f lane %d best %.2f amb %d survivors %ld steps %.1f t %.1fs (elapsed %.0fs)\n", ci, cfgidx, sc / SCALE, lane, best / SCALE, amb, sv, wk / 8436480.0, now() - t0, now() - t_start);
        fflush(stdout);
        pthread_mutex_unlock(&mu);
        sub_free(&G);
    }
    return NULL;
}

int main(int argc, char **argv) {
    if (argc < 6) { fprintf(stderr, "usage: p2run lanes candfile maxcand threads delta [CT PT]\n"); return 1; }
    sg_init(); init_pats(); init_stepd(); init_patsub();
    load_lanes(argv[1]);
    int maxc = atoi(argv[3]); NT = atoi(argv[4]); DELTA = atof(argv[5]);
    const char *CTs = argc > 6 ? argv[6] : "LODNXDIGHNEDXZWJNSUKVDCMPICFHDDYFGJVNBRISOSOYRNGYDEPWGHECWTHJFDCATWLYBGHXILSCPFWNBTMSGITTDYCITTEPUJDRLKYZHRZIGMXNPVOCOXZTOOTXVARHPNNVLMNGHXEABCBWGXZPMVSXTBMRTMQKLVUUKJNVPCADGQPEAFYCASAMRBUZPJJJZJSTDRX";
    const char *PTs = argc > 7 ? argv[7] : "WHENUSINGACIPHERTHEORIGINALINFORMATIONISKNOWNASPLAINTEXTANDTHEENCRYPTEDFORMASCIPHERTEXTTHECIPHERTEXT";
    N = sg_str2v(PTs, P); NC = sg_str2v(CTs, CT_ALL); memcpy(C, CT_ALL, sizeof(int) * N);
    int nt = 0;
    for (int a = 0; a < 10; a++) for (int b = 0; b < 10; b++) for (int c = 0; c < 10; c++) for (int d = 0; d < 10; d++) for (int e = 0; e < 10; e++) {
        if (a == b || a == c || a == d || a == e || b == c || b == d || b == e || c == d || c == e || d == e) continue;
        TUP[nt][0] = a; TUP[nt][1] = b; TUP[nt][2] = c; TUP[nt][3] = d; TUP[nt][4] = e; nt++;
    }
    build_index_table();
    FILE *f = fopen(argv[2], "r"); char line[256];
    CANDL = malloc(sizeof(char *) * maxc); NCAND = 0;
    while (NCAND < maxc && fgets(line, sizeof line, f)) CANDL[NCAND++] = strdup(line);
    fclose(f);
    t_start = now();
    pthread_t th[64];
    for (int i = 0; i < NT; i++) pthread_create(&th[i], NULL, worker, NULL);
    for (int i = 0; i < NT; i++) pthread_join(th[i], NULL);
    printf("done: %d candidates, solutions %d, %.0fs\n", NCAND, found_any, now() - t_start);
    return 0;
}
