"""Search a parquet corpus file for the decoded sentence (is it a known quotation?).

usage: python phrase_scan.py <file.parquet> <out.tsv>
Writes one TSV line per hit: file, row, pattern, short context (<= 160 chars).
Patterns (case-insensitive):
  A  "people disappear" followed within 60 chars by father/dad
  B  "my father said that day"   (with "disappear" anywhere in the 400 chars before)
  C  "people disappear,"  (a quoted line ending in a comma, as in the decoded text) - count only
Prints only counts (no corpus text to stdout).
"""
import re
import sys

import pyarrow.parquet as pq

PA = re.compile(r"people disappear.{0,60}?(father|dad)", re.S)
PB = re.compile(r"my father said that day")
PC = "people disappear,"


def main():
    fn, out = sys.argv[1], sys.argv[2]
    pf = pq.ParquetFile(fn)
    names = pf.schema_arrow.names
    col = "text" if "text" in names else "body"
    n = hits_a = hits_b = hits_c = 0
    with open(out, "w") as fo:
        for rg in range(pf.num_row_groups):
            tab = pf.read_row_group(rg, columns=[col])
            for t in tab.column(0).to_pylist():
                n += 1
                if not t:
                    continue
                low = t.lower()
                if "people disappear" in low:
                    hits_c += low.count(PC)
                    for m in PA.finditer(low):
                        hits_a += 1
                        ctx = t[max(0, m.start() - 20): m.end() + 40].replace("\n", " ").replace("\t", " ")
                        fo.write(f"{fn}\t{n}\tA\t{ctx[:160]}\n")
                if "my father said that day" in low:
                    for m in PB.finditer(low):
                        if "disappear" in low[max(0, m.start() - 400): m.start()]:
                            hits_b += 1
                            ctx = t[max(0, m.start() - 120): m.end() + 10].replace("\n", " ").replace("\t", " ")
                            fo.write(f"{fn}\t{n}\tB\t{ctx[-160:]}\n")
    print(f"{fn.split('/')[-2]}/{fn.split('/')[-1]}\tdocs={n}\tA={hits_a}\tB={hits_b}\tC={hits_c}")


if __name__ == "__main__":
    main()
