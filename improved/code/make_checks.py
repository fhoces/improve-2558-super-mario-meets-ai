"""Compare our Table 2 (tier 1 and tier 2) with the authors' Table2.tex and the journal's column 1, our Table B16
with TableB16.tex, and the round_diff and z_game_mean rows of Table1B.tex. Writes out/checks.txt."""
import os
import re
import pandas as pd
from common import ROOT

A = os.path.join(ROOT, "inputs", "authors_output")
L = []


def ndec(s):
    return len(s.split(".")[1]) if "." in s else 0


def same_printed(printed, ours):
    """Our value rounded to the printed digits equals the printed value."""
    p = printed.strip()
    return round(ours, ndec(p)) == round(float(p), ndec(p)) or abs(round(ours, ndec(p)) - float(p)) < 1e-9


def cells(tex):
    """{row label: [cells of the label row, cells of the next row if its label is empty]}."""
    rows, last = {}, None
    for line in open(tex):
        parts = [p.strip() for p in line.replace("\\\\", "").split("&")]
        if len(parts) < 2:
            continue
        if parts[0] == "" and last is not None:
            rows[last].append(parts[1:])
        elif parts[0]:
            rows[parts[0]] = [parts[1:]]
            last = parts[0]
    return rows


def num(c):
    c = re.sub(r"[()*]", "", c).strip()
    return c if re.fullmatch(r"-?\d+(\.\d+)?", c) else None


tex = cells(os.path.join(A, "Table2.tex"))
COLS = [("pooled", "Phase 3"), ("pooled", "7"), ("pooled", "8-11"), ("pooled", "12"),
        ("direct_spillover", "Phase 3"), ("direct_spillover", "7"), ("direct_spillover", "8-11"), ("direct_spillover", "12")]
VARS = {"AI": "ai", "New hire": "newhire", "AI direct team": "ai_direct", "AI spillover team": "ai_spillover",
        "New hire direct team": "newhire_direct", "New hire spillover team": "newhire_spillover"}
STATS = {"R2": "r2", "Observations": "N", "Control mean": "ctrlmean", "AI = New Hire": "p",
         "AI = New Hire, Direct": "p_d", "AI = New Hire, Spillover": "p_s"}

verdict = {}
for tier in ["tier1", "tier2"]:
    if not os.path.exists(os.path.join(ROOT, "out", f"table2_{tier}.csv")):
        L.append(f"{tier}: not run (tier 1 needs PKG_DATA)")
        verdict[tier] = None
        continue
    ours = pd.read_csv(os.path.join(ROOT, "out", f"table2_{tier}.csv"))
    n_ok = n_all = 0
    misses = []
    for j, (spec, rnd) in enumerate(COLS):
        o = ours[(ours.spec == spec) & (ours.rounds.astype(str) == rnd)].iloc[0]
        for lab, v in VARS.items():
            b_row, se_row = tex[lab][0], tex[lab][1]
            for printed, val in [(num(b_row[j]), o.get(f"b_{v}")), (num(se_row[j]), o.get(f"se_{v}"))]:
                if printed is None:
                    continue
                n_all += 1
                if same_printed(printed, float(val)):
                    n_ok += 1
                else:
                    misses.append(f"{lab} col {j + 1}: printed {printed}, ours {float(val):.4f}")
        for lab, v in STATS.items():
            printed = num(tex[lab][0][j]) if lab in tex else None
            if printed is None or pd.isna(o.get(v)):
                if printed is not None:
                    misses.append(f"{lab} col {j + 1}: printed {printed}; not counted: no such test in this column (the journal leaves the cell blank)")
                continue
            n_all += 1
            if same_printed(printed, float(o[v])):
                n_ok += 1
            else:
                misses.append(f"{lab} col {j + 1}: printed {printed}, ours {float(o[v]):.4f}")
    L.append(f"Table2.tex, {tier}: {n_ok} of {n_all} numeric cells equal at the printed digits")
    for m in misses:
        L.append(("  " if "not counted" in m else "  not equal: ") + m)
    c1 = ours[(ours.spec == "pooled") & (ours.rounds.astype(str) == "Phase 3")].iloc[0]
    b, se = float(c1.b_ai), float(c1.se_ai)
    inband = 0.51 * 0.96 <= abs(b) <= 0.51 * 1.04 and b < 0
    rounds = round(b, 2) == -0.51
    L.append(f"MAIN OUTPUT {tier}: Table 2 column 1, AI: journal -0.51 (s.e. 0.19, N 660); ours {b:.4f} (s.e. {se:.4f}, N {int(c1.N)}); "
             f"rounds to the printed digits: {'yes' if rounds else 'no'}; within 4 percent of 0.51 (0.4896 to 0.5304), same sign: {'yes' if inband else 'no'}; "
             f"AI = New hire p: journal 0.288, ours {float(c1.p):.4f} -> {'MATCH' if (rounds and inband) else 'MISS'}")
    verdict[tier] = rounds and inband

# Table B16 (round difficulty prediction), tier 2 only
b16 = pd.read_csv(os.path.join(ROOT, "out", "tableB16_ours.csv"))
t = cells(os.path.join(A, "TableB16.tex"))
ok = tot = 0
for _, r in b16.iterrows():
    key = r["var"].replace("_", "\\_")
    pb = num(t[key][0][0]) if key in t else None
    rows = open(os.path.join(A, "TableB16.tex")).read().split("\n")
    idx = [i for i, l in enumerate(rows) if l.startswith(key + " ")][0]
    pse = num(rows[idx + 1].split("&")[1].replace("\\\\", ""))
    for p, v in [(pb, r.coef), (pse, r.se)]:
        tot += 1
        ok += same_printed(p, float(v))
        L.append(f"TableB16 {r['var']}: printed {p}, ours {float(v):.5f}")
p_r2 = num(t["R2"][0][0]); p_n = num(t["Observations"][0][0])
tot += 2; ok += same_printed(p_r2, float(b16.r2[0])) + same_printed(p_n, float(b16.N[0]))
L.append(f"TableB16 R2: printed {p_r2}, ours {float(b16.r2[0]):.4f}; N: printed {p_n}, ours {int(b16.N[0])}")
L.append(f"TableB16: {ok} of {tot} cells equal at the printed digits")

# Table 1B rows for round_diff and z_game_mean (sample==1), tier 2
d = pd.read_csv(os.path.join(ROOT, "out", "clean_team_ours.csv"), dtype={"team_id": str})
s = d[d["sample"] == 1]
t1 = {l.split("&")[0].strip().replace("\\_", "_"): [x.strip().replace("\\\\", "") for x in l.split("&")[1:]]
      for l in open(os.path.join(A, "Table1B.tex")) if l.count("&") == 8}
for v in ["round_diff", "z_game_mean"]:
    x = s[v].dropna()
    q = x.quantile([.25, .5, .75], interpolation="lower")
    ours = [x.mean(), x.std(), x.min(), x.max(), len(x)]
    pr = [t1[v][i] for i in (0, 1, 2, 6, 7)]
    res = [same_printed(p, o) for p, o in zip(pr, ours)]
    L.append(f"Table1B {v}: printed mean, sd, min, max, N = {', '.join(pr)}; ours = {ours[0]:.3f}, {ours[1]:.3f}, {ours[2]:.3f}, {ours[3]:.3f}, {ours[4]} -> {sum(res)} of 5 equal")

fmt = lambda v: "not run" if v is None else ("MATCH" if v else "MISS")
# The collinearity behind the omitted control, checked on the data, independent of any target
s3 = d[(d["sample"] == 1) & (d["phase3"] == 1)]
gap = (s3["z_game_mean"] - (s3["z_game_min"] + s3["z_game_max"]) / 2).abs().max()
L.append(f"Collinearity of the skill controls (sample, Phase 3, {len(s3)} rows): largest |z_game_mean - (z_game_min + z_game_max)/2| = {gap:.2e}")
for tier in ["tier1", "tier2"]:
    pth = os.path.join(ROOT, "out", f"table2_{tier}.csv")
    if os.path.exists(pth):
        t2 = pd.read_csv(pth)
        L.append(f"Omitted as collinear, {tier}, by column: " + "; ".join(f"{r.spec} {r.rounds}: {r.omitted_as_collinear}" for r in t2.itertuples()))
L.append(f"VERDICT: tier 1 (shipped clean file) {fmt(verdict['tier1'])}; tier 2 (from the raw files) {fmt(verdict['tier2'])}")
open(os.path.join(ROOT, "out", "checks.txt"), "w").write("\n".join(L) + "\n")
print("\n".join(L))
