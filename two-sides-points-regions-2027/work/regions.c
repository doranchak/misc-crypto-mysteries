/*
 * regions.c -- exact region count for A332953 (Ayliean's "Official Shape of 2027").
 *
 * Model (affine image of the isosceles triangle, region counts are affine-invariant):
 *   apex = (0,0), the two equal sides are the segments to (n,0) and (0,n);
 *   the side points are (a,0) and (0,b), a,b = 1..n (equal spacing).
 *   Joining every point to every other point gives the n^2 chords
 *       S(a,b): from (a,0) to (0,b),   i.e. the line  x/a + y/b = 1,
 *   (S(n,n) is the base), plus the two sides themselves (joins along one side add nothing).
 *
 * Two chords S(a1,b1), S(a2,b2) cross in the open triangle iff (a1-a2)(b1-b2) < 0, at
 *       x = a1 a2 (b1-b2) / (a2 b1 - a1 b2),  y = b1 b2 (a2-a1) / (a2 b1 - a1 b2).
 * On a fixed chord the x-coordinate identifies the point, so for each chord we collect the
 * reduced fractions x = N/D of all its crossings, sort, and read off runs: a run of length c
 * means c+1 chords pass through that point.  Everything is exact 64-bit integer arithmetic.
 *
 *   V = (2n+1) + sum_m P_m,  P_m = #interior points where exactly m chords meet
 *   E = 2n (side pieces) + sum_chords (k_chord + 1),  k_chord = #distinct interior points on it
 *   F = E - V + 1  (bounded faces, Euler for a connected plane graph)
 * and as a check  F = n^2 + sum_P (m_P - 1).
 *
 * Optional generic mode (argv[3] = seed): points at a*K+jitter, b*K+jitter' (exact integers),
 * which should give n^2 + C(n,2)^2.
 *
 * Optional harmonic mode (argv[3] = "h"): points at 1, 1/2, ..., 1/n on both sides (A332358);
 * chord a x + b y = 1, crossing at x = (b2-b1)/(a1 b2 - a2 b1).
 *
 * usage: regions NMIN NMAX [seed | h]
 * output: n regions V E crossings_pairs interior_points multi_points  m=3:.. m=4:.. ...
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>

typedef long long ll;
typedef unsigned long long ull;
typedef __int128 i128;

static ll gcdll(ll a, ll b) { if (a < 0) a = -a; if (b < 0) b = -b; while (b) { ll t = a % b; a = b; b = t; } return a; }

typedef struct { ll n, d; } frac; /* reduced, d > 0 */

static int cmpfrac(const void *p, const void *q) {
    const frac *a = p, *b = q;
    i128 l = (i128)a->n * b->d, r = (i128)b->n * a->d;
    return (l < r) ? -1 : (l > r) ? 1 : 0;
}

int main(int argc, char **argv) {
    int nmin = argc > 1 ? atoi(argv[1]) : 1, nmax = argc > 2 ? atoi(argv[2]) : 30;
    int harmonic = argc > 3 && argv[3][0] == 'h';
    int generic = argc > 3 && !harmonic;
    unsigned seed = generic ? (unsigned)atoi(argv[3]) : 0;
    for (int n = nmin; n <= nmax; n++) {
        int S = n * n;
        ll *A = malloc(sizeof(ll) * (n + 1)), *B = malloc(sizeof(ll) * (n + 1));
        srand(seed + 1000u * n);
        for (int i = 1; i <= n; i++) {
            if (generic) { /* exact integer, strictly increasing, "random" */
                A[i] = (ll)i * 10000 + (rand() % 6001) - 3000;
                B[i] = (ll)i * 10000 + (rand() % 6001) - 3000;
            } else { A[i] = i; B[i] = i; }
        }
        frac *buf = malloc(sizeof(frac) * (size_t)S);
        ll inc[4096]; memset(inc, 0, sizeof inc);  /* inc[m] = #(chord, point) incidences with m chords */
        ll Esum = 0, pairs = 0;
        for (int a1 = 1; a1 <= n; a1++) for (int b1 = 1; b1 <= n; b1++) {
            int cnt = 0;
            ll x1 = A[a1], y1 = B[b1];
            for (int a2 = 1; a2 <= n; a2++) for (int b2 = 1; b2 <= n; b2++) {
                if (!((a1 < a2 && b1 > b2) || (a1 > a2 && b1 < b2))) continue;
                ll x2 = A[a2], y2 = B[b2];
                i128 num, den;
                if (harmonic) { /* a1 x + b1 y = 1, a2 x + b2 y = 1 */
                    num = (i128)(y2 - y1); den = (i128)x1 * y2 - (i128)x2 * y1;
                } else {        /* x = x1 x2 (y1 - y2) / (x2 y1 - x1 y2) */
                    num = (i128)x1 * x2 * (y1 - y2);
                    den = (i128)x2 * y1 - (i128)x1 * y2;
                }
                if (den < 0) { den = -den; num = -num; }
                /* reduce: values fit in 64 bits after reduction for our ranges; reduce in 128 */
                i128 g0 = num < 0 ? -num : num, g1 = den;
                while (g1) { i128 t = g0 % g1; g0 = g1; g1 = t; }
                num /= g0; den /= g0;
                buf[cnt].n = (ll)num; buf[cnt].d = (ll)den; cnt++;
            }
            pairs += cnt;
            qsort(buf, cnt, sizeof(frac), cmpfrac);
            int k = 0;
            for (int i = 0; i < cnt;) {
                int j = i;
                while (j < cnt && buf[j].n == buf[i].n && buf[j].d == buf[i].d) j++;
                int m = (j - i) + 1;
                inc[m]++; k++;
                i = j;
            }
            Esum += k + 1;
        }
        ll V = 2 * n + 1, Vint = 0, multi = 0, sum_m1 = 0;
        char extra[4096]; extra[0] = 0;
        for (int m = 2; m < 4096; m++) if (inc[m]) {
            if (inc[m] % m) { fprintf(stderr, "inconsistent m=%d\n", m); return 1; }
            ll P = inc[m] / m; Vint += P; sum_m1 += P * (m - 1);
            if (m >= 3) { multi += P; char t[64]; snprintf(t, sizeof t, " m%d:%lld", m, P); strcat(extra, t); }
        }
        V += Vint;
        ll E = Esum + 2 * n;
        ll F = E - V + 1;
        ll F2 = (ll)S + sum_m1;
        ll gen = (ll)S + ((ll)n * (n - 1) / 2) * ((ll)n * (n - 1) / 2);
        if (F != F2) { fprintf(stderr, "Euler mismatch n=%d %lld %lld\n", n, F, F2); return 1; }
        printf("%d %lld %lld %lld %lld %lld %lld %lld%s\n", n, F, V, E, pairs / 2, Vint, multi, gen - F, extra);
        fflush(stdout);
        free(buf); free(A); free(B);
    }
    return 0;
}
