"""Parse Samuli Kaislaniemi's transcription of the 1862 index to TNA SP 106/1-3 (Elizabethan ciphers)
and pull out the rows for Spain/Portugal agents around 'Resolde, W.'.
Source page (CC BY-NC-SA 3.0, S. Kaislaniemi 2010): src/kaislaniemi_sp106-1-3_index.html
Usage (from the report folder):  python3 -I work/sp106_index.py
Output: results/sp106_index_rows.txt (all rows), results/sp106_index_excerpt.txt (rows that matter here)
"""
import re, html, os
t = open(os.path.join('src', 'kaislaniemi_sp106-1-3_index.html'), encoding='utf-8').read()
rows = []
for code in re.findall(r'data-code="([^"]*)"', t):
    h = html.unescape(code)
    for tr in re.findall(r'<tr.*?</tr>', h, flags=re.S):
        cells = [re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', td))).strip()
                 for td in re.findall(r'<td.*?</td>', tr, flags=re.S)]
        rows.append(' | '.join(cells))
open(os.path.join('results', 'sp106_index_rows.txt'), 'w').write('\n'.join(rows) + '\n')
keep = [r for r in rows if re.search(r'By whom used|Resolde|Reno|Ross, Bp|Smith, Sir|De la Dale|Pinson|Theobast|Lisbon|Spain', r)]
open(os.path.join('results', 'sp106_index_excerpt.txt'), 'w').write(
    'From: Index to Ciphers from the reign of Queen Elizabeth I (TNA SP 106/1/1-7). Transcribed by Samuli Kaislaniemi, 2010.\n'
    'https://sites.google.com/site/klaispublications/home/tna-transcriptions/sp106-1-3_index (CC BY-NC-SA 3.0)\n'
    'Columns: (margin) | By whom used | (blank) | where | when | Reference (item number in SP 106 vols 1-3)\n\n'
    + '\n'.join(keep) + '\n')
print(len(rows), 'rows;', len(keep), 'kept')
print('\n'.join(r for r in keep if 'Resolde' in r))
