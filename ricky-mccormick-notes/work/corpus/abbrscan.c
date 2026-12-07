/* abbrscan.c - find corpus phrases that reduce to McCormick-like strings.
 *
 * Every sentence of the input is cut into words; each reduction strategy turns
 * the words into a reduced letter string (e.g. vowels dropped).  Wherever a
 * word starts, the next K reduced letters are looked up among all K-letter
 * substrings of the target strings (real McCormick segments and null sets);
 * each hit is extended with a banded edit-distance alignment (at most EMAX
 * edits, band 2) and the best alignment that ends exactly at a word end is
 * reported when its score  tlen - 3*edits  reaches MINSCORE.
 *
 * build: cc -O2 -o abbrscan abbrscan.c
 * usage: abbrscan targets.tsv MINSCORE < docs.tsv > hits.tsv
 *   docs.tsv lines : SOURCE \t DOCID \t TEXT
 *   hits.tsv lines : strat tid toff tlen edits nwords pletters rlen SOURCE DOCID PHRASE
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define K 5
#define EMAX 2
#define BAND 2
#define MAXW 60
#define MAXWL 40
#define NSTRAT 11
#define MAXT 1024

static const char *SNAME[NSTRAT] __attribute__((unused)) = {"skel", "skel_noH", "skel_noHY", "init_vowel", "skel_E", "skel_noH_E",
                                    "finalE", "finalE_noH", "trunc3", "collapse_noH", "initials"};
static const int SVAR[NSTRAT] = {1, 1, 1, 1, 0, 0, 0, 0, 1, 1, 0};   /* 0 = W target (E kept), 1 = N target */

static char *tstr[MAXT]; static int tlen_[MAXT], tvar[MAXT], ntarg = 0;
typedef struct { unsigned key; int tid, off; } Seed;
static Seed *seeds[2]; static int nseeds[2];
static unsigned char *bits[2];

static int cmpseed(const void *a, const void *b) {
    unsigned x = ((const Seed *)a)->key, y = ((const Seed *)b)->key; return x < y ? -1 : x > y;
}
static unsigned keyof(const char *s) { unsigned k = 0; for (int i = 0; i < K; i++) k = k * 26 + (s[i] - 'A'); return k; }

static int isv(char c) { return c == 'A' || c == 'E' || c == 'I' || c == 'O' || c == 'U'; }

/* reduce one word (upper case letters) under strategy s; returns length */
static int reduce_word(int s, const char *w, int n, char *out) {
    int m = 0;
    switch (s) {
    case 0: case 4: for (int i = 0; i < n; i++) if (!isv(w[i])) out[m++] = w[i]; if (s == 4) out[m++] = 'E'; break;
    case 1: case 5: for (int i = 0; i < n; i++) if (!isv(w[i]) && w[i] != 'H') out[m++] = w[i]; if (s == 5) out[m++] = 'E'; break;
    case 2: for (int i = 0; i < n; i++) if (!isv(w[i]) && w[i] != 'H' && w[i] != 'Y') out[m++] = w[i]; break;
    case 3: for (int i = 0; i < n; i++) if (!isv(w[i]) || (i == 0 && w[i] != 'E')) out[m++] = w[i]; break;
    case 6: case 7:
        for (int i = 0; i < n; i++) {
            char c = w[i];
            if (c == 'A' || c == 'I' || c == 'O' || c == 'U') continue;
            if (c == 'E' && i != n - 1) continue;
            if (s == 7 && c == 'H') continue;
            out[m++] = c;
        }
        break;
    case 8: for (int i = 0; i < n && m < 3; i++) if (!isv(w[i])) out[m++] = w[i]; break;
    case 9: for (int i = 0; i < n; i++) if (!isv(w[i]) && w[i] != 'H' && !(m > 0 && out[m - 1] == w[i])) out[m++] = w[i]; break;
    case 10: out[m++] = w[0]; break;
    }
    return m;
}

static char words[MAXW][MAXWL + 1]; static int wl[MAXW], nw = 0;
static const char *cur_src, *cur_doc;
static int MINSCORE;

static long long n_words = 0, n_sent = 0;
static void process_sentence(void) {
    n_words += nw; n_sent += nw > 0;
    static char R[MAXW * (MAXWL + 2)]; static int ws[MAXW], we[MAXW];
    for (int s = 0; s < NSTRAT; s++) {
        int v = SVAR[s], len = 0;
        for (int k = 0; k < nw; k++) { ws[k] = len; len += reduce_word(s, words[k], wl[k], R + len); we[k] = len; }
        for (int k = 0; k < nw; k++) {
            int p0 = ws[k];
            if (we[k] == ws[k] || p0 + K > len) continue;
            unsigned key = keyof(R + p0);
            if (!(bits[v][key >> 3] & (1 << (key & 7)))) continue;
            /* binary search first seed with this key */
            int lo = 0, hi = nseeds[v];
            while (lo < hi) { int mid = (lo + hi) / 2; if (seeds[v][mid].key < key) lo = mid + 1; else hi = mid; }
            for (int q = lo; q < nseeds[v] && seeds[v][q].key == key; q++) {
                int tid = seeds[v][q].tid, o0 = seeds[v][q].off;
                const char *A = R + p0, *B = tstr[tid] + o0; int la = len - p0, lb = tlen_[tid] - o0;
                int prev[2 * BAND + 1], curr[2 * BAND + 1];
                const int INF = 1000;
                for (int d = -BAND; d <= BAND; d++) prev[d + BAND] = (d >= 0 && d <= lb) ? d : INF;
                int best = -1000, bj = 0, be = 0, bi = 0, bk = -1, kk = k;
                for (int i = 1; i <= la; i++) {
                    int mn = INF;
                    for (int d = -BAND; d <= BAND; d++) {
                        int j = i + d, val = INF;
                        if (j >= 0 && j <= lb) {
                            if (j >= 1) { int x = prev[d + BAND] + (A[i - 1] != B[j - 1]); if (x < val) val = x; }  /* diag: D[i-1][j-1] has offset d */
                            if (d + 1 <= BAND) { int x = prev[d + 1 + BAND] + 1; if (x < val) val = x; }           /* D[i-1][j] */
                            if (d - 1 >= -BAND) { int x = curr[d - 1 + BAND] + 1; if (x < val) val = x; }          /* D[i][j-1] */
                        }
                        curr[d + BAND] = val; if (val < mn) mn = val;
                    }
                    /* word end at R index p0+i ? (first word whose end is here) */
                    while (kk < nw && we[kk] < p0 + i) kk++;
                    if (kk < nw && we[kk] == p0 + i) {
                        for (int d = -BAND; d <= BAND; d++) {
                            int j = i + d, e = curr[d + BAND];
                            if (j < 1 || j > lb || e > EMAX) continue;
                            int sc = j - 3 * e;
                            if (sc > best || (sc == best && j > bj)) { best = sc; bj = j; be = e; bi = i; bk = kk; }
                        }
                    }
                    memcpy(prev, curr, sizeof prev);
                    if (mn > EMAX) break;
                }
                if (bk >= 0 && best >= MINSCORE) {
                    int pl = 0; for (int x = k; x <= bk; x++) pl += wl[x];
                    printf("%d\t%d\t%d\t%d\t%d\t%d\t%d\t%d\t%s\t%s\t", s, tid, o0, bj, be, bk - k + 1, pl, bi, cur_src, cur_doc);
                    for (int x = k; x <= bk; x++) { if (x > k) putchar(' '); fputs(words[x], stdout); }
                    putchar('\n');
                }
            }
        }
    }
    nw = 0;
}

int main(int argc, char **argv) {
    if (argc < 3) { fprintf(stderr, "usage: abbrscan targets.tsv MINSCORE < docs\n"); return 1; }
    MINSCORE = atoi(argv[2]);
    FILE *f = fopen(argv[1], "r"); char line[4096];
    for (int v = 0; v < 2; v++) { seeds[v] = malloc(sizeof(Seed) * 200000); nseeds[v] = 0; bits[v] = calloc(26 * 26 * 26 * 26 * 26 / 8 + 1, 1); }
    while (fgets(line, sizeof line, f)) {
        int id, si; char set[32], var[4], s[2048];
        if (sscanf(line, "%d\t%31s\t%3s\t%d\t%2047s", &id, set, var, &si, s) != 5) continue;
        if (id >= MAXT) continue;
        tstr[id] = strdup(s); tlen_[id] = strlen(s); tvar[id] = var[0] == 'W' ? 0 : 1; if (id + 1 > ntarg) ntarg = id + 1;
        int v = tvar[id];
        for (int o = 0; o + K <= tlen_[id]; o++) {
            unsigned k = keyof(s + o);
            seeds[v][nseeds[v]++] = (Seed){k, id, o};
            bits[v][k >> 3] |= 1 << (k & 7);
        }
    }
    fclose(f);
    for (int v = 0; v < 2; v++) qsort(seeds[v], nseeds[v], sizeof(Seed), cmpseed);
    fprintf(stderr, "seeds W=%d N=%d\n", nseeds[0], nseeds[1]);

    /* raw mode: abbrscan targets MINSCORE raw SOURCE MOD REM  - every input line is one
       text line (e.g. one subtitle); only lines with lineno % MOD == REM are scanned */
    int raw = argc >= 7 && !strcmp(argv[3], "raw"); long mod = raw ? atol(argv[5]) : 1, rem = raw ? atol(argv[6]) : 0;
    char *buf = NULL; size_t cap = 0; ssize_t n; long lineno = 0; char docbuf[64];
    while ((n = getline(&buf, &cap, stdin)) > 0) {
        const unsigned char *p;
        if (raw) {
            lineno++; if (lineno % mod != rem) continue;
            cur_src = argv[4]; snprintf(docbuf, sizeof docbuf, "line %ld", lineno); cur_doc = docbuf;
            p = (const unsigned char *)buf;
        } else {
        char *t1 = strchr(buf, '\t'); if (!t1) continue; *t1 = 0;
        char *t2 = strchr(t1 + 1, '\t'); if (!t2) continue; *t2 = 0;
        cur_src = buf; cur_doc = t1 + 1;
        p = (const unsigned char *)(t2 + 1);
        }
        char w[MAXWL + 1]; int L = 0; nw = 0;
        for (;; p++) {
            unsigned c = *p;
            if (c == 0 || c == '\n') {
                if (L) { if (nw < MAXW) { memcpy(words[nw], w, L); words[nw][L] = 0; wl[nw++] = L; } L = 0; }
                process_sentence(); break;
            }
            if ((c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z')) { if (L < MAXWL) w[L++] = (char)(c & ~32); continue; }
            if (c == '\'' && L) continue;                                         /* don't -> DONT */
            if (c == 0xE2 && p[1] == 0x80 && p[2] == 0x99 && L) { p += 2; continue; } /* curly apostrophe */
            if (L) { if (nw < MAXW) { memcpy(words[nw], w, L); words[nw][L] = 0; wl[nw++] = L; } L = 0;
                     if (nw == MAXW) process_sentence(); }
            if (c == '.' || c == '!' || c == '?' || c == ';' || c == ':' || c == '|' || c == '/' || c == '(' || c == ')'
                || c == '"' || (c >= '0' && c <= '9') || c == '[' || c == ']')
                if (nw) process_sentence();
        }
    }
    printf("#STAT\twords\t%lld\tsentences\t%lld\n", n_words, n_sent);
    return 0;
}
