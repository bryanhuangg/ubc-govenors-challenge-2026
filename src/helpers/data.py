"""Fetchers for Bank of Canada Valet and Statistics Canada tables.

Usage
-----
    from helpers import data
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


def statcan_vector(
    *vectors: str, n: int = 2000, start: str | None = None
) -> pd.DataFrame:
    """Return one or more StatCan vectors (e.g. "v2062815") as a DataFrame.

    Indexed by reference period. Vector IDs may be given with or without the
    leading "v". Release timestamps are available via :func:`statcan_vector_meta`.
    """
    ids = [str(v).lower().lstrip("v") for v in vectors]
    r = requests.post(
        f"{STATCAN_WDS}/getDataFromVectorsAndLatestNPeriods",
        json=[{"vectorId": int(i), "latestN": n} for i in ids],
        timeout=90,
    )
    r.raise_for_status()
    cols = {}
    for item in r.json():
        if item.get("status") != "SUCCESS":
            continue
        obj = item["object"]
        vid = f"v{obj['vectorId']}"
        points = obj.get("vectorDataPoint", [])
        cols[vid] = pd.Series(
            {pd.Timestamp(p["refPer"]): _num(p["value"]) for p in points}
        )
    df = pd.DataFrame(cols).sort_index()
    if start:
        df = df.loc[pd.Timestamp(start) :]
    return df


def statcan_vector_meta(vector: str) -> dict:
    """Return WDS metadata for a single vector (title, frequency, PID, release time)."""
    vid = str(vector).lower().lstrip("v")
    r = requests.post(
        f"{STATCAN_WDS}/getSeriesInfoFromVector",
        json=[{"vectorId": int(vid)}],
        timeout=60,
    )
    r.raise_for_status()
    item = r.json()[0]
    if item.get("status") != "SUCCESS":
        return {}
    return item.get("object", {})


def statcan_last_release(vector: str) -> str | None:
    """Return the release timestamp of a vector's most recent observation."""
    vid = str(vector).lower().lstrip("v")
    r = requests.post(
        f"{STATCAN_WDS}/getDataFromVectorsAndLatestNPeriods",
        json=[{"vectorId": int(vid), "latestN": 1}],
        timeout=60,
    )
    r.raise_for_status()
    item = r.json()[0]
    if item.get("status") != "SUCCESS":
        return None
    points = item["object"].get("vectorDataPoint", [])
    return points[-1].get("releaseTime") if points else None


def valet_meta(series_id: str) -> dict:
    """Return Valet's ``seriesDetails`` for one series (label, description).

    Returns ``{}`` on any failure: metadata is a nicety, never worth failing a run.
    """
    try:
        r = requests.get(f"{VALET}/series/{series_id}/json", timeout=30)
        r.raise_for_status()
        return r.json().get("seriesDetails", {})
    except Exception:
        return {}
