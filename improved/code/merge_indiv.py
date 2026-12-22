"""Translation of do_merge_indiv.do lines 14 to 315 (the part that feeds the team file), from the raw files
and the output of merge_team_1.py.

Writes out/temp/team_skills.csv (z_game_mean, z_game_min, z_game_max by team_id, round, pair) and
out/temp/indiv_pre_collapse.csv. Off the chain of Table 2 and not translated: the skills prediction (lines
229-263; skills_* are not controls of Table 2), phase2score_p* and z_game_p* (lines 266-297; dropped or unused
on the chain), and lines 318-417 (the individual file).
"""
import numpy as np
import pandas as pd
from common import raw, save, load, stata_merge, stata_mean_sd, ge, le

# line 14-18: individual ingredients merged 1:1 with the survey (all rows kept)
d = stata_merge(raw("indiv_ingred.dta"), raw("indiv_survey.dta"), ["team_id", "player", "round"]).drop(columns="_merge")

# lines 61-62: extra room
d["extraroom"] = ((d["round"].between(1, 6)) & d["player"].isin([5, 6])).astype(float)

# line 68: m:1 merge with phase 1 games (all rows kept; using-only rows get extraroom missing)
d = stata_merge(d, raw("indiv_phase1.dta"), ["team_id", "player"]).drop(columns="_merge")

# lines 134-137: the AI's games imputed
for g, v in zip([1, 2, 3, 4], [33.99, 28.58, 17.37, 23]):
    d.loc[d["player"] == 0, f"game{g}"] = v

# lines 141-145: z-scores over round 1 rows
for g in [1, 2, 3, 4]:
    m, s = stata_mean_sd(d.loc[d["round"] == 1, f"game{g}"])
    d[f"z_game{g}"] = ((d[f"game{g}"] - m) / s).astype("float32").astype(float)

# lines 149-151
d["z_game"] = (-d["z_game1"] - d["z_game2"] - d["z_game3"] + d["z_game4"]).astype("float32").astype(float)
m, s = stata_mean_sd(d.loc[d["round"] == 1, "z_game"])
d["z_game"] = ((d["z_game"] - m) / s).astype("float32").astype(float)

# lines 157-159 (Stata: a missing round is larger than any number)
d["phase2"] = le(d["round"], 6).astype(int)
d["phase3"] = ge(d["round"], 7).astype(int)

# lines 170-190: pair codes
pair = pd.Series(np.where(d["extraroom"] == 0, 1.0, np.nan), index=d.index)
P = d["player"]; R = d["round"]
E = d["explicit"] == 1; T = d["tacit"] == 1
C = d["control"] == 1; A = d["ai"] == 1; N = d["newhire"] == 1
rules = [
    T & P.isin([3, 4]),
    E & P.isin([3, 4]) & R.isin([1, 4]),
    E & P.isin([2, 4]) & R.isin([2, 5]),
    E & P.isin([2, 3]) & R.isin([3, 6]),
    E & C & P.isin([3, 4]) & R.isin([7, 10]),
    E & C & P.isin([2, 4]) & R.isin([8, 11]),
    E & C & P.isin([2, 3]) & R.isin([9, 12]),
    E & A & P.isin([0, 4]) & R.isin([7, 10]),
    E & A & P.isin([0, 3]) & R.isin([8, 11]),
    E & A & P.isin([3, 4]) & R.isin([9, 12]),
    E & N & P.isin([3, 4]) & R.isin([7, 10]),
    E & N & P.isin([2, 4]) & R.isin([8, 11]),
    E & N & P.isin([2, 3]) & R.isin([9, 12]),
]
for r in rules:
    pair[r] = 2.0
pair[pair.isna()] = 3.0
d["pair"] = pair

# line 198-220: m:1 merge with round difficulty; using-only rows dropped
diff = load("indiv_difficulty.csv")
d = stata_merge(d, diff, ["team_id", "round", "pair"], how_keep=("both", "left_only")).drop(columns="_merge")

save(d, "indiv_pre_collapse.csv")

# line 305: collapse by team_id, round, pair (Stata keeps groups with a missing by-value)
g = d.groupby(["team_id", "round", "pair"], dropna=False)["z_game"]
ts = pd.DataFrame({"z_game_mean": g.mean(), "z_game_min": g.min(), "z_game_max": g.max()}).reset_index()
for c in ["z_game_mean", "z_game_min", "z_game_max"]:
    ts[c] = ts[c].astype("float32").astype(float)
ts = ts.sort_values(["team_id", "pair", "round"], kind="mergesort")
save(ts, "team_skills.csv")
print("team_skills", ts.shape)
