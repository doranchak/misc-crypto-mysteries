// Exhaustive search of keyed "clock" families built on Elgar's notebook key.
// Glyph = orientation o (0..7, clockwise, 0 = opens right) and arcs a (0..2).
// Base key (Elgar notebook): letter = GROUPS[o][a],
//   GROUPS = ABC DEF GHI KLM NOP QRS TUW XYZ  (I=J, U=V).
// Families (m = mirror o -> -o, pi = permutation of arcs):
//   F1 global      : o' = m(o)+r,                  a' = pi(a)            96 keys
//   F2 periodic    : o' = m(o)+k[i mod p],         a' = pi(a)    p=2..6  12*8^p
//   F3 periodic24  : o' = m(o)+k[i mod p], a' = a+l[i mod p] (mod 3)  p=2..4  2*24^p
//   F4 progressive : o' = m(o)+r+c*i, a' = pi(a + d*i)            c 1..7, d 0..2
//   F5 autokey     : o' = s*(o_i - o_{i-1}) + r, a' = pi(a_i) or pi(a_i - a_{i-1})
// Score = mean 5-gram byte score (AZdecrypt English table).
// usage: elgarfam lm.bin cases.tsv out.tsv      (case = id<TAB>string of 'A'+3*o+a)
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static unsigned char *T;
static const char *GR[8] = {"ABC", "DEF", "GHI", "KLM", "NOP", "QRS", "TUW", "XYZ"};
static int N, O[256], A[256];
static const int PERM[6][3] = {{0,1,2},{0,2,1},{1,0,2},{1,2,0},{2,0,1},{2,1,0}};

static double sc(const int *p){
    long s = 0;
    for (int i = 0; i + 4 < N; i++) s += T[(((p[i]*26 + p[i+1])*26 + p[i+2])*26 + p[i+3])*26 + p[i+4]];
    return (double)s / (N - 4);
}
static inline int L(int o, int a){ return GR[((o % 8) + 8) % 8][((a % 3) + 3) % 3] - 'A'; }

typedef struct { double best; char key[128]; } Res;
static void upd(Res *r, double v, const char *k){ if (v > r->best) { r->best = v; strncpy(r->key, k, 127); } }

int main(int argc, char **argv){
    FILE *f = fopen(argv[1], "rb"); T = malloc(11881376); fread(T, 1, 11881376, f); fclose(f);
    FILE *in = fopen(argv[2], "r"), *out = fopen(argv[3], "w");
    char line[4096], kb[128];
    while (fgets(line, sizeof line, in)) {
        char *tab = strchr(line, '\t'); *tab = 0; char *s = tab + 1; s[strcspn(s, "\r\n")] = 0;
        N = strlen(s);
        for (int i = 0; i < N; i++) { int v = s[i] - 'A'; O[i] = v / 3; A[i] = v % 3; }
        int p_[256]; Res R1 = {-1}, R2[7], R3[5], R4 = {-1}, R5 = {-1};
        for (int i = 0; i < 7; i++) R2[i].best = -1; for (int i = 0; i < 5; i++) R3[i].best = -1;
        for (int m = 0; m < 2; m++) {
            int mo[256]; for (int i = 0; i < N; i++) mo[i] = m ? (8 - O[i]) % 8 : O[i];
            for (int pi = 0; pi < 6; pi++) {
                // F1
                for (int r = 0; r < 8; r++) {
                    for (int i = 0; i < N; i++) p_[i] = L(mo[i] + r, PERM[pi][A[i]]);
                    snprintf(kb, 128, "m%d r%d pi%d", m, r, pi); upd(&R1, sc(p_), kb);
                }
                // F2 periodic orientation shifts
                for (int p = 2; p <= 6; p++) {
                    int tot = 1; for (int j = 0; j < p; j++) tot *= 8;
                    for (int code = 0; code < tot; code++) {
                        int k[8], c = code; for (int j = 0; j < p; j++) { k[j] = c % 8; c /= 8; }
                        if (k[0] != 0 && 0) continue;
                        for (int i = 0; i < N; i++) p_[i] = L(mo[i] + k[i % p], PERM[pi][A[i]]);
                        double v = sc(p_);
                        if (v > R2[p].best) { snprintf(kb, 128, "m%d pi%d p%d k=", m, pi, p); for (int j = 0; j < p; j++) { char t[4]; snprintf(t, 4, "%d", k[j]); strcat(kb, t); } upd(&R2[p], v, kb); }
                    }
                }
                // F4 progressive
                for (int c = 1; c < 8; c++) for (int r = 0; r < 8; r++) for (int d = 0; d < 3; d++) {
                    for (int i = 0; i < N; i++) p_[i] = L(mo[i] + r + c * i, PERM[pi][(A[i] + d * i) % 3]);
                    snprintf(kb, 128, "m%d pi%d c%d r%d d%d", m, pi, c, r, d); upd(&R4, sc(p_), kb);
                }
                // F5 autokey on the dial (first glyph decoded as is)
                for (int sgn = -1; sgn <= 1; sgn += 2) for (int r = 0; r < 8; r++) for (int ak = 0; ak < 2; ak++) {
                    p_[0] = L(mo[0] + r, PERM[pi][A[0]]);
                    for (int i = 1; i < N; i++) {
                        int o2 = sgn * (mo[i] - mo[i-1]) + r;
                        int a2 = ak ? (A[i] - A[i-1] + 3) % 3 : A[i];
                        p_[i] = L(o2, PERM[pi][a2]);
                    }
                    snprintf(kb, 128, "m%d pi%d s%d r%d ak%d", m, pi, sgn, r, ak); upd(&R5, sc(p_), kb);
                }
            }
            // F3 periodic full shifts (orientation and arcs), identity arc order
            for (int p = 2; p <= 4; p++) {
                int tot = 1; for (int j = 0; j < p; j++) tot *= 24;
                for (int code = 0; code < tot; code++) {
                    int k[8], l[8], c = code; for (int j = 0; j < p; j++) { k[j] = (c % 24) / 3; l[j] = c % 3; c /= 24; }
                    for (int i = 0; i < N; i++) p_[i] = L(mo[i] + k[i % p], A[i] + l[i % p]);
                    double v = sc(p_);
                    if (v > R3[p].best) { snprintf(kb, 128, "m%d p%d k=", m, p); for (int j = 0; j < p; j++) { char t[8]; snprintf(t, 8, "%d/%d,", k[j], l[j]); strcat(kb, t); } upd(&R3[p], v, kb); }
                }
            }
        }
        fprintf(out, "%s\tF1\t%.3f\t%s\n", line, R1.best, R1.key);
        for (int p = 2; p <= 6; p++) fprintf(out, "%s\tF2p%d\t%.3f\t%s\n", line, p, R2[p].best, R2[p].key);
        for (int p = 2; p <= 4; p++) fprintf(out, "%s\tF3p%d\t%.3f\t%s\n", line, p, R3[p].best, R3[p].key);
        fprintf(out, "%s\tF4\t%.3f\t%s\n", line, R4.best, R4.key);
        fprintf(out, "%s\tF5\t%.3f\t%s\n", line, R5.best, R5.key);
        fflush(out);
    }
    fclose(out); return 0;
}
