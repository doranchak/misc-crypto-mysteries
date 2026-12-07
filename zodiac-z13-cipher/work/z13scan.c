/* z13scan.c - find word-aligned 13-letter phrases in text corpora that fit the Z13 pattern
 *            (perfect or with one slip, simple or homophonic substitution).
 *
 * Z13 = A E N (+) (x) K (x) M (x) _|_ N A M ; class of each position:
 *        0 1 2  3   4  5  4  6  4   7  2 0 6
 * A window is 13 letters that starts at a word start and ends at a word end, with only "soft" separators
 * inside (space, hyphen, comma, apostrophes are ignored, a period only right after a 1-2 letter word or MRS).
 *
 * build: cc -O3 -o z13scan z13scan.c
 * usage: z13scan < docs.tsv            (SOURCE\tDOCID\tTEXT lines, as written by feed.py)
 *        z13scan -raw SOURCE CHUNK < raw text lines
 * output (hits, at most one slip under the homophonic model):
 *        H \t SOURCE \t DOCID \t PHRASE \t PERF_SIMPLE \t PERF_HOM \t SLIPMASK_SIMPLE \t SLIPMASK_HOM \t NAMEIS
 *   NAMEIS = 1 when the phrase directly follows "... NAME IS".
 * At the end:  S \t SOURCE \t WINDOWS \t PS \t PH \t S1 \t H1   (per source; S1/H1 = one-slip-only counts)
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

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

#define MAXSRC 64
static char srcname[MAXSRC][64]; static long long cnt[MAXSRC][5]; static int nsrc = 0;
static int src_id(const char *s){
    for (int i = 0; i < nsrc; i++) if (!strcmp(srcname[i], s)) return i;
    if (nsrc == MAXSRC) return MAXSRC - 1;
    strncpy(srcname[nsrc], s, 63); return nsrc++;
}

static unsigned char *L = NULL; static unsigned char *ws = NULL; static int *hb = NULL; static size_t cap = 0;

static void scan_doc(const char *src, const char *doc, const char *t, size_t tl){
    if (tl + 2 > cap){ cap = tl + 1024; L = realloc(L, cap); ws = realloc(ws, cap); hb = realloc(hb, (cap + 1) * sizeof(int)); }
    int sid = src_id(src);
    size_t n = 0; int inword = 0, wlen = 0, hard = 1; unsigned char lastw[4] = {0};
    for (size_t i = 0; i < tl; i++){
        unsigned char c = t[i];
        if (c >= 'a' && c <= 'z') c -= 32;
        if (c >= 'A' && c <= 'Z'){
            L[n] = c - 'A'; ws[n] = !inword; hb[n] = hard; n++;
            if (!inword){ wlen = 0; } if (wlen < 4) lastw[wlen] = c; wlen++;
            inword = 1; hard = 0; continue;
        }
        if (c == '\'') continue;                                       /* O'HARE, DON'T */
        if (c == 0xE2 && i + 2 < tl && (unsigned char)t[i + 1] == 0x80 && (unsigned char)t[i + 2] == 0x99){ i += 2; continue; } /* U+2019 */
        if (inword){
            inword = 0;
            if (c == '.'){
                int soft = wlen <= 2 || (wlen == 3 && lastw[0] == 'M' && lastw[1] == 'R' && lastw[2] == 'S');
                if (!soft) hard = 1;
                continue;
            }
        }
        if (c == ' ' || c == '-' || c == ',') continue;
        hard = 1;
    }
    /* prefix sum of hard breaks */
    int *ps = malloc((n + 1) * sizeof(int)); ps[0] = 0;
    for (size_t i = 0; i < n; i++) ps[i + 1] = ps[i] + hb[i];
    for (size_t s = 0; s + 13 <= n; s++){
        if (!ws[s]) continue;
        size_t e = s + 13;
        if (e < n && !ws[e]) continue;
        if (ps[e] - ps[s + 1] > 0) continue;                             /* hard break inside */
        const unsigned char *w = L + s;
        cnt[sid][0]++;
        int f = (w[0] != w[11]) + (w[2] != w[10]) + (w[7] != w[12]) + (w[4] != w[6]) + (w[6] != w[8]);
        if (f > 2) continue;
        int ph = fit(w, -1, 0), psim = ph ? fit(w, -1, 1) : 0;
        int mh = 0, msim = 0;
        if (!ph) for (int i = 0; i < 13; i++) if (fit(w, i, 0)) mh |= 1 << i;
        if (!psim) for (int i = 0; i < 13; i++) if (fit(w, i, 1)) msim |= 1 << i;
        if (!ph && !mh) continue;
        if (psim) cnt[sid][1]++; if (ph) cnt[sid][2]++;
        if (!psim && msim) cnt[sid][3]++; if (!ph && mh) cnt[sid][4]++;
        /* NAME IS directly before? */
        int nameis = 0;
        if (s >= 6 && ws[s - 2] && ws[s - 6] && ps[s + 1] - ps[s - 5] == 0){
            const unsigned char *q = L + s - 6;
            nameis = q[0] == 'N' - 'A' && q[1] == 'A' - 'A' && q[2] == 'M' - 'A' && q[3] == 'E' - 'A' && q[4] == 'I' - 'A' && q[5] == 'S' - 'A';
        }
        char ph_s[40]; int k = 0;
        for (int i = 0; i < 13; i++){ if (i && ws[s + i]) ph_s[k++] = ' '; ph_s[k++] = 'A' + w[i]; }
        ph_s[k] = 0;
        printf("H\t%s\t%s\t%s\t%d\t%d\t%d\t%d\t%d\n", src, doc, ph_s, psim, ph, msim, mh, nameis);
    }
    free(ps);
}

int main(int argc, char **argv){
    char *line = NULL; size_t lcap = 0; ssize_t len;
    if (argc > 1 && !strcmp(argv[1], "-raw")){
        const char *rawsrc = argv[2]; int chunk = atoi(argv[3]);
        size_t bcap = 1 << 20, bl = 0; char *buf = malloc(bcap); long ln = 0, start = 1; int c = 0; char doc[128];
        while ((len = getline(&line, &lcap, stdin)) > 0){
            ln++;
            if (bl + len + 2 > bcap){ bcap = (bl + len + 2) * 2; buf = realloc(buf, bcap); }
            memcpy(buf + bl, line, len); bl += len; buf[bl - 1] = '\n';   /* line ends are hard breaks */
            if (++c == chunk){ snprintf(doc, sizeof doc, "lines %ld-%ld", start, ln); scan_doc(rawsrc, doc, buf, bl); bl = 0; c = 0; start = ln + 1; }
        }
        if (bl){ snprintf(doc, sizeof doc, "lines %ld-%ld", start, ln); scan_doc(rawsrc, doc, buf, bl); }
    } else {
        while ((len = getline(&line, &lcap, stdin)) > 0){
            char *t1 = memchr(line, '\t', len); if (!t1) continue;
            char *t2 = memchr(t1 + 1, '\t', len - (t1 + 1 - line)); if (!t2) continue;
            *t1 = 0; *t2 = 0;
            scan_doc(line, t1 + 1, t2 + 1, len - (t2 + 1 - line));
        }
    }
    for (int i = 0; i < nsrc; i++) printf("S\t%s\t%lld\t%lld\t%lld\t%lld\t%lld\n", srcname[i], cnt[i][0], cnt[i][1], cnt[i][2], cnt[i][3], cnt[i][4]);
    return 0;
}
