/* Experiment 3: as exp2, but with the multi-lane Viterbi (lane models read from a lanes file).
 * mode g: for seeds s0..s0+N-1, random key -> genuine path score, true-config max, rank of true end.
 * mode w: N random wrong configs against seed s0's ciphertext -> per-config max score.
 * usage: exp3 g|w s0 N threads lanesfile */
#include "viterbi.h"
#include <pthread.h>
#include <sys/time.h>

static double now(void) { struct timeval tv; gettimeofday(&tv, 0); return tv.tv_sec + tv.tv_usec * 1e-6; }
typedef struct { uint64_t s; } rng_t;
static uint32_t rnd(rng_t *r) { r->s ^= r->s << 13; r->s ^= r->s >> 7; r->s ^= r->s << 17; return (uint32_t)(r->s >> 11); }
static void rshuf(rng_t *r, int *a, int n) { for (int i = n - 1; i > 0; i--) { int j = rnd(r) % (i + 1); int t = a[i]; a[i] = a[j]; a[j] = t; } }

static int W1[32]; static lanes_t LN;
static const double SCALE = 8.0;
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
static void init_generic(void) {
    double fs[5] = {0, 0.011, 0.252, 0.568, 0.169}; int nk[5] = {0, 5, 10, 10, 5};
    for (int S = 0; S < 32; S++) {
        int k = __builtin_popcount(S);
        W1[S] = (S == 0 || S == 31) ? -10000 : (int)lrint(SCALE * log(fs[k] / nk[k] * 30));
    }
}
static const char *PT = "WHENUSINGACIPHERTHEORIGINALINFORMATIONISKNOWNASPLAINTEXTANDTHEENCRYPTEDFORMASCIPHERTEXTTHECIPHERTEXT";
static int N = 100;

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
static char mode; static int s0, NT, NJOB;
static volatile int nextjob = 0;
static pthread_mutex_t mu = PTHREAD_MUTEX_INITIALIZER;
static int P[MAXN], Cw[MAXN];

static void *worker(void *arg) {
    (void)arg;
    uint32_t *L = malloc((size_t)N * NW * 4), *tmp = malloc(NW * 4);
    vwork_t V; vwork_init(&V, 3000000, LN.M);
    for (;;) {
        pthread_mutex_lock(&mu); int j = nextjob++; pthread_mutex_unlock(&mu);
        if (j >= NJOB) break;
        double t0 = now();
        if (mode == 'g') {
            sg_key K; make_key(s0 + j, &K);
            int C[MAXN], st[MAXN]; sg_crypt(&K, 0, P, C, N, st);
            cfg_t c; for (int i = 0; i < 5; i++) { c.r[i] = K.cr[i]; c.rev[i] = K.crev[i]; }
            int z[5]; for (int i = 0; i < 5; i++) z[i] = K.crev[i] ? K.cp[i] : (26 - K.cp[i]) % 26;
            int gs = -1<<30; for (int l = 0; l < LN.M; l++) { int g = 0; for (int t = 0; t + 1 < N; t++) g += LN.W[st[t]][l]; if (g > gs) gs = g; }
            for (int t = 0; t < N - 1; t++) for (int i = 0; i < 5; i++) if (st[t] >> i & 1) z[i] = (z[i] + 1) % 26;
            int tend = (((z[0] * 26 + z[1]) * 26 + z[2]) * 26 + z[3]) * 26 + z[4];
            for (int t = 0; t < N; t++) build_layer(&c, P[t], C[t], L + (size_t)t * NW);
            backward(L, L, N, tmp);
            int ne = viterbi(L, N, &LN, &V, NULL, 0);
            int mx = -1 << 30, te = -1 << 30;
            int *bs = malloc(4 * (size_t)(ne + 1));
            for (int i = 0; i < ne; i++) { int b = -1 << 30; for (int l = 0; l < LN.M; l++) if (V.cs[(size_t)i * LN.M + l] > b) b = V.cs[(size_t)i * LN.M + l];
                bs[i] = b; if (b > mx) mx = b; if (V.cpos[i] == tend) te = b; }
            int rank = 0; for (int i = 0; i < ne; i++) if (bs[i] > te) rank++; free(bs);
            pthread_mutex_lock(&mu);
            printf("G %d genuine %.2f trueend %.2f cfgmax %.2f rank %d ends %d t %.2f\n", s0 + j, gs / SCALE, te / SCALE, mx / SCALE, rank, ne, now() - t0);
            fflush(stdout); pthread_mutex_unlock(&mu);
        } else {
            rng_t r = {0x1234567ull + (uint64_t)j * 0x9E3779B97F4A7C15ull}; for (int i = 0; i < 5; i++) rnd(&r);
            int pr[10]; for (int i = 0; i < 10; i++) pr[i] = i; rshuf(&r, pr, 10);
            cfg_t c; for (int i = 0; i < 5; i++) { c.r[i] = pr[i]; c.rev[i] = rnd(&r) & 1; }
            for (int t = 0; t < N; t++) build_layer(&c, P[t], Cw[t], L + (size_t)t * NW);
            backward(L, L, N, tmp);
            int ne = viterbi(L, N, &LN, &V, NULL, 0);
            int mx = -1 << 30, c15 = 0, c10 = 0;
            for (int i = 0; i < ne; i++) { int b = -1 << 30; for (int l = 0; l < LN.M; l++) if (V.cs[(size_t)i * LN.M + l] > b) b = V.cs[(size_t)i * LN.M + l];
                if (b > mx) mx = b; if (b >= 15 * SCALE) c15++; if (b >= 10 * SCALE) c10++; }
            pthread_mutex_lock(&mu);
            printf("W %d cfgmax %.2f ends %d n10 %d n15 %d nodes %ld t %.3f\n", j, mx / SCALE, ne, c10, c15, V.nodes, now() - t0);
            fflush(stdout); pthread_mutex_unlock(&mu);
        }
    }
    return NULL;
}
int main(int argc, char **argv) {
    sg_init(); init_pats(); init_stepd(); init_generic();
    load_lanes(argv[5]); mode = argv[1][0]; s0 = atoi(argv[2]); NJOB = atoi(argv[3]); NT = atoi(argv[4]);
    sg_str2v(PT, P);
    if (mode == 'w') {
        if (s0 == 0) sg_str2v("LODNXDIGHNEDXZWJNSUKVDCMPICFHDDYFGJVNBRISOSOYRNGYDEPWGHECWTHJFDCATWLYBGHXILSCPFWNBTMSGITTDYCITTEPUJDRLKYZH", Cw);
        else { sg_key K; make_key(s0, &K); sg_crypt(&K, 0, P, Cw, N, NULL); }
    }
    pthread_t th[64];
    for (int i = 0; i < NT; i++) pthread_create(&th[i], NULL, worker, NULL);
    for (int i = 0; i < NT; i++) pthread_join(th[i], NULL);
    return 0;
}
