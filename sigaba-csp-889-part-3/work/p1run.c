/* p1run: phase 1 over all 967,680 cipher-bank configurations (5 of 10 rotors,
 * ordered, x 32 orientations). For each configuration: layer bitmaps for the
 * 100 known plaintext letters, backward pruning, 32-lane Viterbi.
 * Output (one line per config): cfg score(x8) lane endpos ends nodes
 * usage: p1run lanesfile from to threads outfile [ciphertext plaintext]
 */
#include "phase1.h"
#include <pthread.h>
#include <sys/time.h>

#define ML 32
static double now(void) { struct timeval tv; gettimeofday(&tv, 0); return tv.tv_sec + tv.tv_usec * 1e-6; }
static const double SCALE = 8.0;
static int16_t LW[32][ML];          /* lane weights [mask][lane] */
static int NL = 0;
static int N = 100;
static int P[MAXN], C[MAXN];
static int TUP[30240][5];
static int ntup = 0;

static void load_lanes(const char *fn) {
    FILE *f = fopen(fn, "r"); double v[32];
    while (NL < ML) {
        int ok = 1; for (int S = 0; S < 32; S++) if (fscanf(f, "%lf", &v[S]) != 1) { ok = 0; break; }
        if (!ok) break;
        for (int S = 0; S < 32; S++) LW[S][NL] = (S == 0 || S == 31) ? -8000 : (int16_t)lrint(v[S] > 0 && log(v[S] * 30) > -10 ? SCALE * log(v[S] * 30) : -10 * SCALE);
        NL++;
    }
    fclose(f);
    if (NL != ML) { fprintf(stderr, "need %d lanes, got %d\n", ML, NL); exit(1); }
}
static void cfg_from_index(long idx, cfg_t *c) {
    int tu = (int)(idx / 32), o = (int)(idx % 32);
    for (int i = 0; i < 5; i++) { c->r[i] = TUP[tu][i]; c->rev[i] = o >> i & 1; }
}

/* ---- per-thread state ---- */
typedef struct {
    uint32_t *B;           /* N * NW */
    uint32_t *tmp;
    /* viterbi */
    int32_t *cpos, *npos; uint8_t *cwm, *nwm;
    int16_t *cs, *ns;
    int32_t *hkey, *hval; int hmask;
    uint32_t *rk, *rk2; int32_t *ord, *ord2;
    int cap;
} th_t;

/* closure over slots 4,3,2,1 (predecessor direction); slot 0 is applied in the fill loop */
static void closure_fast(uint32_t *T) {
    uint32_t blk[676];
    for (int b0 = 0; b0 < NW; b0 += 676) {
        uint32_t *x = T + b0;
        for (int i = 0; i < 676; i++) { uint32_t v = x[i]; blk[i] = v | rotr26(v); }      /* slot 4 */
        for (int r = 0; r < 26; r++) {                                                      /* slot 3 */
            uint32_t *q = blk + r * 26; uint32_t f = q[0];
            for (int d = 0; d < 25; d++) q[d] |= q[d + 1];
            q[25] |= f;
        }
        uint32_t first[26]; memcpy(first, blk, sizeof first);                              /* slot 2 */
        for (int d = 0; d < 25; d++) { uint32_t *q = blk + d * 26, *q2 = q + 26; for (int i = 0; i < 26; i++) q[i] |= q2[i]; }
        { uint32_t *q = blk + 25 * 26; for (int i = 0; i < 26; i++) q[i] |= first[i]; }
        memcpy(x, blk, sizeof blk);
    }
    close_slot(T, 1, -1);
}
/* build all layers fused with backward pruning */
static void build_B(const cfg_t *c, th_t *T) {
    /* per-config tables */
    static __thread uint8_t u01[26][676];   /* [P letter][z0*26+z1] */
    static __thread uint8_t T2[26][26], T3[26][26];
    static __thread uint32_t M4[26][26];    /* [C letter][letter] -> mask of z4 */
    for (int p = 0; p < 26; p++)
        for (int z0 = 0; z0 < 26; z0++) {
            int a = sg_l2r(c->r[0], c->rev[0], z2p(c->rev[0], z0), p);
            for (int z1 = 0; z1 < 26; z1++) u01[p][z0 * 26 + z1] = sg_l2r(c->r[1], c->rev[1], z2p(c->rev[1], z1), a);
        }
    for (int z = 0; z < 26; z++)
        for (int x = 0; x < 26; x++) {
            T2[z][x] = sg_l2r(c->r[2], c->rev[2], z2p(c->rev[2], z), x);
            T3[z][x] = sg_l2r(c->r[3], c->rev[3], z2p(c->rev[3], z), x);
        }
    memset(M4, 0, sizeof M4);
    for (int cc = 0; cc < 26; cc++)
        for (int z4 = 0; z4 < 26; z4++) M4[cc][sg_r2l(c->r[4], c->rev[4], z2p(c->rev[4], z4), cc)] |= 1u << z4;
    /* T3M[c][z3][y] = M4[c][T3[z3][y]] per layer letter c: build per layer on the fly */
    uint32_t T3M[26][26];
    for (int t = N - 1; t >= 0; t--) {
        uint32_t *bt = T->B + (size_t)t * NW;
        const uint8_t *u = u01[P[t]];
        for (int y = 0; y < 26; y++) for (int z3 = 0; z3 < 26; z3++) T3M[y][z3] = M4[C[t]][T3[z3][y]];
        if (t == N - 1) {
            uint32_t *o = bt;
            for (int ab = 0; ab < 676; ab++) { int uu = u[ab];
                for (int z2 = 0; z2 < 26; z2++) { const uint32_t *row = T3M[T2[z2][uu]]; for (int z3 = 0; z3 < 26; z3++) *o++ = row[z3]; } }
        } else {
            memcpy(T->tmp, bt + NW, NW * 4);
            closure_fast(T->tmp);
            uint32_t *o = bt; const uint32_t *q = T->tmp;
            for (int ab = 0; ab < 676; ab++) { int uu = u[ab];
                const uint32_t *q2 = (ab / 26 == 25) ? q - 25 * 17576 : q + 17576;   /* slot 0 successor (wrap) */
                for (int z2 = 0; z2 < 26; z2++) { const uint32_t *row = T3M[T2[z2][uu]]; for (int z3 = 0; z3 < 26; z3++) { *o++ = row[z3] & (*q++ | *q2++); } } }
        }
    }
}

/* word offsets for slot0..3 subsets with wrap: OFF[sub][wrapmask&sub] */
static int OFFW[16][16];
static uint8_t WWM[NW];
static int OFFW_WM[16][16];  /* [wrapmask][sub] */   /* digit-25 mask of slots 0..3 for word w */
static void init_off(void) {
    for (int w = 0; w < NW; w++) WWM[w] = (w / 17576 == 25) | (w / 676 % 26 == 25) << 1 | (w / 26 % 26 == 25) << 2 | (w % 26 == 25) << 3;
    const int SW[4] = {17576, 676, 26, 1};
    for (int s = 0; s < 16; s++) for (int wm = 0; wm < 16; wm++) {
        int d = 0; for (int i = 0; i < 4; i++) if (s >> i & 1) d += (wm >> i & 1) ? -25 * SW[i] : SW[i];
        OFFW[s][wm] = d;
    }
    for (int wm = 0; wm < 16; wm++) for (int s2 = 0; s2 < 16; s2++) OFFW_WM[wm][s2] = OFFW[s2][wm & s2];
}
static inline uint32_t hsh(int32_t k) { return (uint32_t)k * 2654435761u; }

typedef struct { int best, lane, endpos, ends; long nodes; int16_t lmax[ML]; } res_t;
/* sort indices 0..n-1 by key (24-bit) into T->ord */
static void rsort(th_t *T, const int32_t *key, int n) {
    uint32_t *k1 = T->rk, *k2 = T->rk2; int32_t *o1 = T->ord, *o2 = T->ord2;
    for (int i = 0; i < n; i++) { k1[i] = (uint32_t)key[i]; o1[i] = i; }
    for (int sh = 0; sh < 24; sh += 8) {
        int cnt[257] = {0};
        for (int i = 0; i < n; i++) cnt[((k1[i] >> sh) & 255) + 1]++;
        for (int i = 0; i < 256; i++) cnt[i + 1] += cnt[i];
        for (int i = 0; i < n; i++) { int d = cnt[(k1[i] >> sh) & 255]++; k2[d] = k1[i]; o2[d] = o1[i]; }
        uint32_t *tk = k1; k1 = k2; k2 = tk; int32_t *to = o1; o1 = o2; o2 = to;
    }
    if (o1 != T->ord) memcpy(T->ord, o1, 4 * (size_t)n);
}

static void viterbi_run(th_t *T, res_t *R) {
    int nc = 0;
    const uint32_t *B0 = T->B;
    for (int w = 0; w < NW; w++) { uint32_t x = B0[w];
        while (x) { int b = __builtin_ctz(x); x &= x - 1;
            int d3 = w % 26, d2 = w / 26 % 26, d1 = w / 676 % 26, d0 = w / 17576;
            (void)d0; (void)d1; (void)d2; (void)d3;
            T->cpos[nc] = w << 5 | b;
            memset(T->cs + (size_t)nc * ML, 0, ML * 2); nc++; } }
    long nodes = nc;
    for (int t = 0; t + 1 < N && nc; t++) {
        const uint32_t *Bn = T->B + (size_t)(t + 1) * NW;
        int nn = 0;
        if (t > 0) rsort(T, T->cpos, nc); else for (int i = 0; i < nc; i++) T->ord[i] = i;
        for (int ii = 0; ii < nc; ii++) {
            int i = T->ord[ii];
            int z = T->cpos[i], w = z >> 5, b = z & 31, wm = WWM[w];
            const int16_t *src = T->cs + (size_t)i * ML;
            int b1 = b == 25 ? 0 : b + 1;
            uint32_t hits = 0;
            const int *offw = OFFW_WM[wm];
            for (int sub = 0; sub < 16; sub++) {
                uint32_t wd = Bn[w + offw[sub]];
                hits |= ((wd >> b) & 1u) << sub;
                hits |= ((wd >> b1) & 1u) << (sub + 16);
            }
            hits &= 0x7FFFFFFEu;
            while (hits) {
                int pat = __builtin_ctz(hits); hits &= hits - 1;
                {
                    int w2 = w + offw[pat & 15], bb = (pat >> 4) ? b1 : b;
                    int y = w2 << 5 | bb;
                    /* hash lookup */
                    uint32_t h = hsh(y) & T->hmask;
                    while (T->hkey[h] != -1 && T->hkey[h] != y) h = (h + 1) & T->hmask;
                    int16_t *dst;
                    const int16_t *wl = LW[pat];
                    if (T->hkey[h] == -1) {
                        T->hkey[h] = y; T->hval[h] = nn;
                        T->npos[nn] = y;
                        dst = T->ns + (size_t)nn * ML;
                        for (int l = 0; l < ML; l++) dst[l] = src[l] + wl[l];
                        nn++;
                        if (nn > (T->hmask >> 1)) { fprintf(stderr, "hash too full\n"); exit(1); }
                    } else {
                        dst = T->ns + (size_t)T->hval[h] * ML;
                        for (int l = 0; l < ML; l++) { int16_t v = src[l] + wl[l]; dst[l] = v > dst[l] ? v : dst[l]; }
                    }
                }
            }
        }
        /* clear hash, compute wrap masks */
        for (int s = 0; s < nn; s++) {
            int y = T->npos[s];
            uint32_t h = hsh(y) & T->hmask;
            while (T->hkey[h] != y) h = (h + 1) & T->hmask;
            T->hkey[h] = -1;
        }
        /* rehash-safe clear: linear probing deletion by marking -1 can break chains for remaining keys,
           but we delete ALL keys, so any order is fine as long as lookups above finish first */
        int32_t *tp = T->cpos; T->cpos = T->npos; T->npos = tp;
        int16_t *ts = T->cs; T->cs = T->ns; T->ns = ts;
        nc = nn; nodes += nc;
#ifdef PROF2
        { int mx=-1<<29, cntneg=0; for (int i=0;i<nn;i++){ int b=-1<<29; for(int l=0;l<ML;l++){int v=T->cs[(size_t)i*ML+l]; if(v>b)b=v;} if(b>mx)mx=b; if(b<0)cntneg++; }
          if ((t+1)%5==0) fprintf(stderr,"t=%d nodes %d max %.1f frac<0 %.2f\n", t+1, nn, mx/8.0, nn?(double)cntneg/nn:0); }
#endif
        if (nn > T->cap) { fprintf(stderr, "cap overflow\n"); exit(1); }
    }
    R->best = -(1 << 30); R->lane = -1; R->endpos = -1; R->ends = nc; R->nodes = nodes;
    for (int l = 0; l < ML; l++) R->lmax[l] = -32000;
    for (int i = 0; i < nc; i++) for (int l = 0; l < ML; l++) { int16_t v = T->cs[(size_t)i * ML + l]; if (v > R->lmax[l]) R->lmax[l] = v; }
    for (int i = 0; i < nc; i++) for (int l = 0; l < ML; l++) { int v = T->cs[(size_t)i * ML + l]; if (v > R->best) { R->best = v; R->lane = l; R->endpos = (T->cpos[i] >> 5) * 26 + (T->cpos[i] & 31); } }
}

static long from_, to_; static volatile long nextc; static int NT;
static FILE *OUT, *OUTB; static pthread_mutex_t mu = PTHREAD_MUTEX_INITIALIZER;
static double tstart;

static void *worker(void *arg) {
    (void)arg;
    th_t T;
    T.B = malloc((size_t)N * NW * 4); T.tmp = malloc(NW * 4);
    T.cap = 1 << 20;
    T.cpos = malloc(4 * (size_t)T.cap); T.npos = malloc(4 * (size_t)T.cap);
    T.cwm = malloc(T.cap); T.nwm = malloc(T.cap);
    T.cs = malloc(2 * (size_t)T.cap * ML); T.ns = malloc(2 * (size_t)T.cap * ML);
    T.hmask = (1 << 18) - 1; T.hkey = malloc(4 * (size_t)(T.hmask + 1)); T.hval = malloc(4 * (size_t)(T.hmask + 1));
    for (int i = 0; i <= T.hmask; i++) T.hkey[i] = -1;
    T.rk = malloc(4 * (size_t)T.cap); T.rk2 = malloc(4 * (size_t)T.cap); T.ord = malloc(4 * (size_t)T.cap); T.ord2 = malloc(4 * (size_t)T.cap);
    char buf[1 << 16]; int bl = 0;
    struct { int32_t cfg; int16_t lm[ML]; } rec[32];
    for (;;) {
        long c0;
        pthread_mutex_lock(&mu); c0 = nextc; nextc += 32; pthread_mutex_unlock(&mu);
        if (c0 >= to_) break;
        long c1 = c0 + 32 < to_ ? c0 + 32 : to_;
        bl = 0;
        for (long ci = c0; ci < c1; ci++) {
            cfg_t c; cfg_from_index(ci, &c);
            double q0 = now();
            build_B(&c, &T);
            double q1 = now();
            res_t R; viterbi_run(&T, &R);
            double q2 = now();
#ifdef PROF
            fprintf(stderr, "prof build %.3f vit %.3f nodes %ld\n", q1 - q0, q2 - q1, R.nodes);
#endif
            (void)q0; (void)q1; (void)q2;
            bl += snprintf(buf + bl, sizeof buf - bl, "%ld %d %d %d %d %ld\n", ci, R.best, R.lane, R.endpos, R.ends, R.nodes);
            rec[ci - c0].cfg = (int32_t)ci; memcpy(rec[ci - c0].lm, R.lmax, sizeof R.lmax);
        }
        pthread_mutex_lock(&mu);
        fwrite(buf, 1, bl, OUT); fflush(OUT);
        fwrite(rec, sizeof rec[0], c1 - c0, OUTB); fflush(OUTB);
        if ((c0 / 32) % 200 == 0) { double el = now() - tstart; fprintf(stderr, "cfg %ld  %.0fs  %.1f cfg/s\n", c0, el, (c0 - from_) / el); }
        pthread_mutex_unlock(&mu);
    }
    return NULL;
}
int main(int argc, char **argv) {
    if (argc < 6) { fprintf(stderr, "usage: p1run lanes from to threads out [CT PT]\n"); return 1; }
    sg_init(); init_pats(); init_off();
    load_lanes(argv[1]); from_ = atol(argv[2]); to_ = atol(argv[3]); NT = atoi(argv[4]);
    const char *CT = argc > 6 ? argv[6] : "LODNXDIGHNEDXZWJNSUKVDCMPICFHDDYFGJVNBRISOSOYRNGYDEPWGHECWTHJFDCATWLYBGHXILSCPFWNBTMSGITTDYCITTEPUJDRLKYZH";
    const char *PT = argc > 7 ? argv[7] : "WHENUSINGACIPHERTHEORIGINALINFORMATIONISKNOWNASPLAINTEXTANDTHEENCRYPTEDFORMASCIPHERTEXTTHECIPHERTEXT";
    N = sg_str2v(PT, P); if (sg_str2v(CT, C) < N) { fprintf(stderr, "ct too short\n"); return 1; }
    for (int a = 0; a < 10; a++) for (int b = 0; b < 10; b++) for (int c = 0; c < 10; c++) for (int d = 0; d < 10; d++) for (int e = 0; e < 10; e++) {
        if (a == b || a == c || a == d || a == e || b == c || b == d || b == e || c == d || c == e || d == e) continue;
        TUP[ntup][0] = a; TUP[ntup][1] = b; TUP[ntup][2] = c; TUP[ntup][3] = d; TUP[ntup][4] = e; ntup++;
    }
    OUT = fopen(argv[5], "a");
    { char fn[1024]; snprintf(fn, sizeof fn, "%s.lanes.bin", argv[5]); OUTB = fopen(fn, "ab"); }
    nextc = from_; tstart = now();
    pthread_t th[64];
    for (int i = 0; i < NT; i++) pthread_create(&th[i], NULL, worker, NULL);
    for (int i = 0; i < NT; i++) pthread_join(th[i], NULL);
    fclose(OUT);
    fprintf(stderr, "done %.0fs\n", now() - tstart);
    return 0;
}
