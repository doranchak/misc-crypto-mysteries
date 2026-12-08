"""colossus_results.json -> sweep_summary.json: per set-up, best score on the comment vs the 3 shuffled copies."""
import json, statistics as st
r = json.load(open('colossus_results.json'))
g = {}
for x in r:
    d = g.setdefault(x['label'], dict(label=x['label'], type=x['type'], variant=x['variant'], scores={}))
    d['scores'][x['tag']] = x['score']
rows = []
for d in g.values():
    nulls = [v for k, v in d['scores'].items() if k != 'real']
    rows.append(dict(label=d['label'], type=d['type'], variant=d['variant'], real=d['scores']['real'],
                     null_mean=round(st.mean(nulls), 3), null_max=max(nulls),
                     gap=round(d['scores']['real'] - st.mean(nulls), 3)))
rows.sort(key=lambda d: -d['gap'])
json.dump(rows, open('sweep_summary.json', 'w'), indent=1)
print(len(rows), 'set-ups;', ' '.join(f"{d['type']}:{d['gap']:+.2f}" for d in rows[:4]))
