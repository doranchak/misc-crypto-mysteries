/* isoscan: find windows of letters-only text whose repetition pattern equals the given pattern string.
   usage: isoscan PATTERN maxdiff < letters.txt  (letters a-z only, any case)  */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
int main(int argc, char **argv){
  const char *P = argv[1]; int n = strlen(P), md = argc > 2 ? atoi(argv[2]) : 0; int pat[64];
  for(int i = 0; i < n; i++){ pat[i] = i; for(int j = 0; j < i; j++) if(P[j] == P[i]){ pat[i] = j; break; } }
  size_t cap = 1 << 26, len = 0; char *s = malloc(cap); int ch;
  while((ch = getchar()) != EOF){ if(ch >= 'A' && ch <= 'Z') ch += 32; if(ch >= 'a' && ch <= 'z'){ if(len == cap){ cap *= 2; s = realloc(s, cap); } s[len++] = ch; } }
  for(size_t p = 0; p + n <= len; p++){
    int bad = 0; int first[26]; for(int i = 0; i < 26; i++) first[i] = -1;
    for(int i = 0; i < n && bad <= md; i++){ int c = s[p+i] - 'a'; int f = first[c]; if(f < 0){ first[c] = i; f = i; } if(f != pat[i]) bad++; }
    if(bad <= md){ printf("%d %.*s\n", bad, n, s + p); }
  }
}
