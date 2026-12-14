/* Experiment 1: simulate a random CSP-889 key on the challenge plaintext
 * (first n letters), build the cipher DAG for the true configuration and for
 * random wrong configurations, and compare Viterbi lane scores.
 * usage: exp1 seed nwrong */
#include "viterbi.h"
#include <time.h>
#include <sys/time.h>

static double now(void) { struct timeval tv; gettimeofday(&tv, 0); return tv.tv_sec + tv.tv_usec * 1e-6; }
static uint64_t rs;
static uint32_t rnd(void) { rs ^= rs << 13; rs ^= rs >> 7; rs ^= rs << 17; return (uint32_t)(rs >> 11); }

/* model distribution over masks for index function m[0..9] -> magnet 0..4 */
static void model_dist(const int *m, double *D) {
    int grp[26]; for (int i = 0; i < 26; i++) grp[i] = SG_INDEX_IN_889[i];
    memset(D, 0, 32 * sizeof(double));
    for (int a = 0; a < 26; a++) for (int b = a + 1; b < 26; b++) for (int c = b + 1; c < 26; c++) for (int d = c + 1; d < 26; d++) {
        int S = 1 << m[grp[a]] | 1 << m[grp[b]] | 1 << m[grp[c]] | 1 << m[grp[d]];
        D[S] += 1.0 / 14950;
    }
}
static void key_model(const sg_key *K, int *m) {
    for (int i = 0; i < 10; i++) m[i] = SG_INDEX_OUT[sg_index_path(K, i)] - 1;
}
#define SCALE 8.0
static void set_lane_model(lanes_t *LN, int l, const double *D) {
    for (int S = 0; S < 32; S++) {
        double v = (S == 0 || S == 31 || D[S] <= 0) ? -100 : log(D[S] * 30);
        LN->W[S][l] = (int16_t)lrint(v * SCALE);
    }
}

int main(int argc, char **argv) {
    sg_init(); init_pats();
    int seed = argc > 1 ? atoi(argv[1]) : 1, nwrong = argc > 2 ? atoi(argv[2]) : 10;
    int n = argc > 3 ? atoi(argv[3]) : 100;
    rs = 88172645463325252ull ^ (uint64_t)seed * 0x9E3779B97F4A7C15ull;
    for (int i = 0; i < 10; i++) rnd();
    const char *PT = "WHENUSINGACIPHERTHEORIGINALINFORMATIONISKNOWNASPLAINTEXTANDTHEENCRYPTEDFORMASCIPHERTEXTTHECIPHERTEXT";
    int P[MAXN], C[MAXN], st[MAXN];
    sg_str2v(PT, P);
    /* random key */
    sg_key K; K.model = 889;
    int perm[10]; for (int i = 0; i < 10; i++) perm[i] = i;
    for (int i = 9; i > 0; i--) { int j = rnd() % (i + 1); int t = perm[i]; perm[i] = perm[j]; perm[j] = t; }
    int ip[5] = {0, 1, 2, 3, 4}; for (int i = 4; i > 0; i--) { int j = rnd() % (i + 1); int t = ip[i]; ip[i] = ip[j]; ip[j] = t; }
    for (int i = 0; i < 5; i++) {
        K.cr[i] = perm[i]; K.crev[i] = rnd() & 1; K.cp[i] = rnd() % 26;
        K.kr[i] = perm[5 + i]; K.krev[i] = rnd() & 1; K.kp[i] = rnd() % 26;
        K.ir[i] = ip[i]; K.ip[i] = rnd() % 10;
    }
    char ks[64]; sg_key_str(&K, ks);
    sg_crypt(&K, 0, P, C, n, st);
    int m[10]; key_model(&K, m);
    double D[32]; model_dist(m, D);
    double kl = 0; for (int S = 1; S < 31; S++) if (D[S] > 0) kl += D[S] * log(D[S] * 30);
    printf("key %s  KL %.3f  m=", ks, kl); for (int i = 0; i < 10; i++) printf("%d", m[i]); printf("\n");
    /* true path */
    cfg_t tc; for (int i = 0; i < 5; i++) { tc.r[i] = K.cr[i]; tc.rev[i] = K.crev[i]; }
    int tz[MAXN];
    { int z[5]; for (int i = 0; i < 5; i++) z[i] = K.crev[i] ? K.cp[i] : (26 - K.cp[i]) % 26;
      for (int t = 0; t < n; t++) {
          tz[t] = (((z[0] * 26 + z[1]) * 26 + z[2]) * 26 + z[3]) * 26 + z[4];
          for (int i = 0; i < 5; i++) if (st[t] >> i & 1) z[i] = (z[i] + 1) % 26;
      } }
    double true_score = 0; for (int t = 0; t + 1 < n; t++) true_score += log(D[st[t]] * 30);
    /* lane families: fam 0 = true model + 63 random models; 1 = per-rotor q grid {.3,.6,.85}^5;
       2 = size-only generic; 3 = per-rotor oracle q */
    int fam = argc > 4 ? atoi(argv[4]) : 0;
    lanes_t LN;
    if (fam == 0) {
        LN.M = 64; set_lane_model(&LN, 0, D);
        for (int l = 1; l < LN.M; l++) {
            int pp[10]; for (int i = 0; i < 10; i++) pp[i] = i;
            for (int i = 9; i > 0; i--) { int j = rnd() % (i + 1); int t = pp[i]; pp[i] = pp[j]; pp[j] = t; }
            int mm[10]; for (int i = 0; i < 10; i++) mm[i] = SG_INDEX_OUT[pp[i]] - 1;
            double DD[32]; model_dist(mm, DD); set_lane_model(&LN, l, DD);
        }
    } else if (fam == 1 || fam == 3) {
        double grid[3] = {0.3, 0.6, 0.85};
        LN.M = fam == 1 ? 243 : 1;
        for (int l = 0; l < LN.M; l++) {
            double q[5]; int x = l;
            for (int r = 0; r < 5; r++) { q[r] = grid[x % 3]; x /= 3; }
            if (fam == 3) for (int r = 0; r < 5; r++) { q[r] = 0; for (int S = 0; S < 32; S++) if (S >> r & 1) q[r] += D[S]; }
            double DD[32], z = 0;
            for (int S = 1; S < 31; S++) { DD[S] = 1; for (int r = 0; r < 5; r++) DD[S] *= (S >> r & 1) ? q[r] : 1 - q[r]; z += DD[S]; }
            DD[0] = DD[31] = 0; for (int S = 1; S < 31; S++) DD[S] /= z;
            set_lane_model(&LN, l, DD);
        }
    } else {
        /* generic: average of all models' size distribution */
        double fs[6] = {0}; int cnt = 0;
        for (int it = 0; it < 300; it++) {
            int pp[10]; for (int i = 0; i < 10; i++) pp[i] = i;
            for (int i = 9; i > 0; i--) { int j = rnd() % (i + 1); int t = pp[i]; pp[i] = pp[j]; pp[j] = t; }
            int mm[10]; for (int i = 0; i < 10; i++) mm[i] = SG_INDEX_OUT[pp[i]] - 1;
            double DD[32]; model_dist(mm, DD);
            for (int S = 1; S < 31; S++) fs[__builtin_popcount(S)] += DD[S]; cnt++;
        }
        double DD[32]; int nk[6] = {0, 5, 10, 10, 5, 0};
        for (int S = 0; S < 32; S++) { int k = __builtin_popcount(S); DD[S] = (S == 0 || S == 31) ? 0 : fs[k] / cnt / nk[k]; }
        LN.M = 1; set_lane_model(&LN, 0, DD);
        printf("size dist:"); for (int k = 1; k < 5; k++) printf(" %.3f", fs[k] / cnt); printf("\n");
    }
    {   /* genuine path score per lane: report best lane */
        int bl = 0; long bs = -1000000;
        for (int l = 0; l < LN.M; l++) { long s = 0; for (int t = 0; t + 1 < n; t++) s += LN.W[st[t]][l]; if (s > bs) { bs = s; bl = l; } }
        printf("genuine path best lane %d score %.2f\n", bl, bs / SCALE);
    }
    uint32_t *L = malloc((size_t)n * NW * 4), *tmp = malloc(NW * 4);
    vwork_t V; vwork_init(&V, 4000000, LN.M < 8 ? 8 : LN.M);
    for (int it = 0; it <= nwrong; it++) {
        cfg_t c = tc;
        if (it > 0) { /* random wrong config */
            int pr[10]; for (int i = 0; i < 10; i++) pr[i] = i;
            for (int i = 9; i > 0; i--) { int j = rnd() % (i + 1); int t = pr[i]; pr[i] = pr[j]; pr[j] = t; }
            for (int i = 0; i < 5; i++) { c.r[i] = pr[i]; c.rev[i] = rnd() & 1; }
        }
        double t0 = now();
        for (int t = 0; t < n; t++) build_layer(&c, P[t], C[t], L + (size_t)t * NW);
        double t1 = now();
        if (it == 0) { int ok = 1; for (int t = 0; t < n; t++) if (!bm_test(L + (size_t)t * NW, tz[t])) ok = 0; printf("true path in L: %d\n", ok); }
        backward(L, L, n, tmp);
        double t2 = now();
        if (it == 0) { int ok = 1; for (int t = 0; t < n; t++) if (!bm_test(L + (size_t)t * NW, tz[t])) ok = 0; printf("true path in B: %d\n", ok);
            printf("|B_t|:"); for (int t = 0; t < n; t += 11) printf(" %d", popcnt_bm(L + (size_t)t * NW)); printf("\n"); }
        int ne = viterbi(L, n, &LN, &V, NULL, 0);
        double t3 = now();
        int best[MAXLANES]; for (int l = 0; l < LN.M; l++) best[l] = -32768;
        for (int i = 0; i < ne; i++) for (int l = 0; l < LN.M; l++) { int s = V.cs[(size_t)i * LN.M + l]; if (s > best[l]) best[l] = s; }
        if (it == 0) {
            int ti = -1; for (int i = 0; i < ne; i++) if (V.cpos[i] == tz[n - 1]) ti = i;
            int tsc = ti >= 0 ? V.cs[(size_t)ti * LN.M] : -99999; int tbest=-32768; if (ti>=0) for (int l=0;l<LN.M;l++) if (V.cs[(size_t)ti*LN.M+l]>tbest) tbest=V.cs[(size_t)ti*LN.M+l]; printf("true end best over lanes %.2f\n", tbest/SCALE);
            int rank = 0; for (int i = 0; i < ne; i++) if (V.cs[(size_t)i * LN.M] > tsc) rank++;
            printf("TRUE cfg: ends %d nodes %ld edges %ld | true path score %.2f nats, lane0 best-at-true-end %.2f, lane0 max %.2f, rank of true end %d\n",
                   ne, V.nodes, V.edges, true_score, tsc / SCALE, best[0] / SCALE, rank);
            printf("time layers %.3f back %.3f vit %.3f\n", t1 - t0, t2 - t1, t3 - t2);
        } else {
            printf("WRONG %3d: ends %7d nodes %9ld lane0 max %.2f  all-lanes max %.2f  t=%.3f\n", it, ne, V.nodes, best[0] / SCALE,
                   ({ int mx = -32768; for (int l = 0; l < LN.M; l++) if (best[l] > mx) mx = best[l]; mx; }) / SCALE, t3 - t0);
        }
        fflush(stdout);
    }
    return 0;
}
