/* landscape: score of true pos with m codes scrambled (avg over trials) */
#include "qsolve_lib.h"
int main(int argc, char **argv){
  FILE *f = fopen(argv[1], "r"); char line[20000];
  fgets(line, sizeof line, f); { char *p = strtok(line, " \n"); while(p){ y[N++] = atoi(p); p = strtok(0, " \n"); } }
  fgets(line, sizeof line, f); { char *p = strtok(line, " \n"); while(p){ wl[nw++] = atoi(p); p = strtok(0, " \n"); } }
  fclose(f);
  char fn[512]; sprintf(fn, "%s.bi", argv[2]); loadf(fn, &bi[0][0], 729); sprintf(fn, "%s.q4", argv[2]); loadf(fn, q4, 531441);
  if(getenv("KEYLM")){ keylm = 1; sprintf(fn, "%s.kuni", getenv("KEYLM")); loadf(fn, KU, 26); sprintf(fn, "%s.kbi", getenv("KEYLM")); loadf(fn, &KB[0][0], 676); }
  P = 36;
  for(int i = 0; i < 52; i++){ S2[i] = bi[26][i % 26]; E2[i] = bi[i % 26][26]; for(int j = 0; j < 52; j++) BB[i][j] = bi[i % 26][j % 26]; }
  { int t = 0; for(int w = 0; w < nw; w++){ for(int j = 0; j < wl[w]; j++, t++){ st[t] = (j == 0); en[t] = (j == wl[w] - 1); if(j < wl[w] - 1){ pa[npair] = t; pcol[npair] = t % P; npair++; } } } }
  int tpos[26]; FILE *g = fopen(argv[3], "r"); fgets(line, sizeof line, g); fgets(line, sizeof line, g); char *p = strtok(line, ",\n"); for(int i = 0; i < 26; i++){ tpos[i] = atoi(p); p = strtok(0, ",\n"); }
  /* count per code */
  int cnt[26] = {0}; for(int t = 0; t < N; t++) cnt[y[t]]++;
  int ord[26]; for(int i = 0; i < 26; i++) ord[i] = i;
  for(int m = 0; m <= 26; m += 2){
    double sum = 0, mx = -1e9; int T = 40;
    for(int tr = 0; tr < T; tr++){
      int pos[26]; memcpy(pos, tpos, sizeof pos);
      /* choose m random codes and permute their positions randomly (derangement-ish) */
      for(int i = 25; i > 0; i--){ int j = xr() % (i + 1); int t = ord[i]; ord[i] = ord[j]; ord[j] = t; }
      int vals[26]; for(int i = 0; i < m; i++) vals[i] = pos[ord[i]];
      for(int i = m - 1; i > 0; i--){ int j = xr() % (i + 1); int t = vals[i]; vals[i] = vals[j]; vals[j] = t; }
      for(int i = 0; i < m; i++) pos[ord[i]] = vals[i];
      double s = dp(pos, 0); sum += s; if(s > mx) mx = s;
    }
    printf("scrambled %2d: mean %.1f max %.1f\n", m, sum / T, mx);
  }
}
