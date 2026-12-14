/* Multi-lane Viterbi over the cipher-rotor DAG restricted to backward-pruned
 * bitmaps B[0..n-1]. Each lane has its own per-pattern weight (int16).
 * Result: per lane, best end score and end node; optionally the full table
 * of end nodes with their lane scores (for ranking). */
#ifndef VITERBI_H
#define VITERBI_H
#include "phase1.h"

#define MAXLANES 256
typedef struct {
    int M;                       /* number of lanes */
    int16_t W[32][MAXLANES];     /* weight per stepping mask (index = mask) per lane */
} lanes_t;

typedef struct {
    /* per-thread work buffers */
    int32_t *slotmap;            /* NPOS, -1 = absent */
    int32_t *cpos, *npos;        /* node positions (z index = w*26+b) */
    int16_t *cs, *ns;            /* scores */
    int cap;
    long edges, nodes;
} vwork_t;

static void vwork_init(vwork_t *V, int cap, int M) {
    V->slotmap = malloc(sizeof(int32_t) * NPOS);
    for (int i = 0; i < NPOS; i++) V->slotmap[i] = -1;
    V->cap = cap;
    V->cpos = malloc(sizeof(int32_t) * cap); V->npos = malloc(sizeof(int32_t) * cap);
    V->cs = malloc(sizeof(int16_t) * (size_t)cap * M); V->ns = malloc(sizeof(int16_t) * (size_t)cap * M);
}

/* precomputed per-pattern target offsets given digit wrap pattern.
 * position index z = w*26 + b. */
static inline int step_pos(int z, int pat, const int *dg) {
    /* dg: digits z0..z4 */
    int d0 = dg[0] + (pat & 1), d1 = dg[1] + (pat >> 1 & 1), d2 = dg[2] + (pat >> 2 & 1),
        d3 = dg[3] + (pat >> 3 & 1), d4 = dg[4] + (pat >> 4 & 1);
    if (d0 == 26) d0 = 0; if (d1 == 26) d1 = 0; if (d2 == 26) d2 = 0; if (d3 == 26) d3 = 0; if (d4 == 26) d4 = 0;
    (void)z;
    return (((d0 * 26 + d1) * 26 + d2) * 26 + d3) * 26 + d4;
}
static inline int bm_test(const uint32_t *X, int z) { return X[z / 26] >> (z % 26) & 1; }

/* Run Viterbi. start nodes: all of B[0] (score 0). Returns number of end nodes;
 * end nodes and their scores left in V->cpos / V->cs. If keep_back != NULL,
 * stores per layer node lists + backpointer pattern for path recovery. */
typedef struct { int32_t *pos; uint8_t *bp; int n; } layer_rec_t;

static int viterbi(const uint32_t *B, int n, const lanes_t *LN, vwork_t *V, layer_rec_t *rec, int rec_lane) {
    int M = LN->M;
    int nc = 0;
    const uint32_t *B0 = B;
    for (int w = 0; w < NW; w++) {
        uint32_t x = B0[w];
        while (x) {
            int b = __builtin_ctz(x); x &= x - 1;
            if (nc >= V->cap) { fprintf(stderr, "cap\n"); exit(1); }
            V->cpos[nc] = w * 26 + b;
            memset(V->cs + (size_t)nc * M, 0, M * 2);
            nc++;
        }
    }
    if (rec) {
        rec[0].n = nc; rec[0].pos = malloc(4 * (size_t)nc); memcpy(rec[0].pos, V->cpos, 4 * (size_t)nc);
        rec[0].bp = NULL;
    }
    V->nodes = nc; V->edges = 0;
    for (int t = 0; t + 1 < n; t++) {
        const uint32_t *Bn = B + (size_t)(t + 1) * NW;
        int nn = 0;
        uint8_t *bp = NULL; int bpcap = 0;
        if (rec) { bpcap = V->cap; bp = malloc(bpcap); }
        for (int i = 0; i < nc; i++) {
            int z = V->cpos[i];
            int dg[5]; int q = z; dg[4] = q % 26; q /= 26; dg[3] = q % 26; q /= 26; dg[2] = q % 26; q /= 26; dg[1] = q % 26; dg[0] = q / 26;
            const int16_t *src = V->cs + (size_t)i * M;
            for (int k = 0; k < 30; k++) {
                int pat = PATS[k];
                int y = step_pos(z, pat, dg);
                if (!bm_test(Bn, y)) continue;
                V->edges++;
                int s = V->slotmap[y];
                if (s < 0) {
                    s = nn++;
                    if (nn > V->cap) { fprintf(stderr, "cap2\n"); exit(1); }
                    V->slotmap[y] = s; V->npos[s] = y;
                    int16_t *dst = V->ns + (size_t)s * M;
                    for (int l = 0; l < M; l++) dst[l] = src[l] + LN->W[pat][l];
                    if (bp) bp[s] = pat;
                } else {
                    int16_t *dst = V->ns + (size_t)s * M;
                    if (bp) {
                        int16_t c = src[rec_lane] + LN->W[pat][rec_lane];
                        if (c > dst[rec_lane]) bp[s] = pat;
                    }
                    for (int l = 0; l < M; l++) { int16_t c = src[l] + LN->W[pat][l]; if (c > dst[l]) dst[l] = c; }
                }
            }
        }
        for (int s = 0; s < nn; s++) V->slotmap[V->npos[s]] = -1;
        int32_t *tp = V->cpos; V->cpos = V->npos; V->npos = tp;
        int16_t *ts = V->cs; V->cs = V->ns; V->ns = ts;
        nc = nn; V->nodes += nc;
        if (rec) { rec[t + 1].n = nc; rec[t + 1].pos = malloc(4 * (size_t)(nc ? nc : 1)); memcpy(rec[t + 1].pos, V->cpos, 4 * (size_t)nc); rec[t + 1].bp = bp; }
        if (nc == 0) break;
    }
    return nc;
}
#endif

/* ---- single-lane fast Viterbi (int32 scores) ---- */
typedef struct {
    int32_t *slotmap;            /* NPOS, -1 = absent */
    int32_t *cpos, *npos, *cs, *ns;
    int cap;
    long nodes, edges;
} v1work_t;
static void v1work_init(v1work_t *V, int cap) {
    V->slotmap = malloc(sizeof(int32_t) * NPOS);
    for (int i = 0; i < NPOS; i++) V->slotmap[i] = -1;
    V->cap = cap;
    V->cpos = malloc(4 * (size_t)cap); V->npos = malloc(4 * (size_t)cap);
    V->cs = malloc(4 * (size_t)cap); V->ns = malloc(4 * (size_t)cap);
}
/* per-pattern position delta tables: for a position z with digit-at-25 mask wm (bit i: digit i == 25)
 * the step target is z + DELTA[pat] - wrapfix. We precompute digit increments. */
static const int POSW[5] = {456976, 17576, 676, 26, 1};
static inline int dig25mask(int z) {
    int m = 0, q = z;
    if (q % 26 == 25) m |= 16; q /= 26;
    if (q % 26 == 25) m |= 8; q /= 26;
    if (q % 26 == 25) m |= 4; q /= 26;
    if (q % 26 == 25) m |= 2; q /= 26;
    if (q == 25) m |= 1;
    return m;
}
static int STEPD[32][32]; /* [pat][wrapmask] -> delta */
static void init_stepd(void) {
    for (int p = 0; p < 32; p++) for (int wm = 0; wm < 32; wm++) {
        int d = 0;
        for (int i = 0; i < 5; i++) if (p >> i & 1) d += (wm >> i & 1) ? -25 * POSW[i] : POSW[i];
        STEPD[p][wm] = d;
    }
}
/* W1[pat]: int weight. Starts: all nodes of B[0] with score 0. Returns #end nodes. */
static int viterbi1(const uint32_t *B, int n, const int *W1, v1work_t *V) {
    int nc = 0;
    for (int w = 0; w < NW; w++) {
        uint32_t x = B[w];
        while (x) { int b = __builtin_ctz(x); x &= x - 1; V->cpos[nc] = w * 26 + b; V->cs[nc] = 0; nc++; }
    }
    V->nodes = nc; V->edges = 0;
    for (int t = 0; t + 1 < n; t++) {
        const uint32_t *Bn = B + (size_t)(t + 1) * NW;
        int nn = 0;
        for (int i = 0; i < nc; i++) {
            int z = V->cpos[i], sc = V->cs[i];
            int wm = dig25mask(z);
            for (int k = 0; k < 30; k++) {
                int pat = PATS[k];
                int y = z + STEPD[pat][wm & pat];
                if (!(Bn[y / 26] >> (y % 26) & 1)) continue;
                int c = sc + W1[pat];
                int s = V->slotmap[y];
                if (s < 0) { s = nn++; V->slotmap[y] = s; V->npos[s] = y; V->ns[s] = c; }
                else if (c > V->ns[s]) V->ns[s] = c;
            }
        }
        V->edges += nn;
        for (int s = 0; s < nn; s++) V->slotmap[V->npos[s]] = -1;
        int32_t *tp = V->cpos; V->cpos = V->npos; V->npos = tp;
        tp = V->cs; V->cs = V->ns; V->ns = tp;
        nc = nn; V->nodes += nc;
        if (!nc) break;
    }
    return nc;
}
