# Improvement of "Super Mario Meets AI: Experimental Effects of Automation and Skills on Team Performance and Coordination" (Dell'Acqua, Kogut and Perkowski)

The Review of Economics and Statistics 107(4), 2025.

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds the code of one improvement made by the census of quantitative analyses of AI and the US economy.
It holds code, notes, tests and small tables of results, and no data.

| Folder | What it holds | Who wrote it |
|---|---|---|
| `original/` | The address of the authors' package | (nothing copied) |
| `improved/` | A Python translation of the authors' Stata code, from their raw files to Table 2, with checks against their own files | the census project, from the authors' code |

## How to get the data

All data are public and need no sign-in: https://doi.org/10.7910/DVN/C6XWVL (CC0 1.0). Section 7 of the report says where each file goes.

## Running

Python 3 with pandas, numpy and scipy (statsmodels for the second check). From `improved/`:

    sh run_all.sh                                  # from the authors' raw files
    PKG_DATA="<package>/Data" sh run_all.sh        # also compares with their clean files
