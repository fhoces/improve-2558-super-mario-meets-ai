"""Helpers shared by the translated scripts: paths and Stata's rules for missing values."""
import os
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
RAW = os.environ.get("MARIO_RAW", os.path.join(ROOT, "inputs", "raw"))
TEMP = os.path.join(ROOT, "out", "temp")


def raw(name):
    return pd.read_stata(os.path.join(RAW, name), convert_categoricals=False)


def stata_mean_sd(s):
    """Stata's summarize: mean and sd (n-1) over non-missing values."""
    s = pd.to_numeric(s, errors="coerce").dropna()
    return s.mean(), s.std(ddof=1)


def ge(s, v):
    """Stata's s >= v: a missing value is larger than any number."""
    return s.isna() | (s >= v)


def le(s, v):
    """Stata's s <= v: a missing value is never <= a number."""
    return s.notna() & (s <= v)


def stata_merge(master, using, on, how_keep=("both", "left_only", "right_only")):
    """Stata's merge: master values win for shared variables; returns the frame and the _merge codes."""
    shared = [c for c in using.columns if c in master.columns and c not in on]
    m = master.merge(using, on=on, how="outer", suffixes=("", "__u"), indicator="_merge")
    for c in shared:
        m[c] = m[c].where(m["_merge"] != "right_only", m[c + "__u"])
        m = m.drop(columns=c + "__u")
    m = m[m["_merge"].isin(how_keep)].copy()
    return m


def save(df, name):
    os.makedirs(TEMP, exist_ok=True)
    df.to_csv(os.path.join(TEMP, name), index=False)


def load(name):
    return pd.read_csv(os.path.join(TEMP, name), dtype={"team_id": str})
