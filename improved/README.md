# Super Mario Meets AI: a Python translation of the authors' Stata code for Table 2

Dell'Acqua, Kogut and Perkowski, "Super Mario Meets AI: Experimental Effects of Automation and Skills on Team
Performance and Coordination", The Review of Economics and Statistics 107(4): 951-966 (2025).
The authors posted their data and six Stata do-files (Harvard Dataverse doi:10.7910/DVN/C6XWVL, version 1.0,
2023-03-20, CC0; mirrored on OSF, node em5pz). This folder translates the chain that produces Table 2 into
Python so it runs without Stata, from the raw tables the authors posted.

## Inputs

- `inputs/raw/`: the eight .dta files of the package's folder `Data/raw data/` (copied unchanged; sha256 in
  `inputs/SOURCES.tsv`). Get them from the Dataverse record above (public, no sign-in).
- `inputs/authors_output/`: the authors' result files Table2.tex, Table1B.tex and TableB16.tex (for checks only).
- Optional, for checks only: the package's `Data` folder (shipped temp and clean files), given as PKG_DATA.

## Scripts (code/)

- `common.py`: paths and Stata's rules for missing values and merges.
- `merge_team_1.py`: do_merge_team_1.do. Round difficulty (the phase 2 prediction of Table B16, then a z-score).
  Writes out/temp/team_temp.csv, indiv_difficulty.csv, teamscoremerge.csv and out/tableB16_ours.csv.
- `merge_indiv.py`: do_merge_indiv.do lines 14 to 315. Game z-scores, pair codes, and the team-round skill
  mean, minimum and maximum. Writes out/temp/team_skills.csv.
- `merge_team_2.py`: do_merge_team_2.do, the variables Table 2 uses. Writes out/clean_team_ours.csv.
- `table2.py <team file> <out csv>`: do_analysis_team.do lines 14 to 110, all eight columns of Table 2, with
  Stata's clustered errors and equality tests.
- `check_against_shipped.py <package Data folder>`: compares every chain variable with the authors' shipped
  temp and clean files. Writes out/chain_checks.txt.
- `make_checks.py`: compares our tables with the authors' result files. Writes out/checks.txt.

## Tests (test/)

- `second_check.py`: checks that use other facts of the paper and the do-files (merge counts, footnote 11, all of
  Table 1B, the stars of Table 2, a standard library). Writes out/second_check.txt. Needs statsmodels.
- `test_stale_tier1.py`: a run without PKG_DATA must not report results left by an earlier run.

## How to run

    sh run_all.sh                                   # from the raw files only
    PKG_DATA="<package>/Data" sh run_all.sh         # also tier 1 on the shipped clean file, and the chain checks

Python 3 with pandas, numpy and scipy (statsmodels for test/second_check.py). A raw-only run took 87 seconds on a busy laptop.
Without PKG_DATA the run deletes out/table2_tier1.csv and out/chain_checks.txt, so an old result is not reported as new.

## Switches

- `COLLIN_TOL` in table2.py (1e-9): when a control is treated as collinear and omitted (see out/choices.tsv).
- `MARIO_RAW` (environment): another folder of raw files.

## What is not translated

The individual-level analysis (do_analysis_indiv.do), the other tables and figures, the skills prediction of
do_merge_indiv.do lines 229 to 263 and the interactions of do_merge_team_2.do lines 183 to 247: none enters
Table 2. Every choice is in out/choices.tsv. The full account is in IMPROVEMENT-REPORT.md.
