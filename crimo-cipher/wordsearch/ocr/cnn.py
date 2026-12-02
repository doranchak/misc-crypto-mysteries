"""Step 7: small CNN glyph classifier, trained with augmentation on cells whose
two independent photos (puzzle page + solution page) got the same kNN label.
Predictions are out-of-fold: 5 folds by puzzle, so a cell is never classified
by a model that saw either photo of its puzzle.
Output SCRATCH/cnn.pkl {(k, puzzle, r, c): (label, prob, label2, prob2)}"""
import pickle
import sys
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as Fn
from classify import load, SCRATCH, CLASSES

torch.manual_seed(0)
np.random.seed(0)
DEV = 'mps' if torch.backends.mps.is_available() else 'cpu'
CI = {c: i for i, c in enumerate(CLASSES)}


class Net(nn.Module):
    def __init__(self, n=len(CLASSES)):
        super().__init__()
        self.c1 = nn.Conv2d(1, 32, 3, padding=1)
        self.c2 = nn.Conv2d(32, 64, 3, padding=1)
        self.c3 = nn.Conv2d(64, 128, 3, padding=1)
        self.bn1, self.bn2, self.bn3 = nn.BatchNorm2d(32), nn.BatchNorm2d(64), nn.BatchNorm2d(128)
        self.fc1 = nn.Linear(128 * 5 * 5, 256)
        self.fc2 = nn.Linear(256, n)
        self.dp = nn.Dropout(0.3)

    def forward(self, x):
        x = Fn.max_pool2d(Fn.relu(self.bn1(self.c1(x))), 2)   # 20
        x = Fn.max_pool2d(Fn.relu(self.bn2(self.c2(x))), 2)   # 10
        x = Fn.max_pool2d(Fn.relu(self.bn3(self.c3(x))), 2)   # 5
        x = self.dp(Fn.relu(self.fc1(x.flatten(1))))
        return self.fc2(x)


def augment(x):
    """x: (B,1,40,40) tensor on device."""
    B = x.shape[0]
    # random affine: scale, shift, small rotation/shear
    s = 1 + 0.12 * (torch.rand(B, device=x.device) - 0.5) * 2
    sx = s * (1 + 0.15 * (torch.rand(B, device=x.device) - 0.5) * 2)
    rot = 0.08 * (torch.rand(B, device=x.device) - 0.5) * 2
    tx = 0.1 * (torch.rand(B, device=x.device) - 0.5) * 2
    ty = 0.1 * (torch.rand(B, device=x.device) - 0.5) * 2
    th = torch.zeros(B, 2, 3, device=x.device)
    th[:, 0, 0] = torch.cos(rot) / sx; th[:, 0, 1] = -torch.sin(rot); th[:, 0, 2] = tx
    th[:, 1, 0] = torch.sin(rot); th[:, 1, 1] = torch.cos(rot) / s; th[:, 1, 2] = ty
    grid = Fn.affine_grid(th, x.shape, align_corners=False)
    x = Fn.grid_sample(x, grid, align_corners=False)
    # random blur
    sig = torch.rand(B, device=x.device) * 1.4
    k = torch.arange(-3, 4, device=x.device).float()
    w = torch.exp(-k[None] ** 2 / (2 * (sig[:, None] ** 2 + 1e-3)))
    w = w / w.sum(1, keepdim=True)
    xs = []
    xp = Fn.pad(x, (3, 3, 3, 3))
    # separable conv per sample via grouped conv
    xp = xp.view(1, B, 46, 46)
    wh = w.view(B, 1, 1, 7); wv = w.view(B, 1, 7, 1)
    y = Fn.conv2d(xp, wh, groups=B)
    y = Fn.conv2d(y, wv, groups=B).view(B, 1, 40, 40)
    # contrast / noise
    y = y * (0.7 + 0.6 * torch.rand(B, 1, 1, 1, device=x.device))
    y = y + 0.05 * torch.randn_like(y)
    return y


def train(X, y, epochs=25):
    net = Net().to(DEV)
    opt = torch.optim.AdamW(net.parameters(), 2e-3, weight_decay=1e-4)
    sched = torch.optim.lr_scheduler.OneCycleLR(opt, 3e-3, total_steps=epochs * ((len(X) + 255) // 256))
    Xt = torch.tensor(X[:, None], device=DEV); yt = torch.tensor(y, device=DEV)
    for ep in range(epochs):
        net.train()
        perm = torch.randperm(len(X), device=DEV)
        tot = 0
        for i in range(0, len(X), 256):
            b = perm[i:i + 256]
            out = net(augment(Xt[b]))
            loss = Fn.cross_entropy(out, yt[b], label_smoothing=0.05)
            opt.zero_grad(); loss.backward(); opt.step(); sched.step()
            tot += loss.item() * len(b)
    return net


def predict(net, X):
    net.eval()
    with torch.no_grad():
        P = []
        for i in range(0, len(X), 1024):
            P.append(Fn.softmax(net(torch.tensor(X[i:i + 1024, None], device=DEV)), 1).cpu().numpy())
    return np.concatenate(P)


def main(label_file):
    G, keys, F = load()
    X = F.astype(np.float32)
    labels = pickle.load(open(label_file, 'rb'))    # {(k,pz,r,c): char} trusted training labels
    pz_of = np.array([k[1] for k in keys])
    folds = {pz: pz % 5 for pz in set(pz_of)}
    fold = np.array([folds[p] for p in pz_of])
    has = np.array([k in labels for k in keys])
    y = np.array([CI[labels[k]] if k in labels else -1 for k in keys])
    probs = np.zeros((len(keys), len(CLASSES)), np.float32)
    for f in range(5):
        tr = has & (fold != f)
        net = train(X[tr], y[tr])
        te = fold == f
        probs[te] = predict(net, X[te])
        acc = (probs[te & has].argmax(1) == y[te & has]).mean()
        print('fold', f, 'train', tr.sum(), 'heldout acc vs labels %.4f' % acc, flush=True)
    o = np.argsort(-probs, 1)
    res = {}
    for i, k in enumerate(keys):
        a, b = o[i, 0], o[i, 1]
        res[k] = (CLASSES[a], float(probs[i, a]), CLASSES[b], float(probs[i, b]))
    pickle.dump(res, open(SCRATCH + '/cnn.pkl', 'wb'))


if __name__ == '__main__':
    main(sys.argv[1])
