/* For every ordering of the 10 bit positions (and both directions), assume the Bacon table gives A..Z to codes in
   increasing permuted value. Then the cipher alphabet kappa (ring position -> letter) follows; score it by the longest
   cyclic strictly increasing run (a keyword alphabet has a long alphabetical tail). */
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
char rc[26][11]; int best = 0;
int perm[10];
void eval(void){
  int v[26]; for(int i = 0; i < 26; i++){ int x = 0; for(int b = 0; b < 10; b++) x = x * 2 + (rc[i][perm[b]] - '0'); v[i] = x; }
  int rank[26]; for(int i = 0; i < 26; i++){ int r = 0; for(int j = 0; j < 26; j++) if(v[j] < v[i]) r++; rank[i] = r; }
  for(int dir = 0; dir < 2; dir++){
    int k[26]; for(int i = 0; i < 26; i++) k[i] = dir ? 25 - rank[i] : rank[i];
    int run = 1, mx = 1; for(int i = 1; i < 52; i++){ if(k[i % 26] > k[(i - 1) % 26]) run++; else run = 1; if(run > mx) mx = run; if(run >= 26) break; }
    if(mx >= best){ best = mx; printf("run %d dir %d perm", mx, dir); for(int b = 0; b < 10; b++) printf(" %d", perm[b]); printf(" kappa "); for(int i = 0; i < 26; i++) putchar('A' + k[i]); printf("\n"); }
  }
}
void heap(int n){ if(n == 1){ eval(); return; } for(int i = 0; i < n - 1; i++){ heap(n - 1); int j = (n % 2) ? 0 : i; int t = perm[j]; perm[j] = perm[n-1]; perm[n-1] = t; } heap(n - 1); }
int main(void){ FILE *f = fopen("../results/ring_codes.txt", "r"); for(int i = 0; i < 26; i++) fscanf(f, "%10s", rc[i]); for(int b = 0; b < 10; b++) perm[b] = b; heap(10); }
