# Build index.html from the template, embedding the word list for the lattice solver.
import json, sys, os
here=os.path.dirname(os.path.abspath(sys.argv[0]))
t=open(os.path.join(here,'report_template.html')).read()
w=open(os.path.join(here,'wordlist_15k.txt')).read().strip()
assert '/*__WORDS__*/""' in t
t=t.replace('/*__WORDS__*/""',json.dumps(w))
open(os.path.join(here,'..','index.html'),'w').write(t)
print('written',len(t))
