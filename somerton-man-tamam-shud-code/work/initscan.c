/* initscan.c - scan a stream of books for word-initial sequences close to given patterns.
 *
 * Input (stdin): books separated by a line "\x01<book-id>\n" followed by the raw text.
 * Patterns file (argv[1]): lines  name<TAB>maxmis<TAB>repmis<TAB>pattern
 *   pattern: letters, '[...]' sets of acceptable letters, e.g. [MW]RGOABABD
 * Output (stdout):
 *   H <name> <k> <count>            histogram of windows with exactly k mismatches (k<=maxmis)
 *   M <name> <k> <book> <wordidx> <linestart> <snippet>   windows with k<=repmis
 *   S words <n> books <b> init <26 counts> lineinit <26 counts> letters <26 counts>
 * Words: maximal runs of letters (ASCII or UTF-8 bytes >=0x80), apostrophes inside a word kept;
 * hyphens, digits and punctuation separate words. Initial = uppercased first ASCII letter, '?' otherwise.
 * Build: cc -O3 -o initscan initscan.c
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>

#define MAXP 400
#define MAXL 64
typedef struct { char name[64]; int len, maxmis, repmis; unsigned int set[MAXL]; long hist[MAXL]; } Pat;
static Pat P[MAXP]; static int NP = 0;

static char *buf = NULL; static size_t blen = 0, bcap = 0;
static char *ini = NULL; static unsigned char *lst = NULL; static long *off = NULL; static size_t wcap = 0;
static long tot_words = 0, tot_books = 0, cinit[26], clinit[26], clet[26];

static void load_patterns(const char *fn) {
    FILE *f = fopen(fn, "r"); if (!f) { perror(fn); exit(1); }
    char line[512];
    while (fgets(line, sizeof line, f)) {
        if (line[0] == '#' || line[0] == '\n') continue;
        Pat *p = &P[NP]; memset(p, 0, sizeof *p);
        char pat[400];
        if (sscanf(line, "%63s\t%d\t%d\t%399s", p->name, &p->maxmis, &p->repmis, pat) != 4) continue;
        int L = 0; char *s = pat;
        while (*s && L < MAXL) {
            unsigned int m = 0;
            if (*s == '[') { s++; while (*s && *s != ']') { if (isalpha((unsigned char)*s)) m |= 1u << (toupper((unsigned char)*s) - 'A'); s++; } if (*s) s++; }
            else { if (isalpha((unsigned char)*s)) m = 1u << (toupper((unsigned char)*s) - 'A'); s++; }
            p->set[L++] = m;
        }
        p->len = L; NP++;
    }
    fclose(f);
}

static void process_book(const char *id, const char *t, size_t n) {
    size_t nw = 0; int at_line_start = 1;
    if (wcap < n / 2 + 16) { wcap = n / 2 + 16; ini = realloc(ini, wcap); lst = realloc(lst, wcap); off = realloc(off, wcap * sizeof(long)); }
    size_t i = 0;
    while (i < n) {
        unsigned char c = t[i];
        if (c == '\n') { at_line_start = 1; i++; continue; }
        if (isalpha(c) || c >= 0x80) {
            size_t st = i;
            char init = isalpha(c) ? toupper(c) : '?';
            while (i < n) {
                unsigned char d = t[i];
                if (isalpha(d) || d >= 0x80) { if (isalpha(d)) clet[toupper(d) - 'A']++; i++; continue; }
                if ((d == '\'') && i + 1 < n && isalpha((unsigned char)t[i + 1])) { i++; continue; }
                break;
            }
            /* skip pure non-ASCII words (e.g. typographic quotes/dashes encoded as UTF-8) */
            if (init == '?') { int has = 0; for (size_t k = st; k < i; k++) if (isalpha((unsigned char)t[k])) { has = 1; break; } if (!has) continue; }
            ini[nw] = init; lst[nw] = at_line_start; off[nw] = (long)st; nw++;
            if (init != '?') { cinit[init - 'A']++; if (at_line_start) clinit[init - 'A']++; }
            at_line_start = 0;
            continue;
        }
        if (!(c == ' ' || c == '\t' || c == '\r')) { /* punctuation, digits: break words, keep line-start state only for leading quotes */ }
        i++;
    }
    tot_words += nw; tot_books++;
    for (int p = 0; p < NP; p++) {
        Pat *q = &P[p]; int L = q->len, mm = q->maxmis;
        if ((size_t)L > nw) continue;
        for (size_t w = 0; w + L <= nw; w++) {
            int mis = 0;
            for (int k = 0; k < L; k++) {
                char c = ini[w + k];
                if (c == '?' || !(q->set[k] & (1u << (c - 'A')))) { if (++mis > mm) break; }
            }
            if (mis <= mm) {
                q->hist[mis]++;
                if (mis <= q->repmis) {
                    printf("M\t%s\t%d\t%s\t%zu\t%d\t", q->name, mis, id, w, lst[w]);
                    long a = off[w], b = (w + L < nw) ? off[w + L] : (long)n;
                    if (b - a > 400) b = a + 400;
                    for (long k = a; k < b; k++) { char ch = t[k]; putchar(ch == '\n' || ch == '\t' || ch == '\r' ? ' ' : ch); }
                    printf("\t");
                    for (int k = 0; k < L; k++) putchar(ini[w + k]);
                    putchar('\n');
                }
            }
        }
    }
}

int main(int argc, char **argv) {
    if (argc < 2) { fprintf(stderr, "usage: initscan patterns.tsv < books\n"); return 1; }
    load_patterns(argv[1]);
    char id[256] = "?"; int have = 0;
    char *line = NULL; size_t lcap = 0; ssize_t r;
    while ((r = getline(&line, &lcap, stdin)) != -1) {
        if (line[0] == '\x01') {
            if (have) process_book(id, buf, blen);
            blen = 0; have = 1;
            size_t k = 0; for (ssize_t j = 1; j < r && line[j] != '\n' && k < 255; j++) id[k++] = line[j]; id[k] = 0;
            continue;
        }
        if (blen + r + 1 > bcap) { bcap = (blen + r + 1) * 2; buf = realloc(buf, bcap); }
        memcpy(buf + blen, line, r); blen += r;
    }
    if (have) process_book(id, buf, blen);
    for (int p = 0; p < NP; p++) for (int k = 0; k <= P[p].maxmis; k++) printf("H\t%s\t%d\t%ld\n", P[p].name, k, P[p].hist[k]);
    printf("S\twords\t%ld\tbooks\t%ld\tinit", tot_words, tot_books);
    for (int k = 0; k < 26; k++) printf(" %ld", cinit[k]);
    printf("\tlineinit"); for (int k = 0; k < 26; k++) printf(" %ld", clinit[k]);
    printf("\tletters"); for (int k = 0; k < 26; k++) printf(" %ld", clet[k]);
    printf("\n");
    return 0;
}
