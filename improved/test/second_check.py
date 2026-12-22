"""Second check of the translation (2026-12-21): facts the first checks did not use. Run after run_all.sh.
Usage: python3 test/second_check.py   -> out/second_check.txt   (needs statsmodels)"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "code"))
import pandas as pd
import statsmodels.formula.api as smf
from scipy import stats
import table2
from common import load, raw, stata_merge

L = []


def check(label, printed, ours, ok):
    L.append(f"{label}: authors {printed}, ours {ours} -> {'PASS' if ok else 'FAIL'}")


# 1. Rows without a match at each merge, as the authors state them in the comments of their do-files
def unmatched(a, b, on):
    assert not b.duplicated(on).any()
    m = a.merge(b[on], on=on, how="outer", indicator=True)["_merge"].value_counts()
    return int(m["left_only"]), int(m["right_only"])


ing, sur, ph1 = raw("indiv_ingred.dta"), raw("indiv_survey.dta"), raw("indiv_phase1.dta")
u = unmatched(raw("team_lab.dta"), raw("team_recipes.dta"), ["team_id", "pair", "round"])
check("team rows without recipes (do_merge_team_1.do line 29)", 90, u[0], u == (90, 0))
u = unmatched(ing, sur, ["team_id", "player", "round"])
check("rows without survey, survey rows without ingredients (do_merge_indiv.do lines 28 and 37)", (2220, 26), u, u == (2220, 26))
u = unmatched(stata_merge(ing, sur, ["team_id", "player", "round"]).drop(columns="_merge"), ph1, ["team_id", "player"])
check("rows without phase 1 games (do_merge_indiv.do line 76)", 120, u[0], u == (120, 0))
e = pd.read_csv(os.path.join(ROOT, "out", "temp", "indiv_pre_collapse.csv"), dtype={"team_id": str})
u = unmatched(e, load("indiv_difficulty.csv"), ["team_id", "round", "pair"])
L.append(f"rows without round difficulty: the comment in do_merge_indiv.do line 207 says 6, the posted files give {u[0]} "
         "-> NOTED (the comment does not describe the posted files; our merged file equals the authors' shipped one)")

# 2. The mean skill index of the AI and of the new hires (paper, footnote 11)
ai = e.loc[e["player"] == 0, "z_game"].mean()
nh = e[e["player"] == 6].groupby("team_id")["z_game"].first().mean()
check("skill index, AI (footnote 11)", 0.37, round(ai, 4), round(ai, 2) == 0.37)
check("skill index, new hires (footnote 11)", 0.33, round(nh, 4), round(nh, 2) == 0.33)

# 3. All five rows of Table1B.tex, all eight columns
d = pd.read_csv(os.path.join(ROOT, "out", "clean_team_ours.csv"), dtype={"team_id": str})
s = d[d["sample"] == 1]
n = tot = 0
for line in open(os.path.join(ROOT, "inputs", "authors_output", "Table1B.tex")):
    if line.count("&") != 8 or "Mean" in line:
        continue
    name, *printed = [c.strip().replace("\\\\", "").replace("\\_", "_") for c in line.split("&")]
    x = s[name].dropna()
    q = [x.quantile(k, interpolation="midpoint") for k in (.25, .5, .75)]
    for p, o in zip(printed, [x.mean(), x.std(), x.min(), *q, x.max(), len(x)]):
        tot += 1
        n += abs(round(float(o), 2) - float(p)) < 1e-9
check("Table 1B, cells equal at the printed digits", tot, n, n == tot == 40)

# 4. The significance stars of Table2.tex (24 cells with a coefficient)
t2 = pd.read_csv(os.path.join(ROOT, "out", "table2_tier2.csv"))
V = {"AI": "ai", "New hire": "newhire", "AI direct team": "ai_direct", "AI spillover team": "ai_spillover",
     "New hire direct team": "newhire_direct", "New hire spillover team": "newhire_spillover"}
n = tot = 0
for line in open(os.path.join(ROOT, "inputs", "authors_output", "Table2.tex")):
    c = [k.strip() for k in line.replace("\\\\", "").split("&")]
    if c[0] not in V:
        continue
    for j in range(8):
        if re.search(r"\d", c[j + 1]):
            b, se, G = (t2.loc[j, f"b_{V[c[0]]}"], t2.loc[j, f"se_{V[c[0]]}"], t2.loc[j, "clusters"])
            pv = 2 * stats.t.sf(abs(b / se), G - 1)
            tot += 1
            n += sum(pv < k for k in (.1, .05, .01)) == c[j + 1].count("*")
check("Table 2, coefficients with the printed number of stars", tot, n, n == tot == 24)

# 5. Column 1 with a standard library, and with each of the three collinear skill controls left out
q = s[s["phase3"] == 1]
f = "totalingred ~ ai + newhire + tacit + round_diff + z_game_mean + z_game_min + phase2score + C(round)"
m = smf.ols(f, q).fit(cov_type="cluster", cov_kwds={"groups": q["team_id"].astype("category").cat.codes}, use_t=True)
b, se = t2.loc[0, "b_ai"], t2.loc[0, "se_ai"]
L.append(f"column 1, AI, statsmodels {m.params['ai']:.6f} ({m.bse['ai']:.6f}), ours {b:.6f} ({se:.6f}) -> "
         + ("PASS" if abs(m.params["ai"] - b) < 1e-6 and abs(m.bse["ai"] - se) < 1e-6 else "FAIL"))
base, Z = ["ai", "newhire", "tacit", "round_diff", "phase2score"], ["z_game_mean", "z_game_min", "z_game_max"]
bs = [table2.ols_cluster(q, "totalingred", base + [z for z in Z if z != o])["b"]["ai"] for o in Z]
L.append(f"column 1, AI, leaving out the mean, the minimum or the maximum skill: {', '.join(f'{x:.6f}' for x in bs)} -> "
         + ("PASS" if max(bs) - min(bs) < 1e-6 else "FAIL"))

# 6. What two steps of the authors' code that the notes to Table 2 do not mention do to column 1 (information, no target)
r = table2.ols_cluster(q, "totalingred", ["ai", "newhire", "tacit", "phase2score"] + Z[:2])
L.append(f"INFORMATION: AI without the round difficulty control: {r['b']['ai']:.4f} ({r['se']['ai']:.4f}), N {r['N']}")
fill = (q["team_id"].isin(["102411", "112501"])) | ((q["team_id"] == "112203") & (q["round"] == 7))
r = table2.ols_cluster(q[~fill], "totalingred", base + Z[:2])
L.append(f"INFORMATION: AI without the {int(fill.sum())} team-rounds whose difficulty is filled with the mean: "
         f"{r['b']['ai']:.4f} ({r['se']['ai']:.4f}), N {r['N']}")
L.append("SOME FAIL" if any("FAIL" in x for x in L) else "ALL PASS")
open(os.path.join(ROOT, "out", "second_check.txt"), "w").write("\n".join(L) + "\n")
print("\n".join(L))
