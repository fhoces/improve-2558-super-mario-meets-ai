"""Translation of do_merge_team_2.do (the authors' team merge, part 2): the variables on the chain of Table 2.

Writes out/clean_team_ours.csv. Translated: the merges (lines 15-23), sample (line 35), phase2score (lines
40-99), phase2cfail (lines 106-169), round_diff_low/high (lines 177-180). Not translated (not used by Table 2):
round and treatment interactions, skill groups and labels (lines 183-247).
"""
import os
import pandas as pd
from common import load, raw, stata_merge, ROOT

d = load("team_temp.csv")
d = stata_merge(d, load("team_skills.csv"), ["team_id", "pair", "round"]).drop(columns="_merge")
d = stata_merge(d, raw("team_coordination.dta"), ["team_id", "pair", "round"]).drop(columns="_merge")

# line 35: a missing pair is not 3 in Stata
d["sample"] = (d["pair"] != 3).astype(int)

# lines 40-99 and 106-169: the Phase 2 mean of each team's pairings, assigned to its Phase 3 rows,
# kept as written (ordered player_1/player_2 pairs, no sample condition)
PAIRS = [(1, 2), (3, 4), (1, 3), (1, 4), (2, 4), (2, 3), (2, 0), (3, 0), (4, 0), (6, 2), (6, 3), (6, 4), (0, 2)]


def phase2_mean(d, x):
    out = pd.Series(float("nan"), index=d.index)
    p1, p2 = d["player_1"], d["player_2"]
    for t in sorted(d["team_id"].dropna().unique()):
        team = d["team_id"] == t
        for a, b in PAIRS:
            src = (d["phase2"] == 1) & team & (p1.isin([a, b]) | p2.isin([a, b]))
            val = d.loc[src, x].mean()  # r(mean) is missing when no row qualifies
            out[(d["phase3"] == 1) & team & (p1 == a) & (p2 == b)] = val
    return out.astype("float32").astype(float)


d["phase2score"] = phase2_mean(d, "totalingred")
d["phase2cfail"] = phase2_mean(d, "cfail")

# lines 177-180
med = d["round_diff"].dropna().median()
d["round_diff_low"] = (d["round_diff"].notna() & (d["round_diff"] <= med)).astype(int)
d["round_diff_high"] = (d["round_diff"].isna() | (d["round_diff"] > med)).astype(int)

d = d.sort_values(["team_id", "round", "pair"], kind="mergesort")
d.to_csv(os.path.join(ROOT, "out", "clean_team_ours.csv"), index=False)
print("clean_team_ours", d.shape)
