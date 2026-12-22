# Improvement of "Super Mario Meets AI: Experimental Effects of Automation and Skills on Team Performance and Coordination" (Dell'Acqua, Kogut and Perkowski)

The Review of Economics and Statistics 107(4), 2025.

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds the code of one improvement made by the census of quantitative analyses of AI and the US economy.
It holds a Python translation of the authors' Stata code, from their raw files to Table 2, with checks against their own files, all in
`improved/`. The translation was written by the census project. The repository holds none of the authors' materials and no data.

## Where to get the original materials

The authors' data and Stata code are on Harvard Dataverse, public and with no sign-in: https://doi.org/10.7910/DVN/C6XWVL (version 1.0, 20 March
2023, CC0 1.0). `improved/inputs/SOURCES.tsv` lists the files to download with their checksums, and section 7 of the report says where each goes.

## Running

Python 3 with pandas, numpy and scipy (statsmodels for the second check). From `improved/`:

    sh run_all.sh                                  # from the authors' raw files
    PKG_DATA="<package>/Data" sh run_all.sh        # also compares with their clean files
