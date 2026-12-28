/* keycrypt: solve a short no-space monoalphabetic cryptogram (the 36-letter key pattern) with letter 4-grams */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
float q[26*26*26*26]; unsigned long long rs = 88172645463325252ULL;
static unsigned xr(void){ rs ^= rs << 13; rs ^= rs >> 7; rs ^= rs << 17; return (unsigned)rs; }
int main(int argc, char **argv){
  FILE *f = fopen(argv[1], "rb"); fread(q, 4, 26*26*26*26, f); fclose(f);
  const char *ct = argv[2]; int n = strlen(ct), c[64]; for(int i = 0; i < n; i++) c[i] = ct[i] - 'A';
  int R = atoi(argv[3]); rs += atoi(argv[4]);
  for(int r = 0; r < R; r++){
    int m[26]; for(int i = 0; i < 26; i++) m[i] = i; for(int i = 25; i > 0; i--){ int j = xr() % (i + 1); int t = m[i]; m[i] = m[j]; m[j] = t; }
    double sc = 0; for(int i = 0; i + 3 < n; i++) sc += q[((m[c[i]]*26+m[c[i+1]])*26+m[c[i+2]])*26+m[c[i+3]]];
    double best = sc; int bm[26]; memcpy(bm, m, sizeof m);
    for(int it = 0; it < 200000; it++){
      double T = 3.0 * (1 - it / 200000.0) + 0.02; int a = xr() % 26, b = xr() % 26; if(a == b) continue;
      int t = m[a]; m[a] = m[b]; m[b] = t;
      double s = 0; for(int i = 0; i + 3 < n; i++) s += q[((m[c[i]]*26+m[c[i+1]])*26+m[c[i+2]])*26+m[c[i+3]]];
      if(s >= sc || (xr() % 100000) / 100000.0 < exp((s - sc) / T)){ sc = s; if(s > best){ best = s; memcpy(bm, m, sizeof m); } } else { t = m[a]; m[a] = m[b]; m[b] = t; }
    }
    printf("%.2f ", best); for(int i = 0; i < n; i++) putchar('A' + bm[c[i]]); putchar('\n');
  }
}
