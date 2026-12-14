"""Simulation chronologique sur les agrégats journaliers The Bread Basket."""

import os

os.environ["OMP_NUM_THREADS"] = "1"
import pandas as pd
import numpy as np
from pathlib import Path
from sklearn.ensemble import HistGradientBoostingRegressor

FICHIER = Path(__file__).parent / "data" / "Joli_Coq_Donnees_et_simulation.xlsx"
P = [
    ("Bread", "Pain artisanal", 2.4, 1.05, 2),
    ("Sandwich", "Sandwich", 5.9, 2.50, 1),
    ("Soup", "Soupe du jour", 5.5, 2.20, 2),
    ("Cake", "Part de gâteau", 3.9, 1.35, 3),
    ("Pastry", "Viennoiserie", 2.5, 0.95, 1),
    ("Chicken Stew", "Poulet mijoté", 8.9, 3.8, 2),
    ("Salad", "Salade du jour", 6.9, 2.8, 1),
]
M = ["Centre", "Gare", "Quartier"]
n = len(P) * 3
raw = pd.read_excel(FICHIER, sheet_name="Ventes publiques agrégées")
observed = raw.pivot(
    index="Date", columns="Produit original", values="Articles observés"
)
observed.index = pd.to_datetime(observed.index)
assert observed.index.equals(pd.date_range(observed.index.min(), observed.index.max()))
dts = observed.index
rng = np.random.default_rng(217)
Y = np.array(
    [
        np.concatenate(
            [
                rng.multinomial(
                    int(gg[p[0]]),
                    [0.48, 0.31, 0.21] if dt.dayofweek < 5 else [0.44, 0.22, 0.34],
                )
                for p in P
            ]
        )
        for dt, gg in observed.iterrows()
    ]
)
assert len(dts) >= 125
N = len(Y)
start = N - 28
valid = start - 28
cap = int(np.ceil(np.quantile(Y[:valid].sum(1), 0.85) * 1.12))
pack = 2


def features(t, j):
    h = Y[:t, j]
    same = h[-7::-7][:4]
    p, m = divmod(j, 3)
    return [
        p,
        m,
        dts[t].dayofweek,
        dts[t].dayofweek >= 5,
        h[-1],
        h[-7],
        h[-14],
        h[-7:].mean(),
        h[-28:].mean(),
        same.mean(),
        same.std(),
        Y[t - 7, j - j % 3 : j - j % 3 + 3].sum(),
    ]


def x(t):
    return np.array([features(t, j) for j in range(n)])


def fit(a, b):
    reg = HistGradientBoostingRegressor(
        loss="poisson",
        max_iter=110,
        max_leaf_nodes=15,
        min_samples_leaf=22,
        l2_regularization=1.5,
        random_state=217,
    )
    reg.fit(np.vstack([x(t) for t in range(28, a)]), Y[28:a].flatten())
    return {t: reg.predict(x(t)) for t in range(a, b)}


model = {**fit(valid, start), **fit(start, N)}
mean = {t: x(t)[:, 9] for t in range(valid, N)}


def desired(t, name):
    if name == "ref":
        return mean[t] * 1.15
    if name == "hebdo":
        return mean[t]
    return model[t]


def alloc(needs):
    a = [0] * n
    # Distribuer les colis par gain plausible d'un colis, marge et risque d'invendu.
    while sum(a) + pack <= cap:
        opts = [
            (
                min(pack, max(0, needs[j] - a[j])) * (P[j // 3][2] - P[j // 3][3])
                - max(0, pack - (needs[j] - a[j])) * 0.15 * P[j // 3][3],
                j,
            )
            for j in range(n)
            if needs[j] - a[j] >= 0.5
        ]
        if not opts:
            break
        j = max(opts)[1]
        a[j] += pack
    return a


def simulate(a, b, name, coef):
    stock = [[] for _ in range(n)]
    out = []
    for t in range(a, b):
        f = desired(t, name)
        exist = [sum(q for ex, q in z) for z in stock]
        targets = np.maximum(0, (f * coef) - exist)
        orders = alloc(targets)
        for j, qty in enumerate(orders):
            _, prod, price, cost, days = P[j // 3]
            demand = int(Y[t, j])
            left = demand
            old = exist[j]
            if qty:
                stock[j].append((t + days - 1, qty))
            new = []
            waste = 0
            for ex, q in sorted(stock[j]):
                sale = min(q, left)
                left -= sale
                q -= sale
                if ex == t:
                    waste += q
                elif q:
                    new.append((ex, q))
            stock[j] = new
            ending = sum(q for ex, q in new)
            assert (
                old + qty == demand - left + waste + ending
                and qty % pack == 0
                and ending >= 0
            )
            out.append(
                [
                    str(dts[t].date()),
                    M[j % 3],
                    prod,
                    round(float(f[j]), 2),
                    old,
                    qty,
                    demand,
                    demand - left,
                    left,
                    waste,
                    ending,
                    round(waste * cost, 2),
                    round(left * (price - cost), 2),
                ]
            )
        assert sum(orders) <= cap
    return out


def sums(a):
    v = np.array([r[4:] for r in a])
    d = v[:, 2].sum()
    l = v[:, 4].sum()
    ze = v[:, 7].sum()
    lm = v[:, 8].sum()
    return dict(
        d=int(d),
        lost=int(l),
        waste=int(v[:, 5].sum()),
        service=round(100 * (d - l) / d, 2),
        waste_e=round(ze, 2),
        lost_e=round(lm, 2),
        score=round(ze + lm, 2),
        orders=int(v[:, 1].sum()),
        stock=int(sum(r[10] for r in a[-n:])),
    )


opts = [
    (name, k, sums(simulate(valid, start, name, k))["score"])
    for name in ["hebdo", "ml"]
    for k in [0.85, 1.0, 1.15, 1.30, 1.45]
]
win = min(opts, key=lambda x: x[2])
strategies = [
    ("Référence", "ref", 1.0),
    ("Réglage retenu", win[0], win[1]),
    ("Priorité anti-gaspillage", win[0], max(0.6, win[1] - 0.20)),
    ("Priorité disponibilité", win[0], win[1] + 0.20),
]
runs = [simulate(start, N, name, k) for _, name, k in strategies]
stats = [sums(a) for a in runs]
assert len(runs[0]) == n * 28 and all(x["d"] == stats[0]["d"] for x in stats)


def wape(which):
    hist = np.vstack([which[t] for t in range(start, N)])
    return round(100 * float(np.abs(hist - Y[start:]).sum() / Y[start:].sum()), 1)


daily = []
for i in range(28):
    daily.append(
        [
            runs[0][i * n][0],
            *[
                round(sum(r[11] + r[12] for r in a[i * n : (i + 1) * n]), 2)
                for a in runs
            ],
        ]
    )
plan = []
# Quarantaine de démonstration distincte du test historique.
for i, r in enumerate(runs[1][10 * n : 11 * n]):
    date, store, prod, pred, st, q, *_ = r
    plan.append([store, prod, pred, st, q])
data = dict(
    stats=stats,
    planDate=runs[1][10 * n][0],
    plans=plan,
    daily=daily,
    labels=[s[0] for s in strategies],
    opts=opts,
    win=[win[0], win[1]],
    cap=cap,
    first=runs[0][0][0],
    last=runs[0][-1][0],
    nobs=int(observed[[p[0] for p in P]].sum().sum()),
    validFirst=str(dts[valid].date()),
    validLast=str(dts[start - 1].date()),
    wape=[wape(mean), wape(model)],
)
