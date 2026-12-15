"""Pick the Gutenberg texts on the 2010 DVD and in the robot harvest whose ebook numbers are NOT in the
Hugging Face manu/project_gutenberg English set, and write them as chunk lists for run_share.sh.
Usage: python3 gutextra_lists.py HF_IDS.txt DVD_ZIPS.txt DVD_MOUNT ALL_FILES.txt OUT_DIR
  HF_IDS.txt    ids from the HF parquet 'id' column (e.g. 10002-8), one per line
  DVD_ZIPS.txt  `find . -iname '*.zip'` run inside the mounted DVD ISO
  ALL_FILES.txt the archive's own all-files.txt (paths of the robot-harvest zips)
One file per ebook number: plain ASCII first, then -8 / _8 (Latin-1), then -0 (UTF-8); HTML (_H) zips and the
pre-2006 ETEXTnn folders (old file names without ebook numbers) are skipped."""
import collections, os, re, sys

hf_ids, dvd_list, mount, all_files, out = sys.argv[1:6]
hf = {re.match(r'\d+', i).group(0) for i in open(hf_ids).read().split() if re.match(r'\d+', i)}
pref = {'': 0, '8': 1, '0': 2}

def best(paths):
    return sorted(paths, key=lambda sp: (pref.get(sp[0], 3), sp[1]))[0][1]

dvd = collections.defaultdict(list)
for p in open(dvd_list).read().split():
    if p.startswith('./ETEXT'): continue
    m = re.fullmatch(r'(\d+)(?:[-_](\w+))?\.zip', p.rsplit('/', 1)[-1], re.I)
    if not m or (m.group(2) or '').upper() in ('H', 'HTML'): continue
    dvd[m.group(1)].append(((m.group(2) or '').upper(), os.path.join(mount, p[2:])))
dvd_extra = {k: best(v) for k, v in dvd.items() if k not in hf}

robot = collections.defaultdict(list)
for l in open(all_files, errors='replace'):
    p = l.strip().replace('/Volumes/Biggie/projects/zodiac/docs', '/Volumes/Share/projects/zodiac/Documents/Corpora')
    if '/gutenberg-wget/' not in p: continue
    m = re.fullmatch(r'(\d+)(?:-(\w+))?\.zip', p.rsplit('/', 1)[-1])
    if m: robot[m.group(1)].append(((m.group(2) or ''), p))
robot_extra = {k: best(v) for k, v in robot.items() if k not in hf and k not in dvd_extra}
zodiac = [l.strip().replace('/Volumes/Biggie/projects/zodiac/docs', '/Volumes/Share/projects/zodiac/Documents/Corpora')
          for l in open(all_files, errors='replace') if '/zodiac-corpus/' in l]

os.makedirs(out, exist_ok=True)
def write(prefix, paths, n=1500):
    paths = sorted(paths)
    for i in range(0, len(paths), n):
        sfx = chr(97 + i // n // 26) + chr(97 + i // n % 26)
        open(os.path.join(out, f'chunk_{prefix}_{sfx}'), 'w').write('\n'.join(paths[i:i + n]) + '\n')
write('dvd', dvd_extra.values()); write('robot', robot_extra.values())
open(os.path.join(out, 'chunk_zodiac'), 'w').write('\n'.join(zodiac) + '\n')
print('DVD numbered texts', len(dvd), 'not in HF', len(dvd_extra), '| robot', len(robot), 'extra', len(robot_extra), '| zodiac', len(zodiac))
