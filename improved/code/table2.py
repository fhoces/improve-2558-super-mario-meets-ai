"""Table 2 of Dell'Acqua, Kogut and Perkowski (REStat 2025), translated from do_analysis_team.do lines 14 to 110.

Usage: python3 table2.py <team file: .dta or .csv> <output csv>
Reads a team-round file with the variables of clean_team.dta and writes the eight columns of Table 2:
coefficients, cluster-robust standard errors (Stata's reg ..., r cluster(team_id)), R2, N, control mean and the
p-values of the equality tests.
"""
import sys
import numpy as np
import pandas as pd
from scipy import stats

COLLIN_TOL = 1e-9
OMITTED = []
CONTROLS_P3 = ["round_diff", "z_game_mean", "z_game_min", "z_game_max", "phase2score"]  # do_analysis_team.do lines 14-15


def read_team(path):
    if path.endswith(".dta"):
        d = pd.read_stata(path, convert_categoricals=False)
    else:
        d = pd.read_csv(path, dtype={"team_id": str})
    return d


def ols_cluster_generic(d, y, xs, factors=("round",), cluster="team_id"):
    """OLS with a constant and indicators for each factor (Stata's i.var, base = lowest level present),
    listwise deletion, collinear columns omitted, and Stata's CR1 cluster-robust errors
    (reg ..., r cluster(team_id))."""
    d = d.dropna(subset=[y] + list(xs) + list(factors) + [cluster]).copy()
    dums = []
    for f in factors:
        levels = sorted(d[f].unique())
        for lv in levels[1:]:
            c = f"_{f}_{lv}"
            d[c] = (d[f] == lv).astype(float)
            dums.append(c)
    names = list(xs) + dums + ["_cons"]
    X = np.column_stack([d[list(xs) + dums].to_numpy(float), np.ones(len(d))])
    # A column is omitted when its regression on the columns kept before it (with the constant) leaves
    # a residual sum of squares below COLLIN_TOL times its centred sum of squares. Stata's regress omits
    # such columns too ("omitted because of collinearity"); see out/choices.tsv.
    keep = [X.shape[1] - 1]
    for j in range(X.shape[1] - 1):
        A = X[:, keep]
        coef, *_ = np.linalg.lstsq(A, X[:, j], rcond=None)
        rss = float(((X[:, j] - A @ coef) ** 2).sum())
        tss = float(((X[:, j] - X[:, j].mean()) ** 2).sum())
        if tss > 0 and rss > COLLIN_TOL * tss:
            keep.append(j)
        else:
            OMITTED.append(names[j])
    keep = sorted(keep)
    X = X[:, keep]
    names = [names[j] for j in keep]
    Y = d[y].to_numpy(float)
    XtX_inv = np.linalg.inv(X.T @ X)
    b = XtX_inv @ X.T @ Y
    u = Y - X @ b
    N, K = X.shape
    groups = d[cluster].to_numpy()
    meat = np.zeros((K, K))
    G = 0
    for g in pd.unique(groups):
        m = groups == g
        s_ = X[m].T @ u[m]
        meat += np.outer(s_, s_)
        G += 1
    V = XtX_inv @ meat @ XtX_inv * (G / (G - 1)) * ((N - 1) / (N - K))
    r2 = 1 - (u @ u) / ((Y - Y.mean()) @ (Y - Y.mean()))
    Vdf = pd.DataFrame(V, index=names, columns=names)
    return dict(b=dict(zip(names, b)), se={n: float(np.sqrt(Vdf.loc[n, n])) for n in names},
                V=Vdf, N=N, G=G, r2=r2)


def ols_cluster(d, y, xs, cluster="team_id"):
    return ols_cluster_generic(d, y, xs, factors=("round",), cluster=cluster)


def p_equal(res, a, c):
    """test a = c after reg with cluster: F(1, G-1)."""
    diff = res["b"][a] - res["b"][c]
    var = res["V"].loc[a, a] + res["V"].loc[c, c] - 2 * res["V"].loc[a, c]
    F = diff ** 2 / var
    return float(stats.f.sf(F, 1, res["G"] - 1))


def table2(d):
    phases = [("Phase 3", d["phase3"] == 1), ("7", d["round"] == 7),
              ("8-11", d["round"].between(8, 11)), ("12", d["round"] == 12)]
    rows = []
    for spec, treat, tests in [
        ("pooled", ["ai", "newhire"], [("p", "ai", "newhire")]),
        ("direct_spillover", ["ai_direct", "ai_spillover", "newhire_direct", "newhire_spillover"],
         [("p_d", "ai_direct", "newhire_direct"), ("p_s", "ai_spillover", "newhire_spillover")]),
    ]:
        for label, cond in phases:
            sub = d[(d["sample"] == 1) & cond]
            before = len(OMITTED)
            res = ols_cluster(sub, "totalingred", treat + ["tacit"] + CONTROLS_P3)
            omitted = ";".join(OMITTED[before:])
            ctrl = d[(d["ai"] == 0) & (d["newhire"] == 0) & (d["tacit"] == 0) & cond]["totalingred"].mean()
            row = dict(spec=spec, rounds=label, N=res["N"], clusters=res["G"], r2=res["r2"], ctrlmean=ctrl,
                       omitted_as_collinear=omitted)
            for t in treat:
                row[f"b_{t}"] = res["b"][t]
                row[f"se_{t}"] = float(np.sqrt(res["V"].loc[t, t]))
            for name, a, c in tests:
                row[name] = p_equal(res, a, c)
            rows.append(row)
    return pd.DataFrame(rows)


if __name__ == "__main__":
    d = read_team(sys.argv[1])
    out = table2(d)
    out.to_csv(sys.argv[2], index=False)
    pd.set_option("display.width", 250)
    print(out.round(4).to_string(index=False))
