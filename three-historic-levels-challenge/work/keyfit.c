/* keyfit: for each candidate 36-letter key on stdin, find the best code->letter table (SA on q4 score, keys fixed)
   usage: keyfit ct.txt lmprefix iters restarts < keys.txt                                                 */
#include "qsolve_lib.h"
int main(int argc, char **argv){
  FILE *f = fopen(argv[1], "r"); char line[20000];
  fgets(line, sizeof line, f); { char *p = strtok(line, " \n"); while(p){ y[N++] = atoi(p); p = strtok(0, " \n"); } }
  fgets(line, sizeof line, f); { char *p = strtok(line, " \n"); while(p){ wl[nw++] = atoi(p); p = strtok(0, " \n"); } }
  fclose(f); char fn[512]; sprintf(fn, "%s.q4", argv[2]); loadf(fn, q4, 531441);
  P = 36; long iters = atol(argv[3]); int R = atoi(argv[4]);
  while(fgets(line, sizeof line, stdin)){
    char *k = strtok(line, " \t\n"); if(!k) continue; char kk[64]; int n = 0; for(char *c = k; *c && n < 36; c++){ if(*c >= 'A' && *c <= 'Z') kk[n++] = *c - 'A'; else if(*c >= 'a' && *c <= 'z') kk[n++] = *c - 'a'; }
    if(n < 36) continue; int key[64]; for(int i = 0; i < 36; i++) key[i] = kk[i];
    double gbest = -1e30; int gpos[26];
    for(int r = 0; r < R; r++){
      int pos[26]; for(int i = 0; i < 26; i++) pos[i] = i; for(int i = 25; i > 0; i--){ int j = xr() % (i + 1); int t = pos[i]; pos[i] = pos[j]; pos[j] = t; }
      double cur = q4score(pos, key), best = cur;
      for(long it = 0; it < iters; it++){ double T = 8.0 * (1.0 - (double)it / iters) + 0.05;
        int a = xr() % 26, b = xr() % 26; if(a == b) continue; int t = pos[a]; pos[a] = pos[b]; pos[b] = t;
        double s = q4score(pos, key); if(s >= cur || ur() < exp((s - cur) / T)){ cur = s; if(s > best){ best = s; if(best > gbest){ gbest = best; memcpy(gpos, pos, sizeof pos); } } } else { t = pos[a]; pos[a] = pos[b]; pos[b] = t; } }
    }
    printf("%.2f %s\n", gbest, k); fflush(stdout);
  }
}
