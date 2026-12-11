"""Assemble index.html from work/template.html + results data.
usage (from the folder): python3.11 -I work/build_report.py"""
import json, html, os
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.dirname(here)
tpl = open(os.path.join(here, 'template.html')).read()
data = open(os.path.join(root, 'results/crane_page_data.js')).read()
fit = open(os.path.join(root, 'results/fit_stats.txt')).read().strip()

# side, face, part, drawn, sheet location (x, y as fractions of the sheet, origin top-left)
KEY = [
    ('A', 45, 'head', 'small black pieces in the bottom-right corner (approximate: OP\'s head fold differs from the reference one)', 'bottom-right corner'),
    ('A', 39, 'neck', 'large black triangle pointing into the bottom-right corner', '(0.70, 0.83)'),
    ('A', 26, 'wing (upper part)', 'large black triangle along the bottom edge', 'bottom edge, (0.25, 0.95)'),
    ('A', 14, 'wing (lower part)', 'black quadrilateral along the left edge', 'left edge, (0.06, 0.62)'),
    ('A', 25, 'body between neck and wing', 'black triangle', '(0.40, 0.80)'),
    ('A', 23, 'breast', 'black pentagon at the bottom vertex of the inner square', '(0.52, 0.76)'),
    ('A', 13, 'lower body', 'black triangle', '(0.19, 0.57)'),
    ('A', 10, 'keel (bottom point of the body)', 'black quadrilateral at the left vertex of the inner square', '(0.24, 0.45)'),
    ('A', 33, 'tail', 'long thin black triangle leaving the top-left corner (lower one)', '(0.14, 0.18)'),
    ('B', 49, 'head', 'white outlined triangle with a four-dot square (approximate, see face 45)', 'bottom-right corner'),
    ('B', 37, 'neck', 'white outlined quadrilateral with an arrow ←• (left-pointing arrow with a dot at its tail); next to it a thin outlined triangle with a small four-dot square on the neck/breast edge', '(0.83, 0.79) and (0.76, 0.67)'),
    ('B', 21, 'wing (upper part)', 'large black triangle along the right edge', 'right edge, (0.94, 0.28)'),
    ('B', 7, 'wing (lower part)', 'large black triangle along the top edge', 'top edge, (0.75, 0.06)'),
    ('B', 19, 'upper breast', 'white outlined triangle with a thin rhombus', '(0.79, 0.44)'),
    ('B', 17, 'breast', 'white outlined pentagon with a square of four dots (dots in a diamond pattern)', '(0.75, 0.53)'),
    ('B', 5, 'lower body', 'small black quadrilateral under the top-edge triangle', '(0.58, 0.19)'),
    ('B', 3, 'keel (bottom point of the body)', 'black pentagon at the top vertex of the inner square', '(0.46, 0.26)'),
    ('B', 31, 'tail', 'long thin black triangle leaving the top-left corner (upper one)', '(0.19, 0.15)'),
]
rows = []
for side, f, part, drawn, loc in KEY:
    sw = '<span class="blk"></span>' if 'black' in drawn.split(',')[0] or drawn.startswith('small black') or drawn.startswith('large black') or drawn.startswith('long thin black') else '<span class="wht"></span>'
    rows.append(f'<tr><td class="tag{side}">{side}</td><td class="n">{f}</td><td>{html.escape(part)}</td><td>{sw} {html.escape(drawn)}</td><td class="small">{html.escape(loc)}</td></tr>')
names = {f: part for side, f, part, drawn, loc in KEY}
out = (tpl.replace('__KEYROWS__', '\n'.join(rows))
          .replace('__FITSTATS__', html.escape(fit))
          .replace('__CRANEDATA__', data.strip())
          .replace('__FACENAMES__', json.dumps({str(k): v for k, v in names.items()})))
open(os.path.join(root, 'index.html'), 'w').write(out)
print('wrote index.html', len(out))
