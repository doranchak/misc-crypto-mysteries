import os
here = os.path.dirname(os.path.abspath(__file__))
ct = open(os.path.join(here, 'ciphertext_queue.txt')).read().strip()
assert len(ct) == 5888 and all(c.isalnum() or c in '+/=' for c in ct)
t = open(os.path.join(here, 'report_template.html'), encoding='utf-8').read()
assert t.count('__CT__') == 1
open(os.path.join(here, '..', 'index.html'), 'w', encoding='utf-8').write(t.replace('__CT__', ct))
print('wrote index.html')
