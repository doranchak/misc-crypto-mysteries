/* partial: fix k correct codes (random subset), anneal the rest; report best score vs k */
#include "qsolve_lib.h"
int main(int argc, char **argv){
  FILE *f = fopen(argv[1], "r"); char line[20000];
  fgets(line, sizeof line, f); { char *p = strtok(line, " \n"); while(p){ y[N++] = atoi(p); p = strtok(0, " \n"); } }
  fgets(line, sizeof line, f); { char *p = strtok(line, " \n"); while(p){ wl[nw++] = atoi(p); p = strtok(0, " \n"); } }
  fclose(f);
  char fn[512]; sprintf(fn, "%s.bi", argv[2]); loadf(fn, &bi[0][0], 729); sprintf(fn, "%s.q4", argv[2]); loadf(fn, q4, 531441);
  P = 36; long iters = atol(argv[4]); double T0 = atof(argv[5]), T1 = atof(argv[6]); int kk = atoi(argv[7]); rs += atoi(argv[8]);
  for(int i = 0; i < 52; i++){ S2[i] = bi[26][i % 26]; E2[i] = bi[i % 26][26]; for(int j = 0; j < 52; j++) BB[i][j] = bi[i % 26][j % 26]; }
  { int t = 0; for(int w = 0; w < nw; w++){ for(int j = 0; j < wl[w]; j++, t++){ st[t] = (j == 0); en[t] = (j == wl[w] - 1); if(j < wl[w] - 1){ pa[npair] = t; pcol[npair] = t % P; npair++; } } } }
  int tpos[26], tkey[64]; FILE *g = fopen(argv[3], "r"); fgets(line, sizeof line, g); fgets(line, sizeof line, g); char *p = strtok(line, ",\n"); for(int i = 0; i < 26; i++){ tpos[i] = atoi(p); p = strtok(0, ",\n"); }
  fgets(line, sizeof line, g); p = strtok(line, ",\n"); for(int i = 0; i < P; i++){ tkey[i] = atoi(p); p = strtok(0, ",\n"); }
  int r0 = tkey[0]; for(int i = 0; i < 26; i++) tpos[i] = (tpos[i] - r0 + 26) % 26;
  int ord[26]; for(int i = 0; i < 26; i++) ord[i] = i;
  int NT = getenv("NT") ? atoi(getenv("NT")) : 3; for(int tr = 0; tr < NT; tr++){
    for(int i = 25; i > 0; i--){ int j = xr() % (i + 1); int t = ord[i]; ord[i] = ord[j]; ord[j] = t; }
    if(getenv("TOPFREQ")){ int cnt[26] = {0}; for(int t = 0; t < N; t++) cnt[y[t]]++; for(int i = 0; i < 26; i++) ord[i] = i;
      for(int i = 0; i < 26; i++) for(int j = i + 1; j < 26; j++) if(cnt[ord[j]] > cnt[ord[i]]){ int t = ord[i]; ord[i] = ord[j]; ord[j] = t; }
      for(int i = 25; i > kk; i--){ int j = kk + xr() % (i - kk + 1); int t = ord[i]; ord[i] = ord[j]; ord[j] = t; } }
    int pos[26]; memcpy(pos, tpos, sizeof pos);
    int fr[26], nf = 26 - kk; for(int i = 0; i < nf; i++) fr[i] = ord[kk + i];   /* free codes */
    int vals[26]; for(int i = 0; i < nf; i++) vals[i] = pos[fr[i]];
    for(int i = nf - 1; i > 0; i--){ int j = xr() % (i + 1); int t = vals[i]; vals[i] = vals[j]; vals[j] = t; }
    for(int i = 0; i < nf; i++) pos[fr[i]] = vals[i];
    double cur = dp(pos, 0), best = cur;
    for(long it = 0; it < iters; it++){
      double Tt = T0 * pow(T1 / T0, (double)it / iters);
      if(nf < 2) break;
      int a = fr[xr() % nf], b = fr[xr() % nf]; if(a == b) continue;
      int tmp = pos[a]; pos[a] = pos[b]; pos[b] = tmp;
      double s = dp(pos, 0);
      if(s >= cur || ur() < exp((s - cur) / Tt)){ cur = s; if(s > best) best = s; } else { tmp = pos[a]; pos[a] = pos[b]; pos[b] = tmp; }
    }
    int ok = 0; for(int i = 0; i < 26; i++) ok += pos[i] == tpos[i];
    printf("k=%2d best %.1f final_ok %d\n", kk, best, ok); fflush(stdout);
  }
}
