/* Phase 1 engine: cipher-rotor DAG (Stamp & Chan / Lasry style) with
 * bit-parallel layer bitmaps and a multi-lane Viterbi path scorer.
 *
 * Coordinates: for cipher slot i the internal coordinate z_i = p (reversed
 * rotor) or -p (normal rotor) mod 26, so a step is always z_i += 1.
 * Bitmap layout: word w = ((z0*26+z1)*26+z2)*26+z3, bit z4.
 */
#ifndef PHASE1_H
#define PHASE1_H
#include "sigaba.h"
#include <stdint.h>
#include <math.h>

#define NW 456976          /* 26^4 words */
#define NPOS 11881376      /* 26^5 positions */
#define MASK26 0x3FFFFFFu
#define MAXN 200

typedef struct { int r[5], rev[5]; } cfg_t;

static const int STRIDE[4] = {17576, 676, 26, 1};
static int PATS[30];        /* the 30 legal CSP-889 stepping masks (bit i = slot i) */
static void init_pats(void) {
    int k = 0;
    for (int m = 1; m < 31; m++) PATS[k++] = m;
}
static inline int z2p(int rev, int z) { return rev ? z : (26 - z) % 26; }

/* Layer bitmap L_t: positions z with encrypt_z(P_t) == C_t */
static void build_layer(const cfg_t *c, int P, int C, uint32_t *L) {
    static __thread int u01[676];
    static __thread uint32_t M4[26];
    static __thread int T2[26][26], T3[26][26];
    for (int z0 = 0; z0 < 26; z0++) {
        int a = sg_l2r(c->r[0], c->rev[0], z2p(c->rev[0], z0), P);
        for (int z1 = 0; z1 < 26; z1++) u01[z0 * 26 + z1] = sg_l2r(c->r[1], c->rev[1], z2p(c->rev[1], z1), a);
    }
    for (int z = 0; z < 26; z++)
        for (int x = 0; x < 26; x++) {
            T2[z][x] = sg_l2r(c->r[2], c->rev[2], z2p(c->rev[2], z), x);
            T3[z][x] = sg_l2r(c->r[3], c->rev[3], z2p(c->rev[3], z), x);
        }
    memset(M4, 0, sizeof M4);
    for (int z4 = 0; z4 < 26; z4++) M4[sg_r2l(c->r[4], c->rev[4], z2p(c->rev[4], z4), C)] |= 1u << z4;
    uint32_t *o = L;
    for (int ab = 0; ab < 676; ab++) {
        int u = u01[ab];
        for (int z2 = 0; z2 < 26; z2++) {
            int y = T2[z2][u];
            for (int z3 = 0; z3 < 26; z3++) *o++ = M4[T3[z3][y]];
        }
    }
}

static inline uint32_t rotr26(uint32_t x) { return (x >> 1) | ((x & 1u) << 25); }
static inline uint32_t rotl26(uint32_t x) { return ((x << 1) & MASK26) | (x >> 25); }

/* T |= shift(T) along slot k by dir (-1: T(z) |= T(z+e_k), i.e. predecessor closure;
 * +1: T(z) |= T(z-e_k), successor closure) */
static void close_slot(uint32_t *T, int k, int dir) {
    if (k == 4) {
        if (dir < 0) for (int w = 0; w < NW; w++) T[w] |= rotr26(T[w]);
        else for (int w = 0; w < NW; w++) T[w] |= rotl26(T[w]);
        return;
    }
    int s = STRIDE[k], blk = 26 * s, nb = NW / blk;
    static __thread uint32_t save[17576];
    for (int b = 0; b < nb; b++) {
        uint32_t *base = T + (size_t)b * blk;
        if (dir < 0) {
            memcpy(save, base, s * 4);
            for (int d = 0; d < 25; d++) {
                uint32_t *x = base + d * s, *y = x + s;
                for (int i = 0; i < s; i++) x[i] |= y[i];
            }
            uint32_t *x = base + 25 * s;
            for (int i = 0; i < s; i++) x[i] |= save[i];
        } else {
            memcpy(save, base + 25 * s, s * 4);
            for (int d = 25; d > 0; d--) {
                uint32_t *x = base + d * s, *y = x - s;
                for (int i = 0; i < s; i++) x[i] |= y[i];
            }
            for (int i = 0; i < s; i++) base[i] |= save[i];
        }
    }
}
/* closure over all 32 subsets (superset of the 30 legal patterns) */
static void closure(uint32_t *T, int dir) {
    for (int k = 4; k >= 0; k--) close_slot(T, k, dir);
}
static int popcnt_bm(const uint32_t *X) {
    long s = 0;
    for (int w = 0; w < NW; w++) s += __builtin_popcount(X[w]);
    return (int)s;
}

/* Backward pruning: B[t] = L[t] & Pre(B[t+1]) (superset closure). B[n-1]=L[n-1].
 * L and B are n*NW arrays; B may alias L. */
static void backward(uint32_t *L, uint32_t *B, int n, uint32_t *tmp) {
    if (B != L) memcpy(B + (size_t)(n - 1) * NW, L + (size_t)(n - 1) * NW, NW * 4);
    for (int t = n - 2; t >= 0; t--) {
        memcpy(tmp, B + (size_t)(t + 1) * NW, NW * 4);
        closure(tmp, -1);
        uint32_t *bt = B + (size_t)t * NW, *lt = L + (size_t)t * NW;
        for (int w = 0; w < NW; w++) bt[w] = lt[w] & tmp[w];
    }
}

/* digit helpers */
static inline void w2d(int w, int *d) { d[3] = w % 26; w /= 26; d[2] = w % 26; w /= 26; d[1] = w % 26; d[0] = w / 26; }
static inline int d2w(const int *d) { return ((d[0] * 26 + d[1]) * 26 + d[2]) * 26 + d[3]; }
#endif
