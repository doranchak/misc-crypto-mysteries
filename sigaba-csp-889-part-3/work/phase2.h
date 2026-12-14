/* Phase 2: given a phase-1 candidate (cipher configuration + end node + lane),
 * (a) extract the near-optimal sub-DAG of paths into the end node,
 * (b) test all "relaxed" control settings (rightmost, medium and fast control
 *     rotors: identity, orientation, position) for consistency: the stepping
 *     mask must be K(F_t), where F_t is the set of 4 active outputs of the fast
 *     rotor and K: 26 letters -> 5 magnets is an unknown but FIXED map (it
 *     absorbs the two stationary left control rotors and the index bank).
 */
#ifndef PHASE2_H
#define PHASE2_H
#include "viterbi.h"

typedef struct {
    int n;                 /* layers */
    int *cnt;              /* nodes per layer */
    int32_t **pos;         /* node positions per layer (sorted) */
    int **f;               /* forward score per node (lane) */
    /* sub-DAG */
    uint8_t **in;          /* node in subgraph flag */
    uint32_t A[MAXN];      /* bit S set if pattern S used by a subgraph edge t->t+1 */
    int nsub[MAXN];
} sub_t;

static int find_pos(const int32_t *a, int n, int32_t x) {
    int lo = 0, hi = n - 1;
    while (lo <= hi) { int mid = (lo + hi) >> 1; if (a[mid] == x) return mid; if (a[mid] < x) lo = mid + 1; else hi = mid - 1; }
    return -1;
}
static int cmp_i32(const void *a, const void *b) { int32_t x = *(const int32_t *)a, y = *(const int32_t *)b; return (x > y) - (x < y); }
static int cmp_i64(const void *a, const void *b) { int64_t x = *(const int64_t *)a, y = *(const int64_t *)b; return (x > y) - (x < y); }

/* forward Viterbi (single lane W1) storing all layers; nodes sorted per layer */
static void sub_forward(const uint32_t *B, int n, const int *W1, sub_t *G) {
    G->n = n;
    G->cnt = calloc(n, sizeof(int)); G->pos = calloc(n, sizeof(int32_t *)); G->f = calloc(n, sizeof(int *));
    G->in = calloc(n, sizeof(uint8_t *));
    /* layer 0 */
    int c0 = popcnt_bm(B);
    G->pos[0] = malloc(4 * (size_t)(c0 + 1)); G->f[0] = calloc(c0 + 1, 4);
    int k = 0;
    for (int w = 0; w < NW; w++) { uint32_t x = B[w]; while (x) { int b = __builtin_ctz(x); x &= x - 1; G->pos[0][k++] = w * 26 + b; } }
    G->cnt[0] = k;
    for (int t = 0; t + 1 < n; t++) {
        const uint32_t *Bn = B + (size_t)(t + 1) * NW;
        int cap = popcnt_bm(Bn) + 1;
        int32_t *np_ = malloc(4 * (size_t)cap); int *nf = malloc(4 * (size_t)cap);
        /* mark reachable via temporary dense array keyed by rank: use sorting approach */
        int m = 0;
        int32_t *tp = malloc(4 * (size_t)G->cnt[t] * 30 + 4); int *ts = malloc(4 * (size_t)G->cnt[t] * 30 + 4);
        for (int i = 0; i < G->cnt[t]; i++) {
            int z = G->pos[t][i]; int wm = dig25mask(z);
            for (int kk = 0; kk < 30; kk++) {
                int pat = PATS[kk]; int y = z + STEPD[pat][wm & pat];
                if (!(Bn[y / 26] >> (y % 26) & 1)) continue;
                tp[m] = y; ts[m] = G->f[t][i] + W1[pat]; m++;
            }
        }
        /* sort pairs by position, keep max */
        int64_t *pr = malloc(8 * (size_t)(m + 1));
        for (int i = 0; i < m; i++) pr[i] = ((int64_t)tp[i] << 32) | (uint32_t)(ts[i] + 0x40000000);
        qsort(pr, m, 8, cmp_i64);
        int nn = 0;
        for (int i = 0; i < m; i++) {
            int32_t y = (int32_t)(pr[i] >> 32); int s = (int)(uint32_t)(pr[i] & 0xffffffff) - 0x40000000;
            if (nn > 0 && np_[nn - 1] == y) { if (s > nf[nn - 1]) nf[nn - 1] = s; }
            else { np_[nn] = y; nf[nn] = s; nn++; }
        }
        free(pr); free(tp); free(ts);
        G->pos[t + 1] = np_; G->f[t + 1] = nf; G->cnt[t + 1] = nn;
    }
}
/* backward from end node e: mark nodes/edges within delta of the best path score into e.
 * Fills G->in and G->A. Returns best score into e. */
/* e >= 0: paths into end node e; e < 0: paths into any end node (global best) */
static int sub_backward(sub_t *G, const int *W1, int32_t e, int delta) {
    int n = G->n;
    int ie = -1, best = -1 << 30;
    if (e >= 0) { ie = find_pos(G->pos[n - 1], G->cnt[n - 1], e); if (ie < 0) return -1 << 30; best = G->f[n - 1][ie]; }
    else for (int i = 0; i < G->cnt[n - 1]; i++) if (G->f[n - 1][i] > best) best = G->f[n - 1][i];
    int thr = best - delta;
    int *g = malloc(4 * (size_t)G->cnt[n - 1]);
    for (int t = 0; t < n; t++) { G->in[t] = calloc(G->cnt[t] + 1, 1); G->A[t] = 0; G->nsub[t] = 0; }
    for (int i = 0; i < G->cnt[n - 1]; i++) {
        g[i] = (e < 0 || i == ie) ? 0 : -1 << 29;
        if (g[i] == 0 && G->f[n - 1][i] >= thr) { G->in[n - 1][i] = 1; G->nsub[n - 1]++; }
    }
    for (int t = n - 2; t >= 0; t--) {
        int *gp = malloc(4 * (size_t)(G->cnt[t] + 1));
        for (int i = 0; i < G->cnt[t]; i++) {
            int z = G->pos[t][i]; int wm = dig25mask(z); int bg = -1 << 29;
            for (int kk = 0; kk < 30; kk++) {
                int pat = PATS[kk]; int y = z + STEPD[pat][wm & pat];
                int j = find_pos(G->pos[t + 1], G->cnt[t + 1], y);
                if (j < 0 || !G->in[t + 1][j]) continue;
                int v = W1[pat] + g[j];
                if (G->f[t][i] + v >= thr) { G->A[t] |= 1u << pat; }
                if (v > bg) bg = v;
            }
            gp[i] = bg;
            if (G->f[t][i] + bg >= thr) { G->in[t][i] = 1; G->nsub[t]++; }
        }
        free(g); g = gp;
    }
    free(g);
    return best;
}
static void sub_free(sub_t *G) {
    for (int t = 0; t < G->n; t++) { free(G->pos[t]); free(G->f[t]); free(G->in[t]); }
    free(G->cnt); free(G->pos); free(G->f); free(G->in);
}

/* ---- relaxed control test ---- */
typedef struct { int r4, v4, p4, r3, v3, p3, r2, v2, p2; } rctl_t;

/* K-consistency with per-step allowed pattern sets A[t] (bitset over 32 masks).
 * F[t][0..3]: active letters. slowstep: time after which K may change (-1 none).
 * Returns number of steps passed (== nt if consistent). */
static uint8_t PATSUB[32][32];   /* PATSUB[U][S] = S subset of U */
static void init_patsub(void) { for (int u = 0; u < 32; u++) for (int s = 0; s < 32; s++) PATSUB[u][s] = (s & ~u) == 0; }

static inline int kcheck(const uint8_t (*F)[4], int nt, const uint32_t *A, const uint8_t *Uni, int slowstep) {
    uint8_t C[26]; memset(C, 31, 26);
    for (int t = 0; t < nt; t++) {
        if (t == slowstep) memset(C, 31, 26);
        uint8_t U = Uni[t];
        const uint8_t *f = F[t];
        uint8_t c0 = C[f[0]] &= U, c1 = C[f[1]] &= U, c2 = C[f[2]] &= U, c3 = C[f[3]] &= U;
        if (!c0 || !c1 || !c2 || !c3) return t;
        uint8_t cov = c0 | c1 | c2 | c3;
        uint32_t As = A[t];
        if (__builtin_popcount(As) == 1) {
            int S = __builtin_ctz(As);
            if ((S & ~cov) != 0) return t;
        } else {
            int ok = 0;
            uint32_t a = As;
            while (a) { int S = __builtin_ctz(a); a &= a - 1;
                if ((S & ~cov) == 0 && (c0 & S) && (c1 & S) && (c2 & S) && (c3 & S)) { ok = 1; break; } }
            if (!ok) return t;
        }
    }
    return nt;
}

/* Enumerate all relaxed control settings for control rotor set ctl[5];
 * A[t] allowed pattern sets for t=0..nt-1. Calls cb for survivors. Returns #survivors. */
typedef void (*rctl_cb)(const rctl_t *r, void *ud);
static long relaxed_search(const int *ctl, const uint32_t *A, int nt, rctl_cb cb, void *ud, long *work) {
    uint8_t Uni[MAXN]; for (int t = 0; t < nt; t++) { uint8_t u = 0; uint32_t a = A[t]; while (a) { u |= __builtin_ctz(a); a &= a - 1; } Uni[t] = u; }
    static __thread uint8_t R3[26][26], R2[26][26];
    long surv = 0, wk = 0;
    for (int i4 = 0; i4 < 5; i4++) for (int v4 = 0; v4 < 2; v4++) for (int p4 = 0; p4 < 26; p4++) {
        int X4[4]; for (int j = 0; j < 4; j++) X4[j] = sg_r2l(ctl[i4], v4, p4, 5 + j);
        for (int i3 = 0; i3 < 5; i3++) { if (i3 == i4) continue;
        for (int v3 = 0; v3 < 2; v3++) {
            for (int p = 0; p < 26; p++) for (int x = 0; x < 26; x++) R3[p][x] = sg_r2l(ctl[i3], v3, p, x);
            for (int i2 = 0; i2 < 5; i2++) { if (i2 == i4 || i2 == i3) continue;
            for (int v2 = 0; v2 < 2; v2++) {
                for (int p = 0; p < 26; p++) for (int x = 0; x < 26; x++) R2[p][x] = sg_r2l(ctl[i2], v2, p, x);
                for (int p3 = 0; p3 < 26; p3++) for (int p2 = 0; p2 < 26; p2++) {
                    uint8_t C[26]; memset(C, 31, 26);
                    int k2 = p2, k3 = p3, t, ok = 1;
                    uint8_t x3[4]; for (int j = 0; j < 4; j++) x3[j] = R3[k3][X4[j]];
                    for (t = 0; t < nt; t++) {
                        uint8_t U = Uni[t];
                        uint8_t f0 = R2[k2][x3[0]], f1 = R2[k2][x3[1]], f2 = R2[k2][x3[2]], f3 = R2[k2][x3[3]];
                        uint8_t c0 = C[f0] &= U, c1 = C[f1] &= U, c2 = C[f2] &= U, c3 = C[f3] &= U;
                        if (!c0 || !c1 || !c2 || !c3) { ok = 0; break; }
                        uint8_t cov = c0 | c1 | c2 | c3;
                        uint32_t As = A[t];
                        if ((As & (As - 1)) == 0) {
                            int S = __builtin_ctz(As);
                            if (S & ~cov) { ok = 0; break; }
                        } else {
                            int ok2 = 0; uint32_t a = As;
                            while (a) { int S = __builtin_ctz(a); a &= a - 1;
                                if ((S & ~cov) == 0 && (c0 & S) && (c1 & S) && (c2 & S) && (c3 & S)) { ok2 = 1; break; } }
                            if (!ok2) { ok = 0; break; }
                        }
                        /* control stepping */
                        if (k2 == 14) {
                            if (k3 == 14) memset(C, 31, 26);   /* slow rotor steps: K changes */
                            k3 = sg_adv(v3, 0, k3);
                            for (int j = 0; j < 4; j++) x3[j] = R3[k3][X4[j]];
                        }
                        k2 = sg_adv(v2, 0, k2);
                    }
                    wk += t;
                    if (ok) { surv++; if (cb) { rctl_t r = {ctl[i4], v4, p4, ctl[i3], v3, p3, ctl[i2], v2, p2}; cb(&r, ud); } }
                }
            } }
        } }
    }
    if (work) *work = wk;
    return surv;
}
#endif
