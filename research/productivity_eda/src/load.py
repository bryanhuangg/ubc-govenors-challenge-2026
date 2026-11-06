"""Load raw downloads into tidy pandas Series (quarterly or monthly, DatetimeIndex)."""
from __future__ import annotations
import json
from pathlib import Path
import pandas as pd

RAW = Path(__file__).resolve().parents[1] / "data" / "raw"


def _sc(fname):
    return pd.read_csv(RAW / fname, low_memory=False)


def sc_series(fname, **filters) -> pd.Series:
    df = _sc(fname)
    for col, val in filters.items():
        col = col.replace("__", " ")
        df = df[df[col] == val]
    idx = df.REF_DATE.astype(str)
    idx = pd.to_datetime(idx, format="%Y") if idx.str.fullmatch(r"\d{4}").all() else pd.to_datetime(idx)
    s = df.set_index(idx)["VALUE"].astype(float).sort_index()
    if s.index.duplicated().any():
        raise ValueError(f"duplicate dates for {fname} {filters}")
    return s


def lfs(tag) -> pd.Series:
    df = pd.read_csv(RAW / f"statcan_14100287__{tag}.csv")
    return df.set_index(pd.to_datetime(df.ref_period))["value"].astype(float).sort_index()


def valet(sid) -> pd.Series:
    d = json.loads((RAW / f"valet_{sid}.json").read_text())
    obs = d["observations"]
    return pd.Series({pd.Timestamp(o["d"]): float(o[sid]["v"]) for o in obs if sid in o and o[sid].get("v") not in (None, "")}).sort_index()


def valet_group(g, sid) -> pd.Series:
    d = json.loads((RAW / f"valet_group_{g}.json").read_text())
    return pd.Series({pd.Timestamp(o["d"]): float(o[sid]["v"]) for o in d["observations"] if sid in o and o[sid].get("v") not in (None, "")}).sort_index()


def fred(sid) -> pd.Series:
    df = pd.read_csv(RAW / f"fred_{sid}.csv")
    df = df[pd.to_numeric(df[sid], errors="coerce").notna()]
    return df.set_index(pd.to_datetime(df.observation_date))[sid].astype(float)


P = "Labour productivity measures and related measures"


def prod(measure, file="statcan_36100206.csv"):
    return sc_series(file, **{P.replace(" ", "__"): measure})


def prod_ind(measure, industry):
    return sc_series("statcan_36100207.csv", **{
        "Labour__productivity__measures__and__related__variables": measure,
        "North__American__Industry__Classification__System__(NAICS)": industry})


def mfp(var, industry="Business sector"):
    return sc_series("statcan_36100208.csv", **{
        "Multifactor__productivity__and__related__variables": var,
        "North__American__Industry__Classification__System__(NAICS)": industry})
