#!/bin/sh
# Runs the whole chain from the authors' raw files, then the checks.
# Optional: PKG_DATA=<the 'Data' folder of the authors' package> to compare with their shipped temp and clean files
# and to run tier 1 on their clean_team.dta.
set -e
cd "$(dirname "$0")/code"
# Results of an earlier run with PKG_DATA must not be reported as results of this run.
rm -f ../out/table2_tier1.csv ../out/chain_checks.txt
python3 merge_team_1.py
python3 merge_indiv.py
python3 merge_team_2.py
python3 table2.py ../out/clean_team_ours.csv ../out/table2_tier2.csv > /dev/null
if [ -n "$PKG_DATA" ]; then
  python3 table2.py "$PKG_DATA/clean data/clean_team.dta" ../out/table2_tier1.csv > /dev/null
  python3 check_against_shipped.py "$PKG_DATA"
fi
python3 make_checks.py
