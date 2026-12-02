import pickle, numpy as np
from collections import Counter
from classify import load, norm_rows, SCRATCH, CLASSES
G, keys, F = load()
X = norm_rows(F.reshape(len(F), -1))
rowlab, _ = pickle.load(open(SCRATCH + '/tess_rows.pkl', 'rb'))
lab = np.array([rowlab.get(k, '?') for k in keys])
tr = np.nonzero(lab != '?')[0]
S = X @ X[tr].T
for i, t in enumerate(tr):  # leave one out
    S[t, i] = -9
K = 7
nn = np.argsort(-S, 1)[:, :K]
pred = []
for i in range(len(keys)):
    votes = Counter()
    for j in nn[i]:
        votes[lab[tr[j]]] += S[i, j]
    pred.append(votes.most_common(1)[0][0])
pred = np.array(pred)
m = lab != '?'
print('agree', np.mean(pred[m] == lab[m]))
conf = Counter((lab[i], pred[i]) for i in np.nonzero(m)[0] if lab[i] != pred[i])
print(conf.most_common(40))
pickle.dump(dict(zip(keys, pred)), open(SCRATCH + '/knn_pred.pkl', 'wb'))
