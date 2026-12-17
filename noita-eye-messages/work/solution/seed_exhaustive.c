/* Exhaustive check over all 2^31-2 nonzero Park-Miller states: which states put the
   nine message openings (50 80 36 76 63 34 27 77 33, messages 1..9) in deck slots 74..82
   after a backward Fisher-Yates shuffle of cards 0..82?  Both index conventions:
   nearest j = round(i*s/M) and floor j = floor((i+1)*s/M).  Also counts states that
   place the unordered SET of nine cards there. */
#include <stdio.h>
#include <stdint.h>
#include <string.h>
#define M 2147483647ULL
#define A 16807ULL
static const int H[9] = {50, 80, 36, 76, 63, 34, 27, 77, 33};
int main(void) {
    int inset[83]; memset(inset, 0, sizeof inset);
    for (int k = 0; k < 9; k++) inset[H[k]] = 1;
    for (int mode = 0; mode < 2; mode++) {
        long ordered = 0, unordered = 0; uint64_t first = 0;
        for (uint64_t s0 = 1; s0 < M; s0++) {
            /* track only positions touched: small sparse deck via full array copy is slow;
               use lazy map: deck[i] = i unless swapped */
            int deck[83]; int touched[18]; int nt = 0;
            uint64_t s = s0; int ok_o = 1, ok_u = 1;
            for (int step = 0; step < 9; step++) {
                int i = 82 - step;
                s = A * s % M;
                int j = mode == 0 ? (int)((i * s + M / 2) / M) : (int)(((uint64_t)(i + 1) * s) / M);
                /* lazily initialise */
                int di = i, dj = j, vi = i, vj = j;
                for (int t = 0; t < nt; t++) { if (touched[t] == di) vi = deck[di]; if (touched[t] == dj) vj = deck[dj]; }
                int fi = 0, fj = 0;
                for (int t = 0; t < nt; t++) { if (touched[t] == di) fi = 1; if (touched[t] == dj) fj = 1; }
                if (!fi) { touched[nt++] = di; }
                if (!fj && dj != di) { touched[nt++] = dj; }
                deck[di] = vj; deck[dj] = vi;
                int card = deck[i];
                if (card != H[8 - step]) ok_o = 0;
                if (!inset[card]) { ok_u = 0; break; }
            }
            if (ok_u) unordered++;
            if (ok_u && ok_o) { ordered++; first = s0; }
        }
        printf("%s: states with ordered match %ld (last %llu), with set match %ld\n",
               mode == 0 ? "nearest" : "floor", ordered, (unsigned long long)first, unordered);
    }
    return 0;
}
