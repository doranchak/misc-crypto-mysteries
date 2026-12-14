/* print the random key for a seed (same generator as exp2/test2) and its cipher-config index */
#include "sigaba.h"
#include <stdint.h>
typedef struct { uint64_t s; } rng_t;
static uint32_t rnd(rng_t *r) { r->s ^= r->s << 13; r->s ^= r->s >> 7; r->s ^= r->s << 17; return (uint32_t)(r->s >> 11); }
static void rshuf(rng_t *r, int *a, int n) { for (int i = n - 1; i > 0; i--) { int j = rnd(r) % (i + 1); int t = a[i]; a[i] = a[j]; a[j] = t; } }
int main(int argc, char **argv) {
    int seed = atoi(argv[1]); sg_key K;
    rng_t r = {88172645463325252ull ^ (uint64_t)seed * 0x9E3779B97F4A7C15ull};
    for (int i = 0; i < 10; i++) rnd(&r);
    K.model = 889;
    int perm[10]; for (int i = 0; i < 10; i++) perm[i] = i; rshuf(&r, perm, 10);
    int ip[5] = {0, 1, 2, 3, 4}; rshuf(&r, ip, 5);
    for (int i = 0; i < 5; i++) {
        K.cr[i] = perm[i]; K.crev[i] = rnd(&r) & 1; K.cp[i] = rnd(&r) % 26;
        K.kr[i] = perm[5 + i]; K.krev[i] = rnd(&r) & 1; K.kp[i] = rnd(&r) % 26;
        K.ir[i] = ip[i]; K.ip[i] = rnd(&r) % 10;
    }
    char ks[64]; sg_key_str(&K, ks);
    /* config index: tuple rank among ordered 5-tuples of distinct digits (lexicographic) * 32 + orientation bits */
    long idx = 0; int cnt = 0;
    for (int a = 0; a < 10; a++) for (int b = 0; b < 10; b++) for (int c = 0; c < 10; c++) for (int d = 0; d < 10; d++) for (int e = 0; e < 10; e++) {
        if (a == b || a == c || a == d || a == e || b == c || b == d || b == e || c == d || c == e || d == e) continue;
        if (a == K.cr[0] && b == K.cr[1] && c == K.cr[2] && d == K.cr[3] && e == K.cr[4]) idx = cnt;
        cnt++;
    }
    int o = 0; for (int i = 0; i < 5; i++) o |= K.crev[i] << i;
    printf("%s %ld\n", ks, idx * 32 + o);
    return 0;
}
