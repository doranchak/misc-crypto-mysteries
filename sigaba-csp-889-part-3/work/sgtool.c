/* sgtool: command-line en/decryption with the C port (same interface idea as sigaba.jar)
 * usage: sgtool 889|2900 e|d KEY TEXT    (prints output and stepping masks) */
#include "sigaba.h"
int main(int argc, char **argv) {
    if (argc < 5) { fprintf(stderr, "usage: sgtool 889|2900 e|d KEY TEXT [steps]\n"); return 1; }
    sg_init();
    sg_key K; if (sg_parse_key(argv[3], &K, atoi(argv[1]))) { fprintf(stderr, "bad key\n"); return 1; }
    int in[4096], out[4096], st[4096];
    int n = sg_str2v(argv[4], in);
    sg_crypt(&K, argv[2][0] == 'd', in, out, n, st);
    for (int i = 0; i < n; i++) putchar('A' + out[i]);
    putchar('\n');
    if (argc > 5) { for (int i = 0; i < n; i++) printf("%d%d%d%d%d ", st[i]&1, st[i]>>1&1, st[i]>>2&1, st[i]>>3&1, st[i]>>4&1); putchar('\n'); }
    return 0;
}
