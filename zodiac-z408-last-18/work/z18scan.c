/* z18scan.c - scan text corpora for 18-letter windows that could be the plaintext of the
 *             last 18 symbols of the Zodiac Z408 cipher.
 *
 * Last 18 symbols (font codes): 6 V E X r 9 W I 6 q E H M ) = U I k
 * Z408 key reading:             E B E O R I E T E M E T H H P I T I
 * Symbol classes (free key):    0 1 2 3 4 5 6 7 0 8 2 9 10 11 12 13 7 14
 *
 * A window = 18 letters starting at a word start, with no hard break inside
 * (spaces, hyphens, commas and apostrophes are soft; a period is soft only after a 1-2 letter word).
 * It may end mid-word (Zodiac may simply have run out of room); END=1 marks windows ending at a word end.
 *
 * Per window:
 *   HAM  = Hamming distance to EBEORIETEMETHHPITI  (Z408 key, slips allowed)
 *   ANA  = letters to change to make the window an anagram of EBEORIETEMETHHPITI (0 = exact anagram)
 *   PS   = isomorph fit, simple substitution (the 3 repeats hold, the other 15 classes all distinct)
 *   PH   = isomorph fit, homophonic (only the 3 repeats need hold)
 *   AFT  = window directly follows the letters AFTERLIFE
 * Output:
 *   K \t SRC \t DOC \t PHRASE \t HAM \t END \t ANA \t PS \t PH \t AFT     for HAM <= KMAX (default 7)
 *   A \t ... same fields                                                      for ANA <= 1
 *   P \t ... same fields                                                      for PS && END
 *   F \t ... same fields                                                      for AFT
 *   S \t SRC \t WINDOWS \t ENDWIN \t PS \t PH \t PS_END \t HAMHIST(0..18 comma list)
 * build: cc -O3 -o z18scan z18scan.c
 * usage: z18scan [KMAX] < docs.tsv  (SOURCE\tDOCID\tTEXT, from feed.py)   |   z18scan -raw SRC CHUNK [KMAX] < text
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define N 18
static const char *TGT = "EBEORIETEMETHHPITI";
static const int CLS[N] = {0, 1, 2, 3, 4, 5, 6, 7, 0, 8, 2, 9, 10, 11, 12, 13, 7, 14};
static int tg[N], tcnt[26];
static int KMAX = 7;

static int fit(const unsigned char *w, int simple){
    int cl[15]; for (int k = 0; k < 15; k++) cl[k] = -1;
    int own[26]; for (int k = 0; k < 26; k++) own[k] = -1;
    for (int i = 0; i < N; i++){
        int k = CLS[i], x = w[i];
        if (cl[k] < 0) cl[k] = x; else if (cl[k] != x) return 0;
        if (simple){ if (own[x] < 0) own[x] = k; else if (own[x] != k) return 0; }
    }
    return 1;
}

#define MAXSRC 64
static char srcname[MAXSRC][64]; static long long cnt[MAXSRC][5]; static long long hh[MAXSRC][N + 1]; static int nsrc = 0;
static int src_id(const char *s){
    for (int i = 0; i < nsrc; i++) if (!strcmp(srcname[i], s)) return i;
    if (nsrc == MAXSRC) return MAXSRC - 1;
    strncpy(srcname[nsrc], s, 63); return nsrc++;
}

static unsigned char *L = NULL, *ws = NULL; static int *hb = NULL, *ps = NULL; static size_t cap = 0;

static void out(char tag, const char *src, const char *doc, size_t s, int ham, int end, int ana, int psim, int ph, int aft){
    char buf[64]; int k = 0;
    for (int i = 0; i < N; i++){ if (i && ws[s + i]) buf[k++] = ' '; buf[k++] = 'A' + L[s + i]; }
    buf[k] = 0;
    printf("%c\t%s\t%s\t%s\t%d\t%d\t%d\t%d\t%d\t%d\n", tag, src, doc, buf, ham, end, ana, psim, ph, aft);
}

static void scan_doc(const char *src, const char *doc, const char *t, size_t tl){
    if (tl + 2 > cap){ cap = tl + 1024; L = realloc(L, cap); ws = realloc(ws, cap); hb = realloc(hb, (cap + 1) * sizeof(int)); ps = realloc(ps, (cap + 2) * sizeof(int)); }
    int sid = src_id(src);
    size_t n = 0; int inword = 0, wlen = 0, hard = 1;
    for (size_t i = 0; i < tl; i++){
        unsigned char c = t[i];
        if (c >= 'a' && c <= 'z') c -= 32;
        if (c >= 'A' && c <= 'Z'){
            L[n] = c - 'A'; ws[n] = !inword; hb[n] = hard; n++;
            if (!inword) wlen = 0;
            wlen++; inword = 1; hard = 0; continue;
        }
        if (c == '\'') continue;
        if (c == 0xE2 && i + 2 < tl && (unsigned char)t[i + 1] == 0x80 && (unsigned char)t[i + 2] == 0x99){ i += 2; continue; }
        if (inword){
            inword = 0;
            if (c == '.'){ if (wlen > 2) hard = 1; continue; }
        }
        if (c == ' ' || c == '-' || c == ',') continue;
        hard = 1;
    }
    ws[n] = 1;
    ps[0] = 0;
    for (size_t i = 0; i < n; i++) ps[i + 1] = ps[i] + hb[i];
    static const int AFT[9] = {'A'-'A','F'-'A','T'-'A','E'-'A','R'-'A','L'-'A','I'-'A','F'-'A','E'-'A'};
    for (size_t s = 0; s + N <= n; s++){
        if (!ws[s]) continue;
        if (ps[s + N] - ps[s + 1] > 0) continue;              /* hard break inside */
        const unsigned char *w = L + s;
        int end = (s + N == n) || ws[s + N];
        cnt[sid][0]++; if (end) cnt[sid][1]++;
        int ham = 0; for (int i = 0; i < N; i++) ham += (w[i] != tg[i]);
        hh[sid][ham]++;
        int c2[26]; memcpy(c2, tcnt, sizeof c2);
        for (int i = 0; i < N; i++) c2[w[i]]--;
        int ana = 0; for (int k = 0; k < 26; k++) if (c2[k] > 0) ana += c2[k];
        int quick = (w[0] == w[8]) && (w[2] == w[10]) && (w[7] == w[16]);
        int ph = quick, psim = quick ? fit(w, 1) : 0;
        if (psim) cnt[sid][2]++; if (ph) cnt[sid][3]++; if (psim && end) cnt[sid][4]++;
        int aft = 0;
        if (s >= 9 && ps[s + 1] - ps[s - 8] == 0){
            aft = 1; for (int i = 0; i < 9; i++) if (L[s - 9 + i] != AFT[i]){ aft = 0; break; }
        }
        if (ham <= KMAX) out('K', src, doc, s, ham, end, ana, psim, ph, aft);
        if (ana <= 1) out('A', src, doc, s, ham, end, ana, psim, ph, aft);
        if (psim && end) out('P', src, doc, s, ham, end, ana, psim, ph, aft);
        if (aft) out('F', src, doc, s, ham, end, ana, psim, ph, aft);
    }
}

int main(int argc, char **argv){
    for (int i = 0; i < N; i++){ tg[i] = TGT[i] - 'A'; tcnt[tg[i]]++; }
    char *line = NULL; size_t lcap = 0; ssize_t len;
    if (argc > 1 && !strcmp(argv[1], "-raw")){
        const char *rawsrc = argv[2]; int chunk = atoi(argv[3]); if (argc > 4) KMAX = atoi(argv[4]);
        size_t bcap = 1 << 20, bl = 0; char *buf = malloc(bcap); long ln = 0, start = 1; int c = 0; char doc[128];
        while ((len = getline(&line, &lcap, stdin)) > 0){
            ln++;
            if (bl + len + 2 > bcap){ bcap = (bl + len + 2) * 2; buf = realloc(buf, bcap); }
            memcpy(buf + bl, line, len); bl += len; buf[bl - 1] = '\n';
            if (++c == chunk){ snprintf(doc, sizeof doc, "lines %ld-%ld", start, ln); scan_doc(rawsrc, doc, buf, bl); bl = 0; c = 0; start = ln + 1; }
        }
        if (bl){ snprintf(doc, sizeof doc, "lines %ld-%ld", start, ln); scan_doc(rawsrc, doc, buf, bl); }
    } else {
        if (argc > 1) KMAX = atoi(argv[1]);
        while ((len = getline(&line, &lcap, stdin)) > 0){
            char *t1 = memchr(line, '\t', len); if (!t1) continue;
            char *t2 = memchr(t1 + 1, '\t', len - (t1 + 1 - line)); if (!t2) continue;
            *t1 = 0; *t2 = 0;
            scan_doc(line, t1 + 1, t2 + 1, len - (t2 + 1 - line));
        }
    }
    for (int i = 0; i < nsrc; i++){
        printf("S\t%s\t%lld\t%lld\t%lld\t%lld\t%lld\t", srcname[i], cnt[i][0], cnt[i][1], cnt[i][2], cnt[i][3], cnt[i][4]);
        for (int k = 0; k <= N; k++) printf("%lld%c", hh[i][k], k == N ? '\n' : ',');
    }
    return 0;
}
