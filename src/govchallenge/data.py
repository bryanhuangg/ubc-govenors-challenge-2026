"""Fetchers for Bank of Canada Valet and Statistics Canada tables.

Usage
-----
    from govchallenge import data
    rate = data.valet("V39079", start="2015-01-01")       # overnight target
    cpi  = data.statcan_table("18-10-0004-01")             # full CPI table
"""

from __future__ import annotations

import io
import zipfile
from pathlib import Path

import pandas as pd
import requests

VALET = "https://www.bankofcanada.ca/valet"
STATCAN_WDS = "https://www150.statcan.gc.ca/t1/wds/rest"
RAW = Path(__file__).resolve().parents[2] / "data" / "raw"


def valet(*series: str, start: str | None = None, end: str | None = None) -> pd.DataFrame:
    """Return one or more Valet series as a DataFrame indexed by date."""
    params = {}
    if start:
        params["start_date"] = start
    if end:
        params["end_date"] = end
    url = f"{VALET}/observations/{','.join(series)}/json"
    r = requests.get(url, params=params, timeout=60)
    r.raise_for_status()
    obs = r.json()["observations"]
    rows = {o["d"]: {s: _num(o.get(s, {}).get("v")) for s in series} for o in obs}
    df = pd.DataFrame.from_dict(rows, orient="index")
    df.index = pd.to_datetime(df.index)
    return df.sort_index()


def statcan_table(pid: str, cache: bool = True) -> pd.DataFrame:
    """Download a full Statistics Canada table (e.g. "18-10-0004-01") as a DataFrame.

    Caches the CSV under data/raw/statcan_<pid>.csv.
    """
    pid_digits = pid.replace("-", "")[:8]
    cache_path = RAW / f"statcan_{pid_digits}.csv"
    if cache and cache_path.exists():
        return pd.read_csv(cache_path, low_memory=False)

    r = requests.get(f"{STATCAN_WDS}/getFullTableDownloadCSV/{pid_digits}/en", timeout=60)
    r.raise_for_status()
    zip_url = r.json()["object"]
    z = requests.get(zip_url, timeout=300)
    z.raise_for_status()
    with zipfile.ZipFile(io.BytesIO(z.content)) as zf:
        name = next(n for n in zf.namelist() if n.endswith(".csv") and "MetaData" not in n)
        df = pd.read_csv(zf.open(name), low_memory=False)

    if cache:
        RAW.mkdir(parents=True, exist_ok=True)
        df.to_csv(cache_path, index=False)
    return df


def _num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None
