/* slipscan.c - find runs of words whose initials match any substring of the Somerton Man code,
 * allowing up to K slips (wrong letter, extra word, missing word), by local alignment.
 *
 * Input (stdin): one document per line:  SOURCE \t DOCID \t TEXT \n
 *   (or with -raw SRC N [MOD IDX]: plain text lines, chunked into documents of N lines; keep chunks with no % MOD == IDX)
 * Patterns (argv[1]): written by make_patterns.py.  For each pattern:
 *   P <name> <npos> <threshold>
 *   then npos lines:  <letter-set-mask> <line-no> <npred> <pred>...
 *   Preds are earlier positions that may directly precede this one in the code at no cost
 *   (normally j-1; extra preds make the struck line and the crossed-out O optional).
 *
 * Alignment ops (each slip uses 1 of the K allowed):
 *   match  : word initial is in the position's letter set     M += 1
 *   wrong  : word initial differs (slip)
 *   extra  : a text word with no code letter (slip)
 *   missing: a code letter with no text word (slip)
 * M = code letters matched by a word initial.  Alignments start and end on a match.
 * score = M - slips (a slip must be paid back by real matches, so hits are not padded with chance letters).
 * For every (word, position) cell that ends on a match with score >= threshold, print
 *   H pattern score M e jend source docid wordidx initials-window word-offsets snippet about-the-case(0/1)
 * Per pattern also: B pattern e bestM (best M with at most e slips, over the whole stream)
 * Build: cc -O3 -o slipscan slipscan.c
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

#define K 3
#define MAXJ 64
#define MAXP 16
#define PEN2 2              /* penalty per slip, in half points (1.0) */
#define WIN_EXTRA (K + 2)

#define W 80                 /* padded row: position j stored at index j+1, index 0 = 0 sentinel */
typedef struct {
    char name[64]; int n, thr2;             /* threshold in half points */
    uint32_t set[MAXJ]; int line[MAXJ]; int npred[MAXJ]; int pred[MAXJ][4];
    int nspec, spec[MAXJ];                  /* positions whose preds are not just {j-1}: recomputed scalar */
    uint8_t mt[27][W];                      /* 0xFF where initial c matches position j (row 26 = non-Latin '?') */
    uint8_t pX[K + 1][W], cX[K + 1][W], cM[K + 1][W], acc[K + 1][W];
    int bestM[K + 1];
} Pat;
static Pat P[MAXP]; static int NP = 0;
static void load(const char *fn) {
    FILE *f = fopen(fn, "r"); if (!f) { perror(fn); exit(1); }
    char tag[8];
    while (fscanf(f, "%7s", tag) == 1) {
        if (tag[0] != 'P') { fprintf(stderr, "bad pattern file\n"); exit(1); }
        Pat *p = &P[NP++]; memset(p, 0, sizeof *p);
        double thr; if (fscanf(f, "%63s %d %lf", p->name, &p->n, &thr) != 3) exit(1);
        p->thr2 = (int)(thr * 2 + 0.5);
        for (int j = 0; j < p->n; j++) {
            unsigned m; if (fscanf(f, "%u %d %d", &m, &p->line[j], &p->npred[j]) != 3) exit(1);
            p->set[j] = m;
            for (int k = 0; k < p->npred[j]; k++) if (fscanf(f, "%d", &p->pred[j][k]) != 1) exit(1);
            if (!(p->npred[j] == 1 && p->pred[j][0] == j - 1) && !(j == 0 && p->npred[j] == 0)) p->spec[p->nspec++] = j;
            for (int c = 0; c < 26; c++) if (m & (1u << c)) p->mt[c][j + 1] = 0xFF;
        }
    }
    fclose(f);
}

/* ---------- tokeniser: UTF-8 aware word initials ---------- */
static const char lat1[64] = "AAAAAAACEEEEIIIIDNOOOOO.OUUUUYTSaaaaaaaceeeeiiiidnooooo.ouuuuyty";
static const char latA[128] = "AaAaAaCcCcCcCcDdDdEeEeEeEeEeGgGgGgGgHhHhIiIiIiIiIiIiJjKkkLlLlLlLlLlNnNnNnnNnOoOoOoOoRrRrRrSsSsSsSsTtTtTtUuUuUuUuUuUuWwYyYZzZzZzs";
/* returns: 0 = separator, 1 = letter, 2 = apostrophe; *ini = initial letter A-Z or '?' */
static inline int classify(const unsigned char *t, size_t n, size_t i, int *len, char *ini) {
    unsigned c = t[i];
    if (c < 0x80) {
        *len = 1;
        if ((c | 32) >= 'a' && (c | 32) <= 'z') { *ini = (char)(c & ~32); return 1; }
        if (c == '\'') return 2;
        return 0;
    }
    unsigned cp; int l;
    if ((c & 0xE0) == 0xC0 && i + 1 < n) { cp = ((c & 0x1F) << 6) | (t[i + 1] & 0x3F); l = 2; }
    else if ((c & 0xF0) == 0xE0 && i + 2 < n) { cp = ((c & 0x0F) << 12) | ((t[i + 1] & 0x3F) << 6) | (t[i + 2] & 0x3F); l = 3; }
    else if ((c & 0xF8) == 0xF0 && i + 3 < n) { cp = ((c & 0x07) << 18) | ((t[i + 1] & 0x3F) << 12) | ((t[i + 2] & 0x3F) << 6) | (t[i + 3] & 0x3F); l = 4; }
    else { *len = 1; return 0; }
    *len = l;
    if (cp == 0x2019 || cp == 0x02BC) return 2;
    if (cp >= 0xC0 && cp <= 0xFF) { char b = lat1[cp - 0xC0]; if (b == '.') return 0; *ini = (b >= 'a') ? b - 32 : b; return 1; }
    if (cp >= 0x100 && cp <= 0x17F) { char b = latA[cp - 0x100]; *ini = (b >= 'a') ? b - 32 : b; return 1; }
    if (cp < 0x370) { if (cp >= 0x180 && cp <= 0x24F) { *ini = '?'; return 1; } return 0; }
    if ((cp >= 0x2000 && cp <= 0x2BFF) || (cp >= 0x3000 && cp <= 0x303F) || (cp >= 0xFE00 && cp <= 0xFE6F) ||
        (cp >= 0xFF00 && cp <= 0xFF20) || cp >= 0x1F000) return 0;
    *ini = '?'; return 1;
}

static char *ini = NULL; static long *wst = NULL, *wen = NULL; static size_t wcap = 0;
static long tot_words = 0, tot_docs = 0;
static int doc_about = 0;      /* document mentions the case (Somerton / Tamam or Taman Shud): its hits are flagged */

static int mentions_case(const unsigned char *t, size_t n) {
    static const char *keys[] = {"somerton", "tamam shud", "taman shud", "tamam shod", NULL};
    for (size_t i = 0; i + 8 <= n; i++) {
        unsigned char c = t[i] | 32;
        if (c != 's' && c != 't') continue;
        for (int k = 0; keys[k]; k++) {
            size_t l = strlen(keys[k]); if (i + l > n) continue;
            size_t q = 0; while (q < l && (t[i + q] | 32) == (unsigned char)keys[k][q]) q++;
            if (q == l) return 1;
        }
    }
    return 0;
}

static size_t cur_n = 0;
static void emit(Pat *p, int score2, int L, int e, int j, const char *src, const char *doc, size_t w,
                 const unsigned char *t) {
    if (doc_about < 0) doc_about = mentions_case(t, cur_n);
    long a = (long)w - (L + WIN_EXTRA); if (a < 0) a = 0;
    printf("H\t%s\t%.1f\t%d\t%d\t%d\t%s\t%s\t%zu\t", p->name, score2 / 2.0, L, e, j, src, doc, w);
    for (long k = a; k <= (long)w; k++) putchar(ini[k]);
    putchar('\t');
    for (long k = a; k <= (long)w; k++) printf(k > a ? ",%ld" : "%ld", wst[k] - wst[a]);
    putchar('\t');
    long b = wen[w]; if (b - wst[a] > 900) b = wst[a] + 900;
    for (long k = wst[a]; k < b; k++) { unsigned char ch = t[k]; putchar(ch == '\n' || ch == '\t' || ch == '\r' ? ' ' : ch); }
    printf("\t%d\n", doc_about);
}

static void process_doc(const char *src, const char *doc, const unsigned char *t, size_t n) {
    size_t nw = 0; cur_n = n;
    if (wcap < n / 2 + 16) { wcap = n / 2 + 16; ini = realloc(ini, wcap); wst = realloc(wst, wcap * sizeof(long)); wen = realloc(wen, wcap * sizeof(long)); }
    size_t i = 0;
    while (i < n) {
        int len; char c0 = '?';
        int cls = classify(t, n, i, &len, &c0);
        if (cls != 1) { i += len; continue; }
        size_t st = i; i += len;
        for (;;) {
            if (i >= n) break;
            int l2; char cc; int k2 = classify(t, n, i, &l2, &cc);
            if (k2 == 1) { i += l2; continue; }
            if (k2 == 2 && i + l2 < n) { int l3; char c3; if (classify(t, n, i + l2, &l3, &c3) == 1) { i += l2; continue; } }
            break;
        }
        ini[nw] = c0; wst[nw] = (long)st; wen[nw] = (long)i; nw++;
    }
    tot_words += nw; tot_docs++;
    doc_about = -1;            /* computed lazily, only for documents that produce a hit */
    for (int pi = 0; pi < NP; pi++) {
        Pat *p = &P[pi]; int m = p->n;
        memset(p->pX, 0, sizeof p->pX);
        for (size_t w = 0; w < nw; w++) {
            int ci = (ini[w] == '?') ? 26 : ini[w] - 'A';
            const uint8_t *mt = p->mt[ci];
            {   /* layer 0: exact runs */
                const uint8_t *PX = p->pX[0]; uint8_t *M = p->cM[0], *X = p->cX[0];
                for (int j = 0; j < 64; j++) { uint8_t v = (uint8_t)(PX[j] + 1) & mt[j + 1]; M[j + 1] = v; X[j + 1] = v; }
            }
            for (int e = 1; e <= K; e++) {
                const uint8_t *PX = p->pX[e], *PX1 = p->pX[e - 1], *X1 = p->cX[e - 1], *M1 = p->cM[e - 1];
                uint8_t *M = p->cM[e], *X = p->cX[e];
                for (int j = 0; j < 64; j++) {
                    uint8_t v = (uint8_t)(PX[j] + 1) & mt[j + 1];
                    uint8_t u = M1[j + 1]; v = v > u ? v : u;
                    uint8_t x = v;
                    u = PX1[j];     x = x > u ? x : u;     /* wrong letter: P[j] replaced */
                    u = PX1[j + 1]; x = x > u ? x : u;     /* extra word */
                    u = X1[j];      x = x > u ? x : u;     /* missing letter P[j] */
                    u = X1[j + 1];  x = x > u ? x : u;     /* at most e slips */
                    M[j + 1] = v; X[j + 1] = x;
                }
            }
            for (int s = 0; s < p->nspec; s++) {      /* cells with extra (free) predecessors */
                int j = p->spec[s];
                for (int e = 0; e <= K; e++) {
                    int diag = 0, sub = 0, del = 0;
                    for (int k = 0; k < p->npred[j]; k++) {
                        int q = p->pred[j][k] + 1;
                        if (p->pX[e][q] > diag) diag = p->pX[e][q];
                        if (e) { if (p->pX[e - 1][q] > sub) sub = p->pX[e - 1][q]; if (p->cX[e - 1][q] > del) del = p->cX[e - 1][q]; }
                    }
                    int mv = mt[j + 1] ? diag + 1 : 0, xv;
                    if (e) {
                        if (p->cM[e - 1][j + 1] > mv) mv = p->cM[e - 1][j + 1];
                        xv = mv;
                        if (sub > xv) xv = sub;
                        if (del > xv) xv = del;
                        if (p->pX[e - 1][j + 1] > xv) xv = p->pX[e - 1][j + 1];
                        if (p->cX[e - 1][j + 1] > xv) xv = p->cX[e - 1][j + 1];
                    } else xv = mv;
                    p->cM[e][j + 1] = (uint8_t)mv; p->cX[e][j + 1] = (uint8_t)xv;
                }
            }
            for (int e = 0; e <= K; e++) for (int j = 0; j < 64; j++) { uint8_t a = p->acc[e][j + 1], b = p->cM[e][j + 1]; p->acc[e][j + 1] = a > b ? a : b; }
            /* report cells that end on a match: score = M_e - e, best over e */
            if (ci < 26) {
                uint8_t top = 0; for (int j = 0; j < 64; j++) { uint8_t b = p->cM[K][j + 1]; top = top > b ? top : b; }
                if (2 * top >= p->thr2) for (int j = 0; j < m; j++) {
                    if (!mt[j + 1]) continue;
                    int best2 = -1, bm = 0, be = 0;
                    for (int e = 0; e <= K; e++) {
                        int Mv = p->cM[e][j + 1]; if (!Mv) continue;
                        int s2 = 2 * Mv - PEN2 * e;
                        if (s2 > best2) { best2 = s2; bm = Mv; be = e; }
                    }
                    if (best2 >= p->thr2) emit(p, best2, bm, be, j, src, doc, w, t);
                }
            }
            memcpy(p->pX, p->cX, sizeof p->pX);
        }
    }
}

int main(int argc, char **argv) {
    if (argc < 2) { fprintf(stderr, "usage: slipscan patterns.txt [-raw SRC NLINES [MOD IDX]] < docs\n"); return 1; }
    load(argv[1]);
    int raw = 0; const char *rsrc = "raw"; long rn = 2000, rmod = 1, ridx = 0, chunk = 0;
    if (argc >= 5 && !strcmp(argv[2], "-raw")) { raw = 1; rsrc = argv[3]; rn = atol(argv[4]); }
    if (raw && argc >= 7) { rmod = atol(argv[5]); ridx = atol(argv[6]); }   /* only chunks with chunk % rmod == ridx */
    char *line = NULL; size_t lcap = 0; ssize_t r;
    if (!raw) {
        while ((r = getline(&line, &lcap, stdin)) != -1) {
            if (r && line[r - 1] == '\n') line[--r] = 0;
            char *t1 = memchr(line, '\t', r); if (!t1) continue; *t1 = 0;
            char *t2 = memchr(t1 + 1, '\t', r - (t1 + 1 - line)); if (!t2) continue; *t2 = 0;
            process_doc(line, t1 + 1, (unsigned char *)t2 + 1, r - (t2 + 1 - line));
        }
    } else {
        char *buf = NULL; size_t bl = 0, bc = 0; long ln = 0, start = 1; char id[64];
        while ((r = getline(&line, &lcap, stdin)) != -1) {
            if (bl + r + 2 > bc) { bc = (bl + r + 2) * 2; buf = realloc(buf, bc); }
            memcpy(buf + bl, line, r); bl += r; ln++;
            if (ln - start + 1 >= rn) {
                if (chunk++ % rmod == ridx) { snprintf(id, sizeof id, "lines %ld-%ld", start, ln); process_doc(rsrc, id, (unsigned char *)buf, bl); }
                bl = 0; start = ln + 1;
            }
        }
        if (bl && chunk % rmod == ridx) { snprintf(id, sizeof id, "lines %ld-%ld", start, ln); process_doc(rsrc, id, (unsigned char *)buf, bl); }
    }
    for (int pi = 0; pi < NP; pi++) {
        for (int e = 0; e <= K; e++) { int b = 0; for (int j = 0; j < 64; j++) if (P[pi].acc[e][j + 1] > b) b = P[pi].acc[e][j + 1]; printf("B\t%s\t%d\t%d\n", P[pi].name, e, b); }
    }
    printf("S\twords\t%ld\tdocs\t%ld\n", tot_words, tot_docs);
    return 0;
}
