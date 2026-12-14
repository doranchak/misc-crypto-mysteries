/* test2: end-to-end check of phase 1 + phase 2 on a simulated key.
 * usage: test2 seed lanesfile delta */
#include "phase2.h"
#include <sys/time.h>
static double now(void) { struct timeval tv; gettimeofday(&tv, 0); return tv.tv_sec + tv.tv_usec * 1e-6; }
typedef struct { uint64_t s; } rng_t;
static uint32_t rnd(rng_t *r) { r->s ^= r->s << 13; r->s ^= r->s >> 7; r->s ^= r->s << 17; return (uint32_t)(r->s >> 11); }
static void rshuf(rng_t *r, int *a, int n) { for (int i = n - 1; i > 0; i--) { int j = rnd(r) % (i + 1); int t = a[i]; a[i] = a[j]; a[j] = t; } }
static const double SCALE = 8.0;
static lanes_t LN;
static void load_lanes(const char *fn) {
    FILE *f = fopen(fn, "r"); double v[32]; int M = 0;
    while (M < MAXLANES) {
        int ok = 1; for (int S = 0; S < 32; S++) if (fscanf(f, "%lf", &v[S]) != 1) { ok = 0; break; }
        if (!ok) break;
        for (int S = 0; S < 32; S++) LN.W[S][M] = (S == 0 || S == 31) ? -8000 : (int16_t)lrint(v[S] > 0 && log(v[S] * 30) > -10 ? SCALE * log(v[S] * 30) : -10 * SCALE);
        M++;
    }
    LN.M = M; fclose(f);
}
static void make_key(int seed, sg_key *K) {
    rng_t r = {88172645463325252ull ^ (uint64_t)seed * 0x9E3779B97F4A7C15ull};
    for (int i = 0; i < 10; i++) rnd(&r);
    K->model = 889;
    int perm[10]; for (int i = 0; i < 10; i++) perm[i] = i; rshuf(&r, perm, 10);
    int ip[5] = {0, 1, 2, 3, 4}; rshuf(&r, ip, 5);
    for (int i = 0; i < 5; i++) {
        K->cr[i] = perm[i]; K->crev[i] = rnd(&r) & 1; K->cp[i] = rnd(&r) % 26;
        K->kr[i] = perm[5 + i]; K->krev[i] = rnd(&r) & 1; K->kp[i] = rnd(&r) % 26;
        K->ir[i] = ip[i]; K->ip[i] = rnd(&r) % 10;
    }
}
static sg_key TK; static int found_true = 0;
static void cb(const rctl_t *r, void *ud) {
    (void)ud;
    int istrue = r->r4 == TK.kr[4] && r->v4 == TK.krev[4] && r->p4 == TK.kp[4] && r->r3 == TK.kr[3] && r->v3 == TK.krev[3] &&
                 r->p3 == TK.kp[3] && r->r2 == TK.kr[2] && r->v2 == TK.krev[2] && r->p2 == TK.kp[2];
    if (istrue) found_true = 1;
    printf("  survivor r4=%d%c%c r3=%d%c%c r2=%d%c%c %s\n", r->r4, r->v4 ? 'R' : 'N', 'A' + r->p4, r->r3, r->v3 ? 'R' : 'N', 'A' + r->p3,
           r->r2, r->v2 ? 'R' : 'N', 'A' + r->p2, istrue ? "TRUE" : "");
}
int main(int argc, char **argv) {
    sg_init(); init_pats(); init_stepd();
    int seed = atoi(argv[1]); load_lanes(argv[2]); int delta = (int)(atof(argv[3]) * SCALE);
    const char *PT = "WHENUSINGACIPHERTHEORIGINALINFORMATIONISKNOWNASPLAINTEXTANDTHEENCRYPTEDFORMASCIPHERTEXTTHECIPHERTEXT";
    int n = 100, P[MAXN], C[MAXN], st[MAXN];
    sg_str2v(PT, P);
    make_key(seed, &TK);
    char ks[64]; sg_key_str(&TK, ks);
    sg_crypt(&TK, 0, P, C, n, st);
    printf("key %s\n", ks);
    cfg_t c; for (int i = 0; i < 5; i++) { c.r[i] = TK.cr[i]; c.rev[i] = TK.crev[i]; }
    int z[5], tz[MAXN]; for (int i = 0; i < 5; i++) z[i] = TK.crev[i] ? TK.cp[i] : (26 - TK.cp[i]) % 26;
    for (int t = 0; t < n; t++) { tz[t] = (((z[0] * 26 + z[1]) * 26 + z[2]) * 26 + z[3]) * 26 + z[4]; for (int i = 0; i < 5; i++) if (st[t] >> i & 1) z[i] = (z[i] + 1) % 26; }
    uint32_t *L = malloc((size_t)n * NW * 4), *tmp = malloc(NW * 4);
    double t0 = now();
    for (int t = 0; t < n; t++) build_layer(&c, P[t], C[t], L + (size_t)t * NW);
    backward(L, L, n, tmp);
    vwork_t V; vwork_init(&V, 3000000, LN.M);
    int ne = viterbi(L, n, &LN, &V, NULL, 0);
    int bi = -1, bl = 0, bsc = -1 << 30;
    for (int i = 0; i < ne; i++) for (int l = 0; l < LN.M; l++) if (V.cs[(size_t)i * LN.M + l] > bsc) { bsc = V.cs[(size_t)i * LN.M + l]; bi = i; bl = l; }
    int32_t e = V.cpos[bi];
    printf("phase1 %.2fs: best end %d (true end %d) lane %d score %.2f\n", now() - t0, e, tz[n - 1], bl, bsc / SCALE);
    int W1[32]; for (int S = 0; S < 32; S++) W1[S] = LN.W[S][bl];
    int gsc = 0; for (int t = 0; t + 1 < n; t++) gsc += W1[st[t]];
    printf("genuine path score in lane: %.2f\n", gsc / SCALE);
    sub_t G; t0 = now();
    sub_forward(L, n, W1, &G);
    int best = sub_backward(&G, W1, argc > 4 ? -1 : e, delta);
    int ingen = 1; for (int t = 0; t < n; t++) { int j = find_pos(G.pos[t], G.cnt[t], tz[t]); if (j < 0 || !G.in[t][j]) ingen = 0; }
    int amb = 0, maxa = 0; for (int t = 0; t + 1 < n; t++) { int k = __builtin_popcount(G.A[t]); if (k > 1) amb++; if (k > maxa) maxa = k; }
    printf("subgraph %.2fs: best %.2f genuine-in-subgraph %d; ambiguous steps %d max|A| %d; nodes/layer:", now() - t0, best / SCALE, ingen, amb, maxa);
    for (int t = 0; t < n; t += 10) printf(" %d", G.nsub[t]); printf("\n");
    int genA = 1; for (int t = 0; t + 1 < n; t++) if (!(G.A[t] >> st[t] & 1)) genA = 0;
    printf("genuine patterns all in A: %d\n", genA);
    int ctl[5]; for (int i = 0; i < 5; i++) ctl[i] = TK.kr[i];
    t0 = now(); long wk;
    long sv = relaxed_search(ctl, G.A, n - 1, cb, NULL, &wk);
    printf("relaxed search %.2fs: survivors %ld, avg steps %.2f, true found %d\n", now() - t0, sv, wk / 8436480.0, found_true);
    return 0;
}
