"""Fetch the raw data for the productivity / slack EDA.

Run from anywhere:  python3 fetch_data.py
Uses only the Python standard library. Writes everything to ./data/raw/
and a log of what worked to ./data/raw/_fetch_log.json. Safe to re-run.
"""
from __future__ import annotations

import csv
import io
import json
import time
import urllib.request
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
RAW = HERE / "data" / "raw"
RAW.mkdir(parents=True, exist_ok=True)
WDS = "https://www150.statcan.gc.ca/t1/wds/rest"
VALET = "https://www.bankofcanada.ca/valet"
UA = {"User-Agent": "Mozilla/5.0 (UBC Governor's Challenge EDA)"}
LOG: dict[str, str] = {}


def _get(url: str, timeout: int = 120) -> bytes:
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def _post(url: str, payload, timeout: int = 120):
    req = urllib.request.Request(
        url, data=json.dumps(payload).encode(), method="POST",
        headers={**UA, "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read())


def step(name):
    def deco(fn):
        def run(*a, **k):
            t = time.time()
            try:
                msg = fn(*a, **k) or "ok"
                LOG[name] = f"OK ({time.time()-t:.0f}s) {msg}"
            except Exception as e:  # keep going, log the failure
                LOG[name] = f"FAILED: {type(e).__name__}: {e}"
            print(f"{name:<45} {LOG[name][:110]}")
        return run
    return deco


# --- Statistics Canada full tables (data + metadata/footnotes) ---------------
def statcan_table(pid: str):
    digits = pid.replace("-", "")[:8]

    @step(f"statcan table {pid}")
    def _():
        meta = json.loads(_get(f"{WDS}/getFullTableDownloadCSV/{digits}/en"))
        z = zipfile.ZipFile(io.BytesIO(_get(meta["object"], timeout=600)))
        for n in z.namelist():
            out = RAW / (f"statcan_{digits}_metadata.csv" if "MetaData" in n
                         else f"statcan_{digits}.csv")
            out.write_bytes(z.read(n))
        return f"{len(z.namelist())} files"
    _()


# --- StatCan series picked out of a big table by member names ---------------
def statcan_members(pid: str, label: str, picks: dict[str, str], n: int = 700):
    digits = int(pid.replace("-", "")[:8])

    @step(f"statcan {pid} :: {label}")
    def _():
        md = _post(f"{WDS}/getCubeMetadata", [{"productId": digits}])[0]["object"]
        coord = []
        for dim in md["dimension"]:
            want = picks.get(dim["dimensionNameEn"])
            members = {m["memberNameEn"].strip().lower(): m["memberId"] for m in dim["member"]}
            if want is None:
                coord.append(1)
            elif want.lower() in members:
                coord.append(members[want.lower()])
            else:
                raise KeyError(f"{dim['dimensionNameEn']}: '{want}' not in {list(members)[:25]}")
        coord += [0] * (10 - len(coord))
        res = _post(f"{WDS}/getDataFromCubePidCoordAndLatestNPeriods",
                    [{"productId": digits, "coordinate": ".".join(map(str, coord)), "latestN": n}])[0]
        if res.get("status") != "SUCCESS":
            raise RuntimeError(str(res)[:300])
        obj = res["object"]
        out = RAW / f"statcan_{digits}__{label}.csv"
        with out.open("w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["ref_period", "value", "release_time", "vector", "coordinate"])
            for p in obj["vectorDataPoint"]:
                w.writerow([p["refPer"], p["value"], p.get("releaseTime"), f"v{obj['vectorId']}", obj["coordinate"]])
        return f"v{obj['vectorId']}, {len(obj['vectorDataPoint'])} obs"
    _()


# --- Bank of Canada Valet ----------------------------------------------------
def valet_series(sid: str, start: str = "1975-01-01"):
    @step(f"valet {sid}")
    def _():
        d = json.loads(_get(f"{VALET}/observations/{sid}/json?start_date={start}"))
        (RAW / f"valet_{sid}.json").write_text(json.dumps(
            {"seriesDetail": d.get("seriesDetail"), "observations": d["observations"]}))
        return f"{len(d['observations'])} obs"
    _()


def valet_lists():
    @step("valet series + group lists")
    def _():
        (RAW / "valet_list_series.json").write_bytes(_get(f"{VALET}/lists/series/json"))
        (RAW / "valet_list_groups.json").write_bytes(_get(f"{VALET}/lists/groups/json"))
    _()


def valet_group(g: str):
    @step(f"valet group {g}")
    def _():
        d = json.loads(_get(f"{VALET}/observations/group/{g}/json?start_date=1975-01-01"))
        (RAW / f"valet_group_{g}.json").write_text(json.dumps(d))
        return f"{len(d.get('observations', []))} obs"
    _()


# --- FRED (US comparison, no key needed for the CSV endpoint) ----------------
def fred(sid: str):
    @step(f"fred {sid}")
    def _():
        (RAW / f"fred_{sid}.csv").write_bytes(
            _get(f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={sid}"))
    _()


if __name__ == "__main__":
    # Productivity, unit labour cost, hours, compensation (business sector, quarterly)
    statcan_table("36-10-0206-01")
    # Same measures by industry (for goods vs services / composition)
    statcan_table("36-10-0207-01")
    # Multifactor productivity, capital and labour input (annual)
    statcan_table("36-10-0208-01")
    # Industrial capacity utilization (quarterly)
    statcan_table("16-10-0109-01")
    # Non-permanent residents and population (quarterly)
    statcan_table("17-10-0121-01")
    statcan_table("17-10-0009-01")
    # Job vacancies (quarterly JVWS, and monthly SEPH)
    statcan_table("14-10-0432-01")
    statcan_table("14-10-0406-01")

    # Labour Force Survey, Canada, SA, monthly
    for age in ["15 years and over", "25 to 54 years"]:
        tag = "15plus" if age.startswith("15") else "25to54"
        for ch in ["Unemployment rate", "Participation rate", "Employment rate",
                   "Population", "Labour force", "Employment"]:
            statcan_members("14-10-0287-01", f"{tag}_{ch.lower().replace(' ', '_')}", {
                "Geography": "Canada", "Labour force characteristics": ch,
                "Gender": "Total - Gender", "Age group": age,
                "Statistics": "Estimate", "Data type": "Seasonally adjusted"})
    # Real GDP, expenditure-based, chained 2017 dollars, SAAR (quarterly)
    statcan_members("36-10-0104-01", "real_gdp", {
        "Geography": "Canada", "Prices": "Chained (2017) dollars",
        "Seasonal adjustment": "Seasonally adjusted at annual rates",
        "Estimates": "Gross domestic product at market prices"})

    # Bank of Canada
    valet_lists()
    for s in ["INDINF_OUTGAPMPR_Q", "INDINF_OUTGAPI_Q", "INDINF_OUTGAPM_Q",
              "CPI_TRIM", "CPI_MEDIAN", "CPI_COMMON", "STATIC_TOTALCPICHANGE",
              "V39079", "INDINF_CPI_TRIM_Q"]:
        valet_series(s)
    for g in ["INDINF_CAPACITY", "INDINF", "BOS_CORE", "BOS", "LABOUR_MARKET_INDICATORS"]:
        valet_group(g)  # some of these group names are guesses; failures are fine

    # US comparison
    for s in ["OPHNFB", "ULCNFB", "PRS85006112", "UNRATE"]:
        fred(s)

    (RAW / "_fetch_log.json").write_text(json.dumps(LOG, indent=2))
    ok = sum(v.startswith("OK") for v in LOG.values())
    print(f"\nDone: {ok}/{len(LOG)} succeeded. Files in {RAW}")
