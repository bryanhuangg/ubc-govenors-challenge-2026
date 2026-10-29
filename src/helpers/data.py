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


# Retail pump prices at self-service stations, StatCan table 18-10-0001-01, one vector per city.
# The table has no national diesel price and a national gasoline price (v1352087861) only from
# 2006, so both fuels use the same 13 cities, the ones with every month since January 1990 for
# both. In order: Calgary, Charlottetown and Summerside, Edmonton, Montreal, Ottawa-Gatineau,
# Quebec, Regina, Toronto, Vancouver, Victoria, Whitehorse, Winnipeg, Yellowknife.
PUMP_PRICE_VECTORS = {
    "gasoline": ["v735087", "v735092", "v735086", "v735096", "v735097", "v735095", "v735084",
                 "v735098", "v735088", "v735089", "v735090", "v735083", "v735091"],
    "diesel": ["v735139", "v735144", "v735138", "v735146", "v735147", "v735145", "v735136",
               "v735148", "v735140", "v735141", "v735142", "v735135", "v735143"],
}


def pump_price(fuel: str) -> pd.Series:
    """Average retail pump price, monthly, cents per litre: ``"gasoline"`` (regular unleaded)
    or ``"diesel"``, at self-service stations.

    The unweighted mean of 13 cities (see ``PUMP_PRICE_VECTORS``), from 1990. For gasoline its
    quarterly growth has a 0.995 correlation with StatCan's national average over 2006-2026,
    and its level runs about 2 cents above it.
    """
    cities = statcan_vector(*PUMP_PRICE_VECTORS[fuel], n=2000).astype(float)
    return cities.dropna().mean(axis=1).rename(fuel)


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


# ---------------------------------------------------------------------------
# Sources with no API: downloaded once, cached as CSV under data/raw
# ---------------------------------------------------------------------------

GSCPI_URL = "https://www.newyorkfed.org/medialibrary/research/interactives/gscpi/downloads/gscpi_data.xlsx"
EIA_BRENT_URL = "https://www.eia.gov/dnav/pet/hist_xls/RBRTEm.xls"
TPU_URL = "https://www.matteoiacoviello.com/tpu_files/tpu_web_latest.xlsx"
FRED_GRAPH_URL = "https://fred.stlouisfed.org/graph/fredgraph.csv"
_BROWSER = {"User-Agent": "Mozilla/5.0"}


def _external_series(name: str, download, cache: bool = True) -> pd.Series:
    """Read ``data/raw/<name>.csv`` (columns date, value); download and cache it if missing."""
    path = RAW / f"{name}.csv"
    if cache and path.exists():
        df = pd.read_csv(path, parse_dates=["date"])
        return pd.Series(df["value"].values, index=pd.DatetimeIndex(df["date"]), name=name)
    s = download().rename(name)
    if cache:
        RAW.mkdir(parents=True, exist_ok=True)
        s.rename_axis("date").rename("value").to_csv(path)
    return s


def _month_start(s: pd.Series) -> pd.Series:
    """Stamp a monthly series at the first of the month, like StatCan and Valet do."""
    s = s.dropna()
    s.index = pd.DatetimeIndex(s.index).to_period("M").to_timestamp()
    return s[~s.index.duplicated(keep="last")].sort_index()


def gscpi(cache: bool = True) -> pd.Series:
    """NY Fed Global Supply Chain Pressure Index, monthly, in standard deviations from its mean.

    Cached as ``data/raw/gscpi.csv``. Downloading needs ``xlrd``: the file is
    Excel 97 format despite its .xlsx name.
    """
    def download() -> pd.Series:
        r = requests.get(GSCPI_URL, headers=_BROWSER, timeout=60)
        r.raise_for_status()
        df = pd.read_excel(io.BytesIO(r.content), sheet_name="GSCPI Monthly Data", engine="xlrd")
        df = df[["Date", "GSCPI"]].dropna()
        return _month_start(pd.Series(pd.to_numeric(df["GSCPI"]).values, index=pd.to_datetime(df["Date"])))
    return _external_series("gscpi", download, cache)


def brent(cache: bool = True) -> pd.Series:
    """EIA Europe Brent spot price, monthly average, US dollars per barrel.

    Cached as ``data/raw/brent_monthly.csv``. Downloading needs ``xlrd``.
    """
    def download() -> pd.Series:
        r = requests.get(EIA_BRENT_URL, headers=_BROWSER, timeout=60)
        r.raise_for_status()
        df = pd.read_excel(io.BytesIO(r.content), sheet_name="Data 1", skiprows=2, engine="xlrd")
        return _month_start(pd.Series(pd.to_numeric(df.iloc[:, 1]).values, index=pd.to_datetime(df.iloc[:, 0])))
    return _external_series("brent_monthly", download, cache)


def tpu(cache: bool = True) -> pd.Series:
    """Trade policy uncertainty index (Caldara, Iacoviello, Molligo, Prestipino and Raffo), monthly
    from 1960: the share of newspaper articles on trade-policy uncertainty, scaled so 100 = one
    article in a hundred.

    Cached as ``data/raw/tpu_monthly.csv``; delete it to refresh. Downloading needs ``openpyxl``.
    """
    def download() -> pd.Series:
        r = requests.get(TPU_URL, headers=_BROWSER, timeout=60)
        r.raise_for_status()
        df = pd.read_excel(io.BytesIO(r.content), sheet_name="TPU_MONTHLY", engine="openpyxl")
        df = df[["DATE", "TPU"]].dropna()
        return _month_start(pd.Series(pd.to_numeric(df["TPU"]).values, index=pd.to_datetime(df["DATE"])))
    return _external_series("tpu_monthly", download, cache)


def _fred_daily(series_id: str) -> pd.Series:
    """One daily FRED series: the API when a key is found, else the keyless CSV endpoint."""
    from .targets import fred, fred_key  # targets imports this module
    if fred_key():
        return fred(series_id).dropna()
    r = requests.get(FRED_GRAPH_URL, params={"id": series_id}, timeout=120)  # FRED stalls on a bare browser UA
    r.raise_for_status()
    df = pd.read_csv(io.StringIO(r.text))
    return pd.Series(pd.to_numeric(df.iloc[:, 1], errors="coerce").values, index=pd.to_datetime(df.iloc[:, 0])).dropna()


def us_policy_rate(cache: bool = True) -> pd.Series:
    """US federal funds target rate, monthly average of daily values, %: FRED DFEDTAR to
    15 Dec 2008, then the midpoint of the target range (DFEDTARL, DFEDTARU).

    Cached as ``data/raw/us_policy_rate.csv`` so no FRED key is needed; delete it to refresh.
    """
    def download() -> pd.Series:
        single = _fred_daily("DFEDTAR")
        mid = (_fred_daily("DFEDTARL") + _fred_daily("DFEDTARU")).dropna() / 2
        daily = pd.concat([single[single.index < mid.index.min()], mid]).sort_index()
        return daily.resample("MS").mean().dropna()
    return _external_series("us_policy_rate", download, cache)
