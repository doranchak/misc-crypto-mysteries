"""Build ../index.html and ../results/solution.json from template.html."""
import html, json, pathlib, re, sys
from collections import Counter
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
from cipher import split_words, split_letters, evaluate, decode, encode, SEEN, FILL, KEY, TOKENS

ct = (HERE / "ct.txt").read_text().strip()
plain = decode(ct)
assert encode(plain) == ct
words = split_words(ct)
exprs = [e for w, _ in words for e in split_letters(w)]
cnt = Counter(exprs)

def pretty(e):
    s = html.escape(e)
    s = re.sub(r"(si|pt|hx|dq)", r'<span class="tok \1">\1</span>', s)
    return re.sub(r"([:|~])", r'<span class="op">\1</span>', s)

word_rows = []
for i, (w, p) in enumerate(words, 1):
    es = split_letters(w)
    vals = [evaluate(e) for e in es]
    word_rows.append(f'<tr><td class="c">{i}</td><td class="mono">{" &nbsp;+&nbsp; ".join(pretty(e) for e in es)}</td>'
                     f'<td class="mono">{" ".join(map(str, vals))}</td><td><b>{"".join(chr(64+v) for v in vals)}{html.escape(p)}</b></td></tr>')

key_rows = []
for L in sorted(KEY):
    e = KEY[L]
    cls = ' class="fill"' if L in FILL else ""
    key_rows.append(f'<tr{cls}><td class="c"><b>{L}</b></td><td class="c">{ord(L)-64}</td><td class="mono">{pretty(e)}</td><td class="c">{cnt.get(e, 0) or "–"}</td></tr>')

joined = " ".join(exprs)
tokuse = {t: len(re.findall(t, ct)) for t in TOKENS}
token_rows = [f'<tr><td class="mono">{pretty(t)}</td><td>= {v}</td><td class="c">{tokuse[t]}</td></tr>' for t, v in TOKENS.items()]
for sym, mean in ((":", "add"), ("|", "multiply"), ("~", "subtract"), ("+", "next letter"), ("( … )", "one word")):
    n = ct.count(sym) if len(sym) == 1 else len(words)
    token_rows.append(f'<tr><td class="mono"><span class="op">{html.escape(sym)}</span></td><td>{mean}</td><td class="c">{n}</td></tr>')

search = json.loads((HERE.parent / "results" / "search.json").read_text())
search_rows = []
for hits, base, a, m, s, vals in search["top"]:
    ops = f"{a} &nbsp;{m} &nbsp;{s}".replace("=x", "=×").replace("=-", "=−")
    search_rows.append(f'<tr><td class="c">{hits}</td><td>{base}</td><td class="mono">{ops}</td><td class="mono">{vals["si"]}, {vals["pt"]}, {vals["hx"]}, {vals["dq"]}</td></tr>')

key_line = " &nbsp; ".join(f"{L}={html.escape(KEY[L])}" for L in sorted(SEEN))

t = (HERE / "template.html").read_text()
rep = {
    "{{CT}}": html.escape(ct), "{{WORD_ROWS}}": "\n".join(word_rows), "{{KEY_ROWS}}": "\n".join(key_rows),
    "{{TOKEN_ROWS}}": "\n".join(token_rows), "{{SEARCH_ROWS}}": "\n".join(search_rows),
    "{{N_SETTINGS}}": str(search["n_settings"]), "{{KEY_LINE}}": key_line,
    "{{N_COUNT}}": str(cnt["dq:hx"]),
    "{{CT_JSON}}": json.dumps(ct), "{{SEEN_JSON}}": json.dumps(SEEN), "{{FILL_JSON}}": json.dumps(FILL),
}
for k, v in rep.items():
    assert k in t, k
    t = t.replace(k, v)
assert "{{" not in t
(HERE.parent / "index.html").write_text(t)
(HERE.parent / "results" / "solution.json").write_text(json.dumps({
    "plaintext": plain, "tokens": TOKENS, "operators": {":": "add", "|": "multiply", "~": "subtract", "+": "letter separator"},
    "alphabet": "A=1 ... Z=26", "key_seen": SEEN, "key_fill_ins_not_in_post": FILL,
    "letters": [{"expr": e, "value": evaluate(e), "letter": chr(64 + evaluate(e))} for e in exprs],
}, indent=1))
print("ok", len(exprs), "letters;", len(cnt), "distinct;", plain)
