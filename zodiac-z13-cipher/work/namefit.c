/* namefit.c - cross every prefix with every suffix whose lengths add up to 13 and report the
 * concatenations that fit Z13 (perfect or one slip; simple or homophonic substitution).
 *
 * build: cc -O3 -o namefit namefit.c
 * usage: namefit PATTERN PREFIXES.tsv SUFFIXES.tsv > hits.tsv
 *   list format: LETTERS \t LOG10P \t LABEL      (LETTERS = A-Z only, LABEL = display form)
 * output: H \t PATTERN \t PREFIX_LABEL \t SUFFIX_LABEL \t LOG10P \t PERF_SIMPLE \t PERF_HOM \t SLIPMASK_SIMPLE \t SLIPMASK_HOM
 *         T \t PATTERN \t PAIRS_TESTED \t PS \t PH \t S1 \t H1 \t LOG10(sum P of tested pairs)
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>

static const int CLS[13] = {0, 1, 2, 3, 4, 5, 4, 6, 4, 7, 2, 0, 6};
static int fit(const unsigned char *w, int skip, int simple){
    int cl[8]; for (int k = 0; k < 8; k++) cl[k] = -1;
    int own[26]; if (simple) for (int k = 0; k < 26; k++) own[k] = -1;
    for (int i = 0; i < 13; i++){
        if (i == skip) continue;
        int k = CLS[i], x = w[i];
        if (cl[k] < 0) cl[k] = x; else if (cl[k] != x) return 0;
        if (simple){ if (own[x] < 0) own[x] = k; else if (own[x] != k) return 0; }
    }
    return 1;
}

typedef struct { unsigned char s[16]; int n; double lp; char *label; } Item;
static Item *load(const char *fn, int *cnt){
    FILE *f = fopen(fn, "r"); if (!f){ perror(fn); exit(1); }
    int cap = 1024, n = 0; Item *a = malloc(cap * sizeof(Item));
    char *line = NULL; size_t lc = 0; ssize_t len;
    while ((len = getline(&line, &lc, f)) > 0){
        if (line[len - 1] == '\n') line[--len] = 0;
        char *t1 = strchr(line, '\t'); if (!t1) continue; *t1 = 0;
        char *t2 = strchr(t1 + 1, '\t'); if (!t2) continue; *t2 = 0;
        int L = strlen(line); if (L < 1 || L > 12) continue;
        if (n == cap){ cap *= 2; a = realloc(a, cap * sizeof(Item)); }
        for (int i = 0; i < L; i++) a[n].s[i] = line[i] - 'A';
        a[n].n = L; a[n].lp = atof(t1 + 1); a[n].label = strdup(t2 + 1); n++;
    }
    fclose(f); *cnt = n; return a;
}

int main(int argc, char **argv){
    if (argc < 4){ fprintf(stderr, "usage: namefit PATTERN PREFIXES SUFFIXES\n"); return 1; }
    int np, ns; Item *P = load(argv[2], &np), *S = load(argv[3], &ns);
    /* bucket suffixes by length */
    int *byl[13]; int nb[13] = {0};
    for (int l = 0; l < 13; l++) byl[l] = malloc((ns + 1) * sizeof(int));
    for (int j = 0; j < ns; j++) byl[S[j].n][nb[S[j].n]++] = j;
    long long tested = 0, cps = 0, cph = 0, cs1 = 0, ch1 = 0; double psum = 0;
    unsigned char w[13];
    for (int i = 0; i < np; i++){
        int k = P[i].n, sl = 13 - k; if (sl < 1 || sl > 12) continue;
        memcpy(w, P[i].s, k);
        double pp = pow(10.0, P[i].lp), sp = 0;
        for (int t = 0; t < nb[sl]; t++){
            Item *s = &S[byl[sl][t]];
            memcpy(w + k, s->s, sl);
            tested++; sp += pow(10.0, s->lp);
            int f = (w[0] != w[11]) + (w[2] != w[10]) + (w[7] != w[12]) + (w[4] != w[6]) + (w[6] != w[8]);
            if (f > 2) continue;
            int ph = fit(w, -1, 0), ps = ph ? fit(w, -1, 1) : 0, mh = 0, ms = 0;
            if (!ph) for (int q = 0; q < 13; q++) if (fit(w, q, 0)) mh |= 1 << q;
            if (!ps) for (int q = 0; q < 13; q++) if (fit(w, q, 1)) ms |= 1 << q;
            if (!ph && !mh) continue;
            cps += ps; cph += ph; cs1 += (!ps && ms); ch1 += (!ph && mh);
            printf("H\t%s\t%s\t%s\t%.4f\t%d\t%d\t%d\t%d\n", argv[1], P[i].label, s->label, P[i].lp + s->lp, ps, ph, ms, mh);
        }
        psum += pp * sp;
    }
    printf("T\t%s\t%lld\t%lld\t%lld\t%lld\t%lld\t%.4f\n", argv[1], tested, cps, cph, cs1, ch1, psum > 0 ? log10(psum) : -99.0);
    return 0;
}
