"""Build ../index.html from template.html + results.json + results_width_scan.json."""
import json, os
here = os.path.dirname(os.path.abspath(__file__))
R = json.load(open(os.path.join(here, "..", "results.json")))
W = json.load(open(os.path.join(here, "..", "results_width_scan.json")))
b = R["problem_b"]
data = {
    "ct": b["corrected"], "pt": b["plaintext"], "pt_spaced": b["plaintext_spaced"],
    "order": b["column_read_order_0based"], "ranks": b["key_numbers_over_columns"],
    "printed_groups": b["printed_groups"], "counts": b["ciphertext_letter_counts"],
    "sv": R["swedish_letter_percent"], "subkey": R["problem_a"]["cipher_to_plain"],
    "width_rows": [{k: r[k] for k in ("text_label", "k", "dir", "score", "text")} for r in W["rows"]],
}
html = open(os.path.join(here, "template.html"), encoding="utf-8").read()
html = html.replace("/*DATA*/", json.dumps(data, ensure_ascii=False).replace("</", "<\\/"))
open(os.path.join(here, "..", "index.html"), "w", encoding="utf-8").write(html)
print("wrote index.html", len(html))
