/* basin: start annealing from truth with m codes scrambled; success rate vs m */
#include "qsolve_lib.h"
int main(int argc, char **argv){
  FILE *f = fopen(argv[1], "r"); char line[20000];
  fgets(line, sizeof line, f); { char *p = strtok(line, " \n"); while(p){ y[N++] = atoi(p); p = strtok(0, " \n"); } }
  fgets(line, sizeof line, f); { char *p = strtok(line, " \n"); while(p){ wl[nw++] = atoi(p); p = strtok(0, " \n"); } }
  fclose(f);
  char fn[512]; sprintf(fn, "%s.bi", argv[2]); loadf(fn, &bi[0][0], 729); sprintf(fn, "%s.q4", argv[2]); loadf(fn, q4, 531441);
  P = 36; long iters = atol(argv[4]); double T0 = atof(argv[5]), T1 = atof(argv[6]);
  for(int i = 0; i < 52; i++){ S2[i] = bi[26][i % 26]; E2[i] = bi[i % 26][26]; for(int j = 0; j < 52; j++) BB[i][j] = bi[i % 26][j % 26]; }
  { int t = 0; for(int w = 0; w < nw; w++){ for(int j = 0; j < wl[w]; j++, t++){ st[t] = (j == 0); en[t] = (j == wl[w] - 1); if(j < wl[w] - 1){ pa[npair] = t; pcol[npair] = t % P; npair++; } } } }
  int tpos[26], tkey[64]; FILE *g = fopen(argv[3], "r"); fgets(line, sizeof line, g); fgets(line, sizeof line, g); char *p = strtok(line, ",\n"); for(int i = 0; i < 26; i++){ tpos[i] = atoi(p); p = strtok(0, ",\n"); }
  fgets(line, sizeof line, g); p = strtok(line, ",\n"); for(int i = 0; i < P; i++){ tkey[i] = atoi(p); p = strtok(0, ",\n"); }
  int r0 = tkey[0]; for(int i = 0; i < 26; i++) tpos[i] = (tpos[i] - r0 + 26) % 26;
  double truth = dp(tpos, 0);
  int ord[26]; for(int i = 0; i < 26; i++) ord[i] = i;
  for(int m = 6; m <= 26; m += 2){
    int ok = 0, T = 10;
    for(int tr = 0; tr < T; tr++){
      int pos[26]; memcpy(pos, tpos, sizeof pos);
      for(int i = 25; i > 0; i--){ int j = xr() % (i + 1); int t = ord[i]; ord[i] = ord[j]; ord[j] = t; }
      int vals[26]; for(int i = 0; i < m; i++) vals[i] = pos[ord[i]];
      for(int i = m - 1; i > 0; i--){ int j = xr() % (i + 1); int t = vals[i]; vals[i] = vals[j]; vals[j] = t; }
      for(int i = 0; i < m; i++) pos[ord[i]] = vals[i];
      double cur = dp(pos, 0);
      for(long it = 0; it < iters; it++){
        double Tt = T0 * pow(T1 / T0, (double)it / iters);
        int a = xr() % 26, b = xr() % 26; if(a == b) continue;
        int tmp = pos[a]; pos[a] = pos[b]; pos[b] = tmp;
        double s = dp(pos, 0);
        if(s >= cur || ur() < exp((s - cur) / Tt)) cur = s; else { tmp = pos[a]; pos[a] = pos[b]; pos[b] = tmp; }
      }
      if(cur >= truth - 1e-3) ok++;
    }
    printf("m=%2d success %d/%d\n", m, ok, T); fflush(stdout);
  }
}
