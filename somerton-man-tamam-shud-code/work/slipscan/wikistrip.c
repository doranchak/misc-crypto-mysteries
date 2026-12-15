/* wikistrip.c - MediaWiki XML dump (stdin) -> "SOURCE\tTitle\tplain text" lines for slipscan,
 * written round-robin to the output files given on the command line (FIFOs feeding parallel scanners).
 * Main-namespace (ns 0) non-redirect pages only.  Removes comments, templates {{...}}, tables {|...|},
 * <ref>, <math> and similar blocks, other tags, File/Category/interwiki links, URLs, '' / ''' and HTML
 * entities; [[target|label]] -> label, [url label] -> label.  Crude, but good enough for word initials.
 * Usage: bzip2 -dc dump.xml.bz2 | wikistrip SOURCE out1 [out2 ...]
 * Build: cc -O3 -o wikistrip wikistrip.c
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>

static char *raw, *txt, *res; static size_t rcap, tcap, rescap;

static size_t unescape(const char *s, size_t n, char *o) {
    size_t k = 0;
    for (size_t i = 0; i < n; i++) {
        if (s[i] == '&') {
            if (!strncmp(s + i, "&lt;", 4)) { o[k++] = '<'; i += 3; continue; }
            if (!strncmp(s + i, "&gt;", 4)) { o[k++] = '>'; i += 3; continue; }
            if (!strncmp(s + i, "&amp;", 5)) { o[k++] = '&'; i += 4; continue; }
            if (!strncmp(s + i, "&quot;", 6)) { o[k++] = '"'; i += 5; continue; }
            if (!strncmp(s + i, "&apos;", 6)) { o[k++] = '\''; i += 5; continue; }
        }
        o[k++] = s[i];
    }
    return k;
}

static int starts(const char *s, size_t i, size_t n, const char *p) {
    size_t l = strlen(p); return i + l <= n && strncasecmp(s + i, p, l) == 0;
}
static size_t find(const char *s, size_t i, size_t n, const char *p) {   /* index after p, or n */
    size_t l = strlen(p);
    for (; i + l <= n; i++) if (s[i] == p[0] && !strncasecmp(s + i, p, l)) return i + l;
    return n;
}
static size_t skip_nested(const char *s, size_t i, size_t n, const char *open, const char *close) {
    int d = 0; size_t lo = strlen(open), lc = strlen(close);
    while (i < n) {
        if (!strncmp(s + i, open, lo)) { d++; i += lo; continue; }
        if (!strncmp(s + i, close, lc)) { d--; i += lc; if (d <= 0) return i; continue; }
        i++;
    }
    return n;
}
static const char *blocks[] = {"math", "gallery", "timeline", "syntaxhighlight", "source", "score", "pre", "chem",
                               "hiero", "imagemap", "mapframe", "graph", "templatedata", "ce", "code", NULL};

static size_t strip(const char *s, size_t n, char *o) {
    size_t k = 0, i = 0;
    while (i < n) {
        char c = s[i];
        if (c == '<') {
            if (starts(s, i, n, "<!--")) { i = find(s, i + 4, n, "-->"); continue; }
            if (starts(s, i, n, "<ref")) {
                size_t e = i; while (e < n && s[e] != '>') e++;
                if (e < n && s[e - 1] == '/') { i = e + 1; continue; }
                i = find(s, e, n, "</ref>"); o[k++] = ' '; continue;
            }
            int done = 0;
            for (int b = 0; blocks[b]; b++) {
                char t[40]; snprintf(t, sizeof t, "<%s", blocks[b]);
                size_t l = strlen(t);
                if (starts(s, i, n, t) && i + l < n && (s[i + l] == '>' || s[i + l] == ' ')) {
                    char ct[40]; snprintf(ct, sizeof ct, "</%s>", blocks[b]);
                    size_t e = i; while (e < n && s[e] != '>') e++;
                    i = (e < n && s[e - 1] == '/') ? e + 1 : find(s, e, n, ct);
                    o[k++] = ' '; done = 1; break;
                }
            }
            if (done) continue;
            if (i + 1 < n && (isalpha((unsigned char)s[i + 1]) || s[i + 1] == '/')) {
                while (i < n && s[i] != '>') i++;
                i++; o[k++] = ' '; continue;
            }
        }
        if (c == '{' && i + 1 < n && s[i + 1] == '{') { i = skip_nested(s, i, n, "{{", "}}"); o[k++] = ' '; continue; }
        if (c == '{' && i + 1 < n && s[i + 1] == '|' && (i == 0 || s[i - 1] == '\n')) { i = skip_nested(s, i, n, "{|", "|}"); o[k++] = ' '; continue; }
        if (c == '[' && i + 1 < n && s[i + 1] == '[') {
            size_t e = skip_nested(s, i, n, "[[", "]]");
            if (e >= n) { o[k++] = ' '; i += 2; continue; }      /* unmatched [[ */
            size_t a = i + 2, b = (e >= 2 && e <= n) ? e - 2 : n;
            if (b > n) b = n;
            /* namespace or interwiki prefix? */
            size_t j = a; if (j < b && s[j] == ':') j++;
            size_t q = j; while (q < b && (isalnum((unsigned char)s[q]) || s[q] == ' ' || s[q] == '-' || s[q] == '_')) q++;
            int ns = (q < b && s[q] == ':' && q - j <= 20);
            if (ns) {
                int keep = !strncasecmp(s + j, "w:", 2) || !strncasecmp(s + j, "wikt:", 5) || !strncasecmp(s + j, "wiktionary:", 11);
                if (!keep) { i = e; o[k++] = ' '; continue; }
            }
            size_t lab = a; int d = 0;
            for (size_t t = a; t < b; t++) { if (s[t] == '[') d++; else if (s[t] == ']') d--; else if (s[t] == '|' && d == 0) lab = t + 1; }
            for (size_t t = lab; t < b; t++) if (s[t] != '[' && s[t] != ']') o[k++] = (s[t] == '\n' || s[t] == '\t' || s[t] == '\r') ? ' ' : s[t];
            i = e; continue;
        }
        if (c == '[' && (starts(s, i, n, "[http") || starts(s, i, n, "[//") || starts(s, i, n, "[ftp"))) {
            size_t e = i; while (e < n && s[e] != ']' && s[e] != ' ' && s[e] != '\n') e++;
            if (e < n && s[e] == ' ') { size_t f = e; while (f < n && s[f] != ']' && s[f] != '\n') f++; memcpy(o + k, s + e, f - e); k += f - e; i = f + 1; }
            else i = e + 1;
            continue;
        }
        if ((c == 'h' && (starts(s, i, n, "http://") || starts(s, i, n, "https://"))) || (c == 'w' && starts(s, i, n, "www."))) {
            while (i < n && !isspace((unsigned char)s[i]) && s[i] != '|' && s[i] != ']') i++;
            o[k++] = ' '; continue;
        }
        if (c == '\'' && i + 1 < n && s[i + 1] == '\'') { while (i < n && s[i] == '\'') i++; continue; }
        if (c == '&') {
            size_t e = i + 1; while (e < n && e - i < 12 && (isalnum((unsigned char)s[e]) || s[e] == '#')) e++;
            if (e < n && s[e] == ';' && e > i + 1) { i = e + 1; o[k++] = ' '; continue; }
        }
        if (c == '_' && i + 1 < n && s[i + 1] == '_') {
            size_t e = i + 2; while (e < n && isupper((unsigned char)s[e])) e++;
            if (e + 1 < n && s[e] == '_' && s[e + 1] == '_') { i = e + 2; continue; }
        }
        o[k++] = (c == '\t' || c == '\n' || c == '\r') ? ' ' : c;
        i++;
    }
    return k;
}

int main(int argc, char **argv) {
    if (argc < 3) { fprintf(stderr, "usage: wikistrip SOURCE out1 [out2 ...]\n"); return 1; }
    const char *src = argv[1]; int no = argc - 2; FILE **outs = malloc(no * sizeof(FILE *));
    for (int i = 0; i < no; i++) { outs[i] = fopen(argv[i + 2], "w"); if (!outs[i]) { perror(argv[i + 2]); return 1; } }
    char *line = NULL; size_t lcap = 0; ssize_t r;
    char title[512] = ""; int ns = -1, redirect = 0, intext = 0; size_t rl = 0; long pages = 0, kept = 0;
    while ((r = getline(&line, &lcap, stdin)) != -1) {
        char *p = line; while (*p == ' ') p++;
        if (!intext) {
            if (!strncmp(p, "<title>", 7)) { char *e = strstr(p, "</title>"); size_t l = e ? (size_t)(e - p - 7) : 0; if (l > 500) l = 500; memcpy(title, p + 7, l); title[l] = 0; ns = -1; redirect = 0; continue; }
            if (!strncmp(p, "<ns>", 4)) { ns = atoi(p + 4); continue; }
            if (!strncmp(p, "<redirect", 9)) { redirect = 1; continue; }
            if (!strncmp(p, "<text", 5)) {
                char *g = strchr(p, '>'); if (!g) continue;
                if (g[-1] == '/') continue;              /* empty <text /> */
                intext = 1; rl = 0; p = g + 1;
                r = strlen(p);
            } else continue;
        }
        char *e = strstr(p, "</text>");
        size_t l = e ? (size_t)(e - p) : strlen(p);
        if (rl + l + 2 > rcap) { rcap = (rl + l + 2) * 2; raw = realloc(raw, rcap); }
        memcpy(raw + rl, p, l); rl += l;
        if (e) {
            intext = 0; pages++;
            if (ns == 0 && !redirect && rl > 0) {
                if (rl + 1 > tcap) { tcap = rl * 2 + 1; txt = realloc(txt, tcap); }
                size_t tl = unescape(raw, rl, txt);
                if (tl * 2 + 16 > rescap) { rescap = tl * 2 + 16; res = realloc(res, rescap); }
                size_t ol = strip(txt, tl, res);
                char tt[512]; size_t ttl = unescape(title, strlen(title), tt); tt[ttl] = 0;
                for (char *q = tt; *q; q++) if (*q == '\t') *q = ' ';
                FILE *o = outs[kept % no]; kept++;
                fprintf(o, "%s\t%s\t", src, tt); fwrite(res, 1, ol, o); fputc('\n', o);
            }
        }
    }
    for (int i = 0; i < no; i++) fclose(outs[i]);
    fprintf(stderr, "pages %ld kept %ld\n", pages, kept);
    return 0;
}
