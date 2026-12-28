/* Crib-driven software bombe for a 3-rotor Enigma (Enigma I / M3).
 *
 * Usage: bombe <ciphertext> <crib> <rotorL> <rotorM> <rotorR> <reflector>
 *   rotors are 1..8 (I..VIII), reflector A, B or C.
 * Searches every rotor offset (position minus ring) for the three rotors and
 * every distinct stepping pattern (right/middle notch timing), and for each
 * one tests whether a plugboard exists that maps the crib onto the ciphertext.
 * Plugboard test = Turing/Welchman style: hypothesise the partner of the
 * most-connected menu letter, propagate P(c_i) = S_i(P(p_i)) along every crib
 * edge, keep the hypothesis only if no contradiction appears.
 * Prints every surviving configuration with its full implied plugboard.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static const char *WIR[9] = {"",
    "EKMFLGDQVZNTOWYHXUSPAIBRCJ", "AJDKSIRUXBLHWTMCQGZNPYFVOE",
    "BDFHJLCPRTXVZNYEIWGAKMUSQO", "ESOVPZJAYQUIRHXLNFTGKDCMWB",
    "VZBRGITYUPSDNHLXAWMJQOFECK", "JPGVOUMFYQBENHZRDKASXLICTW",
    "NZJHGRCXMYSWBOUFAIVLPEKQDT", "FKQHTLXOCBJSPDZRAMEWNIUYGV"};
static const char *NOT[9] = {"", "Q", "E", "V", "J", "Z", "ZM", "ZM", "ZM"};
static const char *REF[3] = {"EJMZALYXVBWFCRQUONTSPIKHGD",
                             "YRUHQSLDPXNGOKMIEBFZCWVJAT",
                             "FVPJIAOYEDRZXWGCTKUQSBNMHL"};

static unsigned char T[26 * 26 * 26][26]; /* scrambler per offset triple */
static int N;                             /* message length */
static int P_[128], C_[128];

static int isnotch(int rotor, int pos) { return strchr(NOT[rotor], 'A' + pos) != NULL; }

static void build_table(int rl, int rm, int rr, int ref) {
    int fw[3][26], bw[3][26], rot[3] = {rl, rm, rr};
    for (int k = 0; k < 3; k++)
        for (int i = 0; i < 26; i++) {
            fw[k][i] = WIR[rot[k]][i] - 'A';
            bw[k][fw[k][i]] = i;
        }
    for (int oL = 0; oL < 26; oL++)
        for (int oM = 0; oM < 26; oM++)
            for (int oR = 0; oR < 26; oR++) {
                int o[3] = {oL, oM, oR};
                unsigned char *t = T[(oL * 26 + oM) * 26 + oR];
                for (int x0 = 0; x0 < 26; x0++) {
                    int x = x0;
                    for (int k = 2; k >= 0; k--) x = (fw[k][(x + o[k]) % 26] - o[k] + 26) % 26;
                    x = REF[ref][x] - 'A';
                    for (int k = 0; k < 3; k++) x = (bw[k][(x + o[k]) % 26] - o[k] + 26) % 26;
                    t[x0] = (unsigned char)x;
                }
            }
}

/* Menu: adjacency list of (other letter, position). */
static int adjN[26], adjO[26][256], adjI[26][256];

static int pb[26];
static int queue[64];

static int assign(int x, int y, int *qn) {
    if (pb[x] == y) return 1;
    if (pb[x] != -1 || pb[y] != -1) return 0;
    pb[x] = y; pb[y] = x;
    queue[(*qn)++] = x;
    if (x != y) queue[(*qn)++] = y;
    return 1;
}

/* dl/dm/dr: per-position offset deltas from the start offsets */
static int dl[128], dm[128], dr[128];

static int test(int oL, int oM, int oR, int start, int h) {
    for (int i = 0; i < 26; i++) pb[i] = -1;
    int qn = 0, qh = 0;
    if (!assign(start, h, &qn)) return 0;
    while (qh < qn) {
        int x = queue[qh++];
        int px = pb[x];
        for (int e = 0; e < adjN[x]; e++) {
            int i = adjI[x][e], other = adjO[x][e];
            int idx = (((oL + dl[i]) % 26) * 26 + (oM + dm[i]) % 26) * 26 + (oR + dr[i]) % 26;
            int want = T[idx][px];
            if (!assign(other, want, &qn)) return 0;
        }
    }
    return 1;
}

int main(int argc, char **argv) {
    if (argc < 7) { fprintf(stderr, "usage\n"); return 1; }
    const char *ct = argv[1], *cr = argv[2];
    int rl = atoi(argv[3]), rm = atoi(argv[4]), rr = atoi(argv[5]);
    int ref = argv[6][0] - 'A';
    N = strlen(ct);
    if ((int)strlen(cr) != N) { fprintf(stderr, "length mismatch\n"); return 1; }
    for (int i = 0; i < N; i++) { C_[i] = ct[i] - 'A'; P_[i] = cr[i] - 'A'; }
    for (int i = 0; i < N; i++) {
        int a = P_[i], b = C_[i];
        adjO[a][adjN[a]] = b; adjI[a][adjN[a]++] = i;
        adjO[b][adjN[b]] = a; adjI[b][adjN[b]++] = i;
    }
    int start = 0;
    for (int x = 1; x < 26; x++) if (adjN[x] > adjN[start]) start = x;
    build_table(rl, rm, rr, ref);

    /* distinct stepping patterns: simulate real positions pM, pR (left pos irrelevant
     * except via offset); offsets measured relative to the starting offsets. */
    static int seen[26 * 26][3][128];
    int nseen = 0;
    int pat_pM[676], pat_pR[676];
    for (int pM = 0; pM < 26; pM++)
        for (int pR = 0; pR < 26; pR++) {
            int l = 0, m = pM, r = pR, L = 0, M = 0, R = 0;
            int cur[3][128];
            for (int i = 0; i < N; i++) {
                /* key press: stepping before encipherment */
                if (isnotch(rm, m)) { l = (l + 1) % 26; m = (m + 1) % 26; L++; M++; }
                else if (isnotch(rr, r)) { m = (m + 1) % 26; M++; }
                r = (r + 1) % 26; R++;
                cur[0][i] = L % 26; cur[1][i] = M % 26; cur[2][i] = R % 26;
            }
            int dup = 0;
            for (int s = 0; s < nseen && !dup; s++)
                if (!memcmp(seen[s][0], cur[0], N * sizeof(int)) &&
                    !memcmp(seen[s][1], cur[1], N * sizeof(int)) &&
                    !memcmp(seen[s][2], cur[2], N * sizeof(int))) dup = 1;
            if (!dup) {
                memcpy(seen[nseen], cur, sizeof(cur));
                pat_pM[nseen] = pM; pat_pR[nseen] = pR; nseen++;
            }
        }
    long tested = 0, hits = 0;
    for (int s = 0; s < nseen; s++) {
        memcpy(dl, seen[s][0], sizeof(dl)); memcpy(dm, seen[s][1], sizeof(dm)); memcpy(dr, seen[s][2], sizeof(dr));
        for (int oL = 0; oL < 26; oL++)
            for (int oM = 0; oM < 26; oM++)
                for (int oR = 0; oR < 26; oR++) {
                    tested++;
                    for (int h = 0; h < 26; h++) {
                        if (test(oL, oM, oR, start, h)) {
                            hits++;
                            /* report: positions pM,pR as simulated; rings = pos - offset; left ring A */
                            int pL = oL, ringM = (pat_pM[s] - oM + 26) % 26, ringR = (pat_pR[s] - oR + 26) % 26;
                            printf("HIT rotors %d %d %d ref %c start %c%c%c rings A%c%c plug ",
                                   rl, rm, rr, 'A' + ref, 'A' + pL, 'A' + pat_pM[s], 'A' + pat_pR[s],
                                   'A' + ringM, 'A' + ringR);
                            int npairs = 0;
                            for (int x = 0; x < 26; x++)
                                if (pb[x] > x) { printf("%c%c ", 'A' + x, 'A' + pb[x]); npairs++; }
                            printf(" (%d pairs; unset:", npairs);
                            for (int x = 0; x < 26; x++) if (pb[x] == -1) printf("%c", 'A' + x);
                            printf(")\n");
                            fflush(stdout);
                        }
                    }
                }
    }
    fprintf(stderr, "rotors %d %d %d ref %c: %d step patterns, %ld configs, %ld hits\n",
            rl, rm, rr, 'A' + ref, nseen, tested, hits);
    return 0;
}
