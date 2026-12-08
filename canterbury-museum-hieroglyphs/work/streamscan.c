/* streamscan: read letters (a-z) from stdin, test every window of length n against a glyph
   string under the many-to-one "font" model (each letter always -> same glyph).
   usage: streamscan GLYPHSTRING [plantpos]   prints: windows consistent  (+ hit offsets, max 20) */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
int main(int argc,char**argv){
  const char*g=argv[1]; int n=strlen(g);
  size_t cap=1<<26,len=0; unsigned char*t=malloc(cap); int c;
  while((c=getchar())!=EOF){ if(c>='A'&&c<='Z')c+=32; if(c>='a'&&c<='z'){ if(len==cap){cap*=2;t=realloc(t,cap);} t[len++]=c; } }
  long hits=0; int shown=0;
  for(size_t i=0;i+n<=len;i++){
    char m[26]; memset(m,0,26); int ok=1;
    for(int j=0;j<n;j++){ int l=t[i+j]-'a'; if(!m[l]) m[l]=g[j]; else if(m[l]!=g[j]){ok=0;break;} }
    if(ok){ hits++; if(shown<20){ printf("hit %zu\n",i); shown++; } }
  }
  printf("letters %zu windows %zu consistent %ld\n",len,len>=n?len-n+1:0,hits);
  return 0;
}
