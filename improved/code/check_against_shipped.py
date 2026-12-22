"""Compare the translated chain with the authors' shipped temp and clean files (checks only, never inputs).

Usage: python3 check_against_shipped.py <folder 'Data' of the authors' package>   -> out/chain_checks.txt
"""
import os
import sys
import pandas as pd
from common import ROOT, TEMP

PKG = sys.argv[1]
TOL = 1e-5
lines = []


def compare(shipped, ours, keys, cols, label):
    a = pd.read_stata(os.path.join(PKG, shipped), convert_categoricals=False)
    o = pd.read_csv(ours, dtype={"team_id": str})
    m = a.merge(o, on=keys, how="outer", suffixes=("_authors", "_ours"), indicator=True)
    lines.append(f"{label}: rows authors {len(a)}, ours {len(o)}, matched on {'+'.join(keys)} {int((m._merge == 'both').sum())}")
    ok_all = (m._merge == "both").all()
    for c in cols:
        x, y = m[c + "_authors"].astype(float), m[c + "_ours"].astype(float)
        na = int((x.isna() != y.isna()).sum())
        diff = (x - y).abs()
        nbad = int((diff > TOL).sum())
        ok = na == 0 and nbad == 0
        ok_all = ok_all and ok
        lines.append(f"  {c}: max abs difference {diff.max():.3g}, rows over {TOL}: {nbad}, missing in one only: {na} -> {'PASS' if ok else 'FAIL'}")
    return ok_all


r1 = compare("temp data/indiv_difficulty.dta", os.path.join(TEMP, "indiv_difficulty.csv"),
             ["team_id", "pair", "round"], ["round_diff"], "indiv_difficulty")
r2 = compare("temp data/team_skills.dta", os.path.join(TEMP, "team_skills.csv"),
             ["team_id", "pair", "round"], ["z_game_mean", "z_game_min", "z_game_max"], "team_skills")
r3 = compare("clean data/clean_team.dta", os.path.join(ROOT, "out", "clean_team_ours.csv"),
             ["team_id", "pair", "round"],
             ["totalingred", "ai", "newhire", "tacit", "phase3", "sample", "round_diff", "z_game_mean",
              "z_game_min", "z_game_max", "phase2score", "phase2cfail", "cfail", "round_diff_low", "round_diff_high"],
             "clean_team")
lines.append("ALL PASS" if (r1 and r2 and r3) else "SOME FAIL")
open(os.path.join(ROOT, "out", "chain_checks.txt"), "w").write("\n".join(lines) + "\n")
print("\n".join(lines))
