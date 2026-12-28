/* anchsolve.c - anchored annealing for c = sigma(p + k[i mod P]).
   The NA most frequent codes are pinned at relative ring positions (0, d1, d2, ...); arrangement number
   'arr' enumerates all ordered choices of distinct offsets.  The other codes are annealed with the exact
   key DP (k0 = 0).  Finally the frame is fixed by trying all 26 ring rotations with k0 free, then a 4-gram polish.
   usage: anchsolve ct.txt lmprefix iters T0 T1 NA arr_from arr_to seed [truth]                             */
#include "qlib2.h"
double dpfree(int *pos, int *key){ /* best over rotations: rotate pos by r (k0 = 0 frame equivalently k0 = -r) */
  double best = -1e30; int bp[26], bk[64];
  for(int r = 0; r < 26; r++){ int p2[26], k2[64]; for(int i = 0; i < 26; i++) p2[i] = (pos[i] + r) % 26; double s = dp(p2, k2); if(s > best){ best = s; memcpy(bp, p2, sizeof bp); memcpy(bk, k2, sizeof bk); } }
  memcpy(pos, bp, sizeof bp); memcpy(key, bk, sizeof(int) * P); return best;
}
int main(int argc, char **argv){
  FILE *f = fopen(argv[1], "r"); char line[20000];
  fgets(line, sizeof line, f); { char *p = strtok(line, " \n"); while(p){ y[N++] = atoi(p); p = strtok(0, " \n"); } }
  fgets(line, sizeof line, f); { char *p = strtok(line, " \n"); while(p){ wl[nw++] = atoi(p); p = strtok(0, " \n"); } }
  fclose(f);
  char fn[512]; sprintf(fn, "%s.bi", argv[2]); loadf(fn, &bi[0][0], 729); sprintf(fn, "%s.q4", argv[2]); loadf(fn, q4, 531441);
  P = getenv("P") ? atoi(getenv("P")) : 36; long iters = atol(argv[3]); double T0 = atof(argv[4]), T1 = atof(argv[5]);
  int NA = atoi(argv[6]); long a0 = atol(argv[7]), a1 = atol(argv[8]); rs += 104729ULL * atoi(argv[9]);
  for(int i = 0; i < 52; i++){ S2[i] = bi[26][i % 26]; E2[i] = bi[i % 26][26]; for(int j = 0; j < 52; j++) BB[i][j] = bi[i % 26][j % 26]; }
  { int t = 0; for(int w = 0; w < nw; w++){ for(int j = 0; j < wl[w]; j++, t++){ st[t] = (j == 0); en[t] = (j == wl[w] - 1); if(j < wl[w] - 1){ pa[npair] = t; pcol[npair] = t % P; npair++; } } } }
  setup_model(argv[2]);
  int tpos[26], tkey[64], havetruth = 0;
  if(argc > 10){ FILE *g = fopen(argv[10], "r"); fgets(line, sizeof line, g); fgets(line, sizeof line, g); char *p = strtok(line, ",\n"); for(int i = 0; i < 26; i++){ tpos[i] = atoi(p); p = strtok(0, ",\n"); }
    fgets(line, sizeof line, g); p = strtok(line, ",\n"); for(int i = 0; i < P; i++){ tkey[i] = atoi(p); p = strtok(0, ",\n"); } fclose(g); havetruth = 1;
    int r = tkey[0]; for(int i = 0; i < 26; i++) tpos[i] = (tpos[i] - r + 26) % 26; for(int i = 0; i < P; i++) tkey[i] = (tkey[i] - r + 26) % 26; }
  int cnt[26] = {0}, ord[26]; for(int t = 0; t < N; t++) cnt[y[t]]++; for(int i = 0; i < 26; i++) ord[i] = i;
  for(int i = 0; i < 26; i++) for(int j = i + 1; j < 26; j++) if(cnt[ord[j]] > cnt[ord[i]] || (cnt[ord[j]] == cnt[ord[i]] && ord[j] < ord[i])){ int t = ord[i]; ord[i] = ord[j]; ord[j] = t; }
  if(getenv("ANCH")){ char b[200]; strcpy(b, getenv("ANCH")); char *p = strtok(b, ","); int i = 0; while(p){ ord[i++] = atoi(p); p = strtok(0, ","); } }
  for(long arr = a0; arr < a1; arr++){
    /* decode arrangement: offsets d1..d_{NA-1} distinct, nonzero */
    int off[8]; off[0] = 0; long x = arr; int ok = 1;
    for(int j = 1; j < NA; j++){ int base = 26 - j; int v = x % base; x /= base;
      /* v-th free value among 1..25 not used */
      int c = -1; for(int val = 1; val < 26; val++){ int used = 0; for(int q = 1; q < j; q++) if(off[q] == val) used = 1; if(!used){ if(v == 0){ c = val; break; } v--; } }
      off[j] = c; }
    if(x) ok = 0; if(!ok) break;
    int pos[26], used[26] = {0}, isfree[26]; for(int i = 0; i < 26; i++) isfree[i] = 1;
    for(int j = 0; j < NA; j++){ pos[ord[j]] = off[j]; used[off[j]] = 1; isfree[ord[j]] = 0; }
    int fr[26], nf = 0, vals[26], nv = 0; for(int i = 0; i < 26; i++) if(isfree[i]) fr[nf++] = i; for(int v = 0; v < 26; v++) if(!used[v]) vals[nv++] = v;
    for(int i = nv - 1; i > 0; i--){ int j = xr() % (i + 1); int t = vals[i]; vals[i] = vals[j]; vals[j] = t; }
    for(int i = 0; i < nf; i++) pos[fr[i]] = vals[i];
    double cur = dpscore(pos), best = cur; int bpos[26]; memcpy(bpos, pos, sizeof pos);
    for(long it = 0; it < iters; it++){
      double Tt = T0 * pow(T1 / T0, (double)it / iters);
      int a = fr[xr() % nf], b = fr[xr() % nf]; if(a == b) continue;
      int tmp = pos[a]; pos[a] = pos[b]; pos[b] = tmp;
      double s = dpscore(pos);
      if(s >= cur || ur() < exp((s - cur) / Tt)){ cur = s; if(s > best){ best = s; memcpy(bpos, pos, sizeof pos); } } else { tmp = pos[a]; pos[a] = pos[b]; pos[b] = tmp; }
    }
    int key[64]; double s = dpfree(bpos, key);
    /* unpinned greedy polish with DP score */
    int improved = 1; while(improved){ improved = 0; for(int a = 0; a < 26; a++) for(int b = a + 1; b < 26; b++){ int tmp = bpos[a]; bpos[a] = bpos[b]; bpos[b] = tmp; double s2 = dp(bpos, 0); if(s2 > s + 1e-6){ s = s2; improved = 1; } else { tmp = bpos[a]; bpos[a] = bpos[b]; bpos[b] = tmp; } } }
    s = dpfree(bpos, key);
    double q = q4score(bpos, key);
    int ca = -1; if(havetruth){ ca = 0; for(int i = 0; i < 26; i++) ca += bpos[i] == tpos[i]; }
    printf("arr %ld off", arr); for(int j = 0; j < NA; j++) printf(" %d", off[j]); printf(" dp %.2f q4 %.2f ok %d pos ", s, q, ca);
    for(int i = 0; i < 26; i++) printf("%d%c", bpos[i], i < 25 ? ',' : ' '); printf("key "); for(int i = 0; i < P; i++) printf("%d%c", key[i], i < P - 1 ? ',' : '\n'); fflush(stdout);
  }
}
