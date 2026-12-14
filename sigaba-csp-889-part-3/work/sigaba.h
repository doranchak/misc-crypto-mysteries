/* SIGABA CSP-889 / CSP-2900 simulator, a C port of Nils Kopal's reference
 * Sigaba.java (MTC3 challenge files, May 2021), verified against it.
 *
 * Key = cipher rotors (5 x [0-9][NR]), control rotors (5 x [0-9][NR]),
 *       index rotors (5 x [0-4]), cipher positions (5 x A-Z),
 *       control positions (5 x A-Z), index positions (5 x 0-9).
 */
#ifndef SIGABA_H
#define SIGABA_H
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static const char *SG_WIRINGS[10] = {
    "YCHLQSUGBDIXNZKERPVJTAWFOM", "INPXBWETGUYSAOCHVLDMQKZJFR",
    "WNDRIOZPTAXHFJYQBMSVEKUCGL", "TZGHOBKRVUXLQDMPNFWCJYEIAS",
    "YWTAHRQJVLCEXUNGBIPZMSDFOK", "QSLRBTEKOGAICFWYVMHJNXZUDP",
    "CHJDQIGNBSAKVTUOXFWLEPRMZY", "CDFAJXTIMNBEQHSUGRYLWZKVPO",
    "XHFESZDNRBCGKQIJLTVMUOYAPW", "EZJQXMOGYTCSFRIUPVNADLHWBK"};
static const int SG_IDXW[5][10] = {
    {7, 5, 9, 1, 4, 8, 2, 6, 3, 0}, {3, 8, 1, 0, 5, 9, 2, 7, 6, 4},
    {4, 0, 8, 6, 1, 5, 3, 2, 9, 7}, {3, 9, 8, 0, 5, 2, 6, 1, 7, 4},
    {6, 4, 9, 7, 1, 3, 5, 2, 8, 0}};
static const int SG_INDEX_IN_889[26] = {9, 1, 2, 3, 3, 4, 4, 4, 5, 5, 5, 6, 6,
                                        6, 6, 7, 7, 7, 7, 7, 8, 8, 8, 8, 8, 8};
static const int SG_INDEX_IN_2900[26] = {9, 1, 2, 3, 3, 4, 4, 4, 5, 5, 5, 6, 6,
                                         6, 6, -1, -1, -1, 7, 7, 0, 0, 8, 8, 8, 8};
static const int SG_INDEX_OUT[10] = {1, 5, 5, 4, 4, 3, 3, 2, 2, 1};

static int SG_W[10][26], SG_WI[10][26];
static void sg_init(void) {
    for (int r = 0; r < 10; r++)
        for (int i = 0; i < 26; i++) {
            SG_W[r][i] = SG_WIRINGS[r][i] - 'A';
            SG_WI[r][SG_W[r][i]] = i;
        }
}
static inline int md26(int x) { x %= 26; return x < 0 ? x + 26 : x; }
/* rotor r, reversed flag, position p */
static inline int sg_l2r(int r, int rev, int p, int in) {
    if (!rev) return md26(SG_W[r][(in + p) % 26] - p);
    return md26(p - SG_WI[r][md26(p - in)]);
}
static inline int sg_r2l(int r, int rev, int p, int in) {
    if (!rev) return md26(SG_WI[r][(in + p) % 26] - p);
    return md26(p - SG_W[r][md26(p - in)]);
}
/* advance direction: forward orientation moves pos-1 (CSP-889) */
static inline int sg_adv(int rev, int revmotion, int p) {
    return (rev ^ revmotion) ? (p + 1) % 26 : (p + 25) % 26;
}

typedef struct {
    int model; /* 889 or 2900 */
    int cr[5], crev[5], cp[5];
    int kr[5], krev[5], kp[5];
    int ir[5], ip[5];
} sg_key;

static int sg_parse_key(const char *k, sg_key *K, int model) {
    if (strlen(k) != 40) return -1;
    K->model = model;
    for (int i = 0; i < 5; i++) {
        K->cr[i] = k[2 * i] - '0'; K->crev[i] = k[2 * i + 1] == 'R';
        K->kr[i] = k[10 + 2 * i] - '0'; K->krev[i] = k[10 + 2 * i + 1] == 'R';
        K->ir[i] = k[20 + i] - '0';
        K->cp[i] = k[25 + i] - 'A'; K->kp[i] = k[30 + i] - 'A';
        K->ip[i] = k[35 + i] - '0';
    }
    return 0;
}
static void sg_key_str(const sg_key *K, char *out) {
    char *o = out;
    for (int i = 0; i < 5; i++) { *o++ = '0' + K->cr[i]; *o++ = K->crev[i] ? 'R' : 'N'; }
    for (int i = 0; i < 5; i++) { *o++ = '0' + K->kr[i]; *o++ = K->krev[i] ? 'R' : 'N'; }
    for (int i = 0; i < 5; i++) *o++ = '0' + K->ir[i];
    for (int i = 0; i < 5; i++) *o++ = 'A' + K->cp[i];
    for (int i = 0; i < 5; i++) *o++ = 'A' + K->kp[i];
    for (int i = 0; i < 5; i++) *o++ = '0' + K->ip[i];
    *o = 0;
}
static inline int sg_index_path(const sg_key *K, int c) {
    for (int r = 0; r < 5; r++) c = ((SG_IDXW[K->ir[r]][(c + K->ip[r]) % 10] - K->ip[r] + 10) % 10);
    return c;
}
static inline int sg_control_path(const sg_key *K, const int *kp, int c) {
    for (int r = 4; r >= 0; r--) c = sg_r2l(K->kr[r], K->krev[r], kp[r], c);
    return c;
}
/* stepping mask (bit i = cipher rotor i steps) for the current control state */
static int sg_step_mask(const sg_key *K, const int *kp) {
    int mv = 0;
    if (K->model == 889) {
        for (int i = 5; i <= 8; i++)
            mv |= 1 << (SG_INDEX_OUT[sg_index_path(K, SG_INDEX_IN_889[sg_control_path(K, kp, i)])] - 1);
    } else {
        for (int i = 3; i <= 8; i++) {
            int ii = SG_INDEX_IN_2900[sg_control_path(K, kp, i)];
            if (ii != -1) mv |= 1 << (SG_INDEX_OUT[sg_index_path(K, ii)] - 1);
        }
    }
    return mv;
}
static void sg_control_update(const sg_key *K, int *kp) {
    if (kp[2] == 'O' - 'A') {
        if (kp[3] == 'O' - 'A') kp[1] = sg_adv(K->krev[1], 0, kp[1]);
        kp[3] = sg_adv(K->krev[3], 0, kp[3]);
    }
    kp[2] = sg_adv(K->krev[2], 0, kp[2]);
}
/* en/decrypt n letters (0..25). steps (optional) receives stepping masks. */
static void sg_crypt(const sg_key *K, int decrypt, const int *in, int *out, int n, int *steps) {
    int cp[5], kp[5];
    memcpy(cp, K->cp, sizeof cp); memcpy(kp, K->kp, sizeof kp);
    for (int t = 0; t < n; t++) {
        int c = in[t];
        if (decrypt) for (int r = 4; r >= 0; r--) c = sg_r2l(K->cr[r], K->crev[r], cp[r], c);
        else for (int r = 0; r <= 4; r++) c = sg_l2r(K->cr[r], K->crev[r], cp[r], c);
        out[t] = c;
        int mv = sg_step_mask(K, kp);
        if (steps) steps[t] = mv;
        for (int i = 0; i < 5; i++)
            if (mv >> i & 1) {
                int revm = (K->model == 2900 && (i == 1 || i == 3));
                cp[i] = sg_adv(K->crev[i], revm, cp[i]);
            }
        sg_control_update(K, kp);
    }
}
static int sg_str2v(const char *s, int *v) {
    int n = 0;
    for (; *s; s++) if (*s >= 'A' && *s <= 'Z') v[n++] = *s - 'A';
    return n;
}
#endif
