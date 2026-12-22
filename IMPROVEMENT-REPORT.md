# Improvement report: Super Mario Meets AI

| | |
|---|---|
| Study | Super Mario Meets AI: Experimental Effects of Automation and Skills on Team Performance and Coordination |
| Authors | Fabrizio Dell'Acqua, Bruce Kogut and Patryk Perkowski, 2025 |
| Version used | The Review of Economics and Statistics 107(4): 951-966, published online 17 July 2025, https://doi.org/10.1162/rest_a_01328 |
| Census score before | 4 of 7: licensed software, needs Stata |
| Census score after | 7 of 7: re-run from the raw files the authors posted, the main number matches; mark "our translation" |
| Date | 18 December 2026 (searches, code, checks); 21 December 2026 (second check, this report) |
| Done by | Claude Opus 5.5 (searches, plan, code and checks) and Claude Opus 5.6 (second check, report), under the census project's improvement protocol |
| Cost | 9.35 dollars at API list prices: 7.44 for the plan, code and checks of 18 December and 1.91 for the second check. The estimate before the work was 3 to 9 dollars |

## 1. Summary
The authors posted their data and code, but the code needs Stata, a paid program. This work adds a Python translation of
the code behind Table 2, which runs from the raw data files without Stata. It gives -0.5062 for the effect of the AI
co-worker on the ingredients a team returns per round, against the published -0.51 (Table 2, column 1), which moves
the study from 4 to 7 of 7.

## 2. What the authors published
- **Harvard Dataverse**, https://doi.org/10.7910/DVN/C6XWVL, version 1.0, 20 March 2023, license CC0 1.0: 58 files. They
  include six Stata do-files, eight raw data files, the intermediate and clean files, the result tables, a data guide
  and the manuscript.
- **OSF**, node em5pz: a copy of the same package. The do-files, the raw files and the clean team file are identical.
- Other places searched on 18 December 2026: GitHub (title and authors' names) and Zenodo, nothing by the authors. One
  author's own page and CV link the article only.
- Not seen: openICPSR answered with an error. Addresses tried for the pages of the other two authors refused the script.

## 3. What was improved
All code is in `code/`. It covers the chain that ends in Table 2.

- `merge_team_1.py` builds the index of round difficulty: the prediction regression of Table B.16, then a z-score.
- `merge_indiv.py` builds the skill index from the four games of Phase 1, and the skill of each team.
- `merge_team_2.py` joins the files and adds each pair's average performance in Phase 2.
- `table2.py` estimates the eight columns of Table 2, with errors clustered by firm as Stata computes them.
- `check_against_shipped.py` and `make_checks.py` compare every stage with the authors' own files.

## 4. How it was checked
The checks of 18 December were run again on 21 December 2026 by a second agent, in a separate copy. Every output file was
identical. The authors' files were downloaded again for this, and their checksums match those Dataverse lists.

- **Main number: matches.** Both rows below use the same code. The first starts from the authors' clean file, the second
  from their raw files.

| Table 2, column 1 | AI | Standard error | Team-rounds | p-value, AI = new hire |
|---|---|---|---|---|
| Published | -0.51 | 0.19 | 660 | 0.288 |
| From the authors' clean file | -0.5062 | 0.1874 | 660 | 0.2878 |
| From the raw files | -0.5062 | 0.1874 | 660 | 0.2878 |

- **Table 2, all eight columns: 84 of 84 numbers equal at the printed digits.** The stars agree for all 24 coefficients.
- **Each stage against the authors' intermediate and clean files: passed.** The rows are the same, and every variable
  compared is equal within 0.00001.
- **Table B.16: 18 of 18 numbers equal. Table 1, panel B: 40 of 40 equal** in the authors' result file.
- **Footnote 11: matches.** The average skill index is 0.37 for the AI and 0.33 for the new hires, in the paper and here.
- **Counts of unmatched rows stated in the authors' code: three of four merges agree.** For the fourth, a comment speaks
  of 6 rows without a difficulty score and the posted files have none. The merged file still equals the authors' own.
- **A standard statistics library gives the same estimate and standard error** for column 1.
- **One error found and fixed on 21 December.** A run from the raw files alone could report an old result for the authors'
  clean file as if it were new. The run now deletes old results first, and a test covers it. No number changed.

## 5. What it does not do
- It does not go behind the posted raw files. The game recordings and the sheets on which assistants coded them are not
  public.
- It does not translate the other tables and figures, such as coordination failures (Table 3) or trust and effort (Table 4).
- It does not reproduce two numbers of the text: 6.12 fewer ingredients per firm is the authors' arithmetic on 0.51, and
  no posted code computes the 13 percent lower bonus.
- Stata itself was not run.

## 6. Choices the paper does not state
All are in `out/choices.tsv`. The ones that matter most:

- **Skill controls.** The authors' code lists the mean, the minimum and the maximum skill of a team. A team has two
  players, so the mean is always halfway between the other two and one control must go. The code leaves out the maximum.
  Leaving out either of the others gives the same AI coefficient.
- **Round difficulty as a control.** The authors' code has it. The notes to Table 2 and the footnotes on the controls do
  not name it. It is kept. Without it the AI coefficient is -0.63 (standard error 0.20).
- **Missing round difficulty.** The recipes are missing for 26 of the 660 team-rounds, all in three firms with the AI.
  The authors' code fills in the average, and the paper does not mention it. It is kept. Without those team-rounds the AI
  coefficient is -0.48 (standard error 0.20).
- **Control mean.** The code takes it over control teams that change partners every round, which the note to Table 2 does
  not say. It is kept, and gives the printed 12.992.

## 7. How to get the data
All data are public and need no sign-in: https://doi.org/10.7910/DVN/C6XWVL, license CC0 1.0. Put the eight files of
`Data/raw data/` in `inputs/raw/`, and `Table1B.tex`, `Table2.tex` and `TableB16.tex` in `inputs/authors_output/`. The
checksums are in `inputs/SOURCES.tsv`. This repository holds no data.

## 8. How to run it
Python 3 with pandas, numpy and scipy (statsmodels for the second check). Run with Python 3.11.11, pandas 2.2.3, numpy
1.26.4, scipy 1.13.1 and statsmodels 0.14.6.

From the folder `improved/`:

```
sh run_all.sh
PKG_DATA="<package>/Data" sh run_all.sh
python3 test/second_check.py
python3 test/test_stale_tier1.py
```

The first command needs only the raw files. The second also needs the `Data` folder of the authors' package, for the
comparison with their intermediate and clean files.

## 9. Files
- original/: a note with the address of the authors' package (section 7).
- improved/ (the files of this work): `README.md`; `run_all.sh`; `code/`, the scripts; `out/`, the choices, the results
  and the checks; `test/`, the second check and one test; `inputs/SOURCES.tsv`, the list of files to download.
