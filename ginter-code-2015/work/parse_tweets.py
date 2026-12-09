"""Parse the 60 Ginter Code 2015 tweets (plus later hint tweets) out of the
solvers' blog post and decode each tweet's exact UTC time from its Snowflake ID.

Output: results/tweets.json
"""
import html, json, re, sys
from datetime import datetime, timezone, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
src = (HERE / "source" / "finalgintercodechamps_the-solution.html").read_text(encoding="utf-8")
i = src.find("class='post-body entry-content")
j = src.find("post-footer", i)
body = src[i:j]

TWEPOCH = 1288834974657  # Twitter Snowflake epoch (ms)

def snowflake_time(tid):
    ms = (int(tid) >> 22) + TWEPOCH
    return datetime.fromtimestamp(ms / 1000, tz=timezone.utc)

def edt(dt):
    # October 2015 and June 2016 are both inside US daylight time (UTC-4)
    return dt.astimezone(timezone(timedelta(hours=-4)))

quotes = re.findall(r'<blockquote class="twitter-tweet".*?</blockquote>', body, re.S)
seen = {}
order = []
for q in quotes:
    m = re.search(r'status/(\d+)', q)
    tid = m.group(1)
    p = re.search(r'<p[^>]*>(.*?)</p>', q, re.S).group(1)
    p = re.sub(r'<br\s*/?>', '\n', p)
    p = re.sub(r'<a [^>]*>#thegintercode</a>', '', p)
    p = html.unescape(re.sub(r'<[^>]+>', '', p)).strip()
    if tid not in seen:
        seen[tid] = p
        order.append(tid)

tweets, extras = [], []
for tid in order:
    text = seen[tid]
    t = snowflake_time(tid)
    rec = {"id": tid, "utc": t.isoformat(), "edt": edt(t).isoformat(),
           "hour_et": edt(t).hour, "minute": t.minute, "second": t.second, "raw": text}
    lines = text.split("\n")
    m = re.match(r'^(\d+) \(([^)]*)\)$', lines[1]) if len(lines) >= 3 else None
    if m:
        rec["text"] = lines[0]
        rec["n"] = int(m.group(1))
        pairs = []
        for tok in m.group(2).split():
            a, _, b = tok.partition("-")
            pairs.append([int(a), int(b) if b else None])
        rec["ab"] = pairs
        rec["perm"] = [int(x) for x in lines[2].lstrip(":").split()]
        rec["letters"] = re.sub(r'[^A-Za-z]', '', lines[0]).upper()
        tweets.append(rec)
    else:
        extras.append(rec)

assert len(tweets) == 60, len(tweets)
tweets.sort(key=lambda r: r["n"])
assert [r["n"] for r in tweets] == list(range(1, 61))
assert sorted(r["minute"] for r in tweets) == list(range(60)), "minutes not unique"
for r in tweets:
    k = len(r["letters"]) // 10
    assert len(r["letters"]) in (50, 60), (r["n"], len(r["letters"]))
    assert len(r["ab"]) == k and len(r["perm"]) == k
    assert sorted(a for a, _ in r["ab"]) == list(range(1, k + 1))
    assert sorted(r["perm"]) == list(range(1, k + 1))

out = {"tweets": tweets, "other_tweets": extras}
(HERE / "results" / "tweets.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
for r in tweets:
    print(f'{r["n"]:2d} {r["edt"][5:16]} min={r["minute"]:02d} h={r["hour_et"]:2d} len={len(r["letters"])} {r["text"][:50]}')
print("extras:")
for r in extras:
    print(r["edt"][:16], r["raw"][:90].replace("\n", " | "))
