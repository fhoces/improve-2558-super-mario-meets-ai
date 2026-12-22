"""Translation of do_merge_team_1.do (the authors' team merge, part 1), from the raw files only.

Writes out/temp/team_temp.csv, indiv_difficulty.csv, teamscoremerge.csv and out/tableB16_ours.csv.
"""
import os
import numpy as np
import pandas as pd
from common import raw, save, stata_merge, stata_mean_sd, ROOT
from table2 import ols_cluster_generic

ANY = ["any_CMF", "any_CMM", "any_CFF", "any_CCM", "any_CCF", "any_MMF", "any_MFF"]
REC = ["recipe_CMF", "recipe_CMM", "recipe_CFF", "recipe_CCM", "recipe_CCF", "recipe_MMF", "recipe_MFF"]

# lines 15-21: team_lab merged 1:1 with team_recipes (all rows kept; 90 pair 3 rows have no recipes)
d = stata_merge(raw("team_lab.dta"), raw("team_recipes.dta"), ["team_id", "pair", "round"])
d = d.drop(columns="_merge")

# line 40: rowtotal counts missing as 0
d["count"] = d[REC].fillna(0).sum(axis=1)

# line 52: fit on phase 2 with round and team effects, clustered by team
fit = ols_cluster_generic(d[d["phase2"] == 1], "totalingred", ANY + ["count"],
                          factors=["round", "team_id"])
b = fit["b"]
pd.DataFrame({"var": ANY + ["temp_count"],
              "coef": [b[v] for v in ANY] + [b["count"]],
              "se": [fit["se"][v] for v in ANY] + [fit["se"]["count"]]}).assign(
    r2=fit["r2"], N=fit["N"]).to_csv(os.path.join(ROOT, "out", "tableB16_ours.csv"), index=False)

# lines 66-69: predict with count, round and team set to 0: the round and team indicators are all 0 at
# level 0, so the prediction is the constant plus the recipe terms (missing when a recipe term is missing)
xb = b["_cons"] + sum(b[v] * d[v] for v in ANY)
d["round_diff"] = xb.astype("float32").astype(float)  # predict stores a float

# lines 73-75: mean fill for two teams in Phase 3 and one team-round
m, _ = stata_mean_sd(d["round_diff"])
fill = (d["team_id"].isin(["102411", "112501"]) & (d["phase3"] == 1)) | ((d["team_id"] == "112203") & (d["round"] == 7))
d.loc[fill, "round_diff"] = np.float32(m)

# lines 79-80: z-score with the sign flipped
m, s = stata_mean_sd(d["round_diff"])
d["round_diff"] = (-1 * (d["round_diff"] - m) / s).astype("float32").astype(float)

d = d.drop(columns=["count"])

# lines 157-172: files for the individual merge
save(d[["team_id", "pair", "round", "round_diff"]], "indiv_difficulty.csv")
save(d[d["team_id"].isin(["102411", "112203", "112501"])][["team_id", "pair", "player_1", "player_2", "round", "totalingred"]],
     "teamscoremerge.csv")

# lines 95-147 (phase2score) are dropped and rebuilt in do_merge_team_2.do: not translated here.
d = d.sort_values(["team_id", "round", "pair"], kind="mergesort")
save(d, "team_temp.csv")
print("team_temp", d.shape, "round_diff non-missing", d["round_diff"].notna().sum())
