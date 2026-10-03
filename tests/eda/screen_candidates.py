"""Screen every candidate in ``candidates.csv`` and rank them.

    python -m eda.screen_candidates                      # every row
    python -m eda.screen_candidates --only GSCPI,NHPI    # a few
    python -m eda.screen_candidates --no-figures         # faster
    python -m eda.screen_candidates --jobs 8             # parallel; order of output is kept

The targets are fetched once and reused. A batch writes to a dated folder,
``reports/eda/<YYYY-MM-DD>_variable_search/`` (``--out`` overrides). Each candidate
gets ``<panel_name>/`` there (``report.md``, ``summary.json``, figures), and
the batch writes ``ranking.csv`` and ``ranking.md`` beside them: one row
per candidate with its verdict, the number of clear and marginal passes, the
chosen transform, and per target the gate result, best out-of-sample RMSE
ratio, peak lead and the sign check against ``variable_notes.toml``.

``candidates.csv`` is the team's variable tracker, one row per series:

    panel_name   the column name the model code would use (also the output folder)
    source       valet | statcan | fred | panel | data | unavailable | target
    source_id    the Valet series, StatCan vector, FRED series (needs FRED_API_KEY),
                 ``helpers.panel`` name or ``helpers.data`` function
    units        the screener's ``--units`` override (blank = auto)
    agg          ``monthly_mean`` to average a daily series to months first
    start        earliest date to load (blank = ``--start``)

Rows whose source is ``unavailable`` or ``target`` are listed in the ranking
as not screened, with the reason, so the tracker and the ranking stay in step.
"""

from __future__ import annotations

import argparse
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import pandas as pd

from . import screen
from .engine.config import REPO
from .engine.variable import Variable

CANDIDATES = Path(__file__).resolve().parent / "candidates.csv"
OUT = REPO / "reports" / "eda" / f"{pd.Timestamp.today():%Y-%m-%d}_variable_search"
DEFAULT_START = "1990-01-01"


def load_candidate(row: pd.Series, start: str | None) -> Variable:
    """Build a :class:`Variable` from one row of ``candidates.csv``."""
    var = _load(row, start)
    if row.get("agg") == "monthly_mean":
        # Daily series (bond yields) are averaged to months, as the quarterly
        # panel averages them within the quarter; it also keeps the diagnostics
        # comparable with the monthly candidates and the run under a minute.
        var.series = var.series.resample("MS").mean().dropna()
    return var


def _load(row: pd.Series, start: str | None) -> Variable:
    kind, sid, name = row["source"], str(row["source_id"]), row["panel_name"]
    start = row["start"] if isinstance(row["start"], str) and row["start"] else start
    if kind == "valet":
        return screen.from_valet(sid, start=start, name=name)
    if kind == "statcan":
        return screen.from_statcan(sid, start=start, name=name)
    if kind == "panel":
        from helpers import panel
        sd = panel.SERIES[sid]
        s = sd.fetch()
        s = s.loc[start:] if start else s
        return Variable(name=name, series=s, source=sd.source, units=sd.units,
                        description=sd.label, series_id=sid)
    if kind == "fred":
        from helpers import targets
        s = targets.fred(sid)
        s = s.loc[start:] if start else s
        return Variable(name=name, series=s, source=f"FRED · {sid}", series_id=sid)
    if kind == "data":
        from helpers import data
        s = getattr(data, sid)()
        s = s.loc[start:] if start else s
        return Variable(name=name, series=s, source=f"helpers.data.{sid}", series_id=name)
    raise ValueError(f"{name}: unknown source kind {kind!r}")


def summarise(row: pd.Series, result: dict, outdir: Path, seconds: float) -> dict:
    """One ranking row from a screener result."""
    ver = result["verdict"]
    cov = result["coverage"]
    gate = ver["gate"]["per_target"]
    econ = {e["key"]: e for e in result.get("economics", {}).get("per_target", [])}
    out = {
        **_tracker_cols(row),
        "status": "screened",
        "verdict": ver["recommendation"].split(" —")[0],
        "clear_passes": sum(1 for g in gate if g.get("passed") and not g.get("marginal")),
        "marginal_passes": sum(1 for g in gate if g.get("marginal")),
        "targets_passed": ver["gate"]["n_targets_passed"],
        "transform": ver["recommended_transform"],
        "read_as": result["transform_choice"]["read_as"],
        "integration": ver["integration_order"],
        "frequency": ver["frequency"],
        "start": cov["start"],
        "end": cov["end"],
        "years": cov["years_of_history"],
        "n_obs": cov["n_obs"],
    }
    keys = list(result.get("relationships", {}))
    for key, g in zip(keys, gate):
        if not g.get("evaluated"):
            out[f"{key}_gate"] = "n/a"
            continue
        out[f"{key}_gate"] = "clear" if (g["passed"] and not g["marginal"]) else ("marginal" if g["passed"] else "fail")
        out[f"{key}_rmse_ratio"] = g.get("best_rmse_ratio")
        out[f"{key}_peak_lead"] = g.get("peak_lead")
        out[f"{key}_peak_corr"] = g.get("peak_corr")
        out[f"{key}_granger_p"] = g.get("granger_pvalue")
        out[f"{key}_sign"] = econ.get(key, {}).get("check", "")
    out["red_flags"] = " | ".join(ver.get("red_flags", []))
    out["seconds"] = round(seconds, 1)
    out["outdir"] = (outdir.relative_to(REPO) if outdir.is_relative_to(REPO) else outdir).as_posix()
    return out


def _tracker_cols(row: pd.Series) -> dict:
    return {k: row[k] for k in ("panel_name", "name", "owner", "purpose", "tracker_status", "category", "source", "source_id")}


def rank(rows: list[dict]) -> pd.DataFrame:
    df = pd.DataFrame(rows)
    for c in ("clear_passes", "targets_passed"):
        if c not in df.columns:  # nothing screened successfully
            df[c] = float("nan")
    ratio_cols = [c for c in df.columns if c.endswith("_rmse_ratio")]
    df["best_rmse_ratio"] = df[ratio_cols].min(axis=1) if ratio_cols else float("nan")
    order = (df["status"] != "screened").astype(int)
    df = df.assign(_o=order).sort_values(
        ["_o", "clear_passes", "targets_passed", "best_rmse_ratio"],
        ascending=[True, False, False, True],
    ).drop(columns="_o")
    return df.reset_index(drop=True)


def write_ranking_md(df: pd.DataFrame, path: Path, target_keys: list[str]) -> None:
    cols = ["panel_name", "owner", "purpose", "verdict", "clear_passes", "marginal_passes",
            "transform", "years", *[f"{k}_gate" for k in target_keys], "best_rmse_ratio", "red_flags"]
    cols = [c for c in cols if c in df.columns]
    lines = ["# Candidate screening ranking", "",
             f"Generated by `python -m eda.screen_candidates` on {pd.Timestamp.now():%Y-%m-%d}. "
             "Sorted by clear passes, then targets passed, then the best out-of-sample RMSE ratio. "
             "KEEP means not obviously useless; the backtest decides what enters the model.", "",
             "| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    for _, r in df.iterrows():
        cells = []
        for c in cols:
            v = r.get(c)
            if isinstance(v, float):
                v = "" if pd.isna(v) else f"{v:.3f}" if c == "best_rmse_ratio" else f"{v:g}"
            cells.append(str(v) if v is not None else "")
        lines.append("| " + " | ".join(cells) + " |")
    skipped = df[df["status"] != "screened"]
    if len(skipped):
        lines += ["", "## Not screened", ""]
        for _, r in skipped.iterrows():
            lines.append(f"- **{r['panel_name']}** ({r['owner']}): {r['status']}")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


# Worker state: the targets and notes are fetched once in the parent and handed
# to each process, so a candidate costs one screen and nothing else.
_TARGETS: list = []
_NOTES: dict = {}


def _init_worker(targets, notes) -> None:
    global _TARGETS, _NOTES
    _TARGETS, _NOTES = targets, notes


def _work(row: dict, start: str | None, figures: bool, out_root: str) -> dict:
    """Screen one candidate row; never raises, so one bad series cannot end the batch."""
    row = pd.Series(row)
    name = row["panel_name"]
    if row["source"] in ("unavailable", "target"):
        return {**_tracker_cols(row), "status": f"not screened: {row['notes']}"}
    t0 = time.time()
    try:
        var = load_candidate(row, start)
        result = screen.analyze(var, targets=_TARGETS, units=row["units"] or "auto",
                                verbose=False, notes=_NOTES)
        outdir = Path(out_root) / name.lower()
        screen.save(result, outdir, figures=figures)
        return summarise(row, result, outdir, time.time() - t0)
    except Exception as e:
        return {**_tracker_cols(row), "status": f"failed: {e}"}


def _report(r: dict) -> None:
    if r["status"] == "screened":
        print(f"- {r['panel_name']}: {r['verdict']} ({r['clear_passes']} clear, {r['marginal_passes']} marginal) "
              f"as {r['transform']}, {r['years']}y, {r['seconds']}s", flush=True)
    else:
        print(f"- {r['panel_name']}: {r['status']}", flush=True)


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")
    p = argparse.ArgumentParser(prog="python -m eda.screen_candidates", description=__doc__.split("\n\n")[0])
    p.add_argument("--only", default=None, help="comma-separated panel_names to screen")
    p.add_argument("--targets", default=None, help="comma-separated target keys (default: the screener's five)")
    p.add_argument("--start", default=DEFAULT_START, help=f"earliest date to load (default {DEFAULT_START})")
    p.add_argument("--no-figures", action="store_true")
    p.add_argument("--jobs", type=int, default=1,
                   help="worker processes; candidates are independent, so use up to the CPU count")
    p.add_argument("--out", default=None, help="output folder (default reports/eda/<today>_variable_search)")
    args = p.parse_args(argv)

    out_root = Path(args.out) if args.out else OUT
    cands = pd.read_csv(CANDIDATES, dtype=str).fillna("")
    if args.only:
        keep = {s.strip() for s in args.only.split(",")}
        cands = cands[cands["panel_name"].isin(keep)]

    target_keys = args.targets.split(",") if args.targets else None
    print("fetching targets once...", flush=True)
    targets, skipped = screen.load_targets(target_keys)
    for msg in skipped:
        print("  note:", msg)
    keys = [t.key for t in targets]
    notes = screen.load_notes()

    todo = [row.to_dict() for _, row in cands.iterrows()]
    rows: list[dict] = []
    if args.jobs > 1:
        with ProcessPoolExecutor(args.jobs, initializer=_init_worker, initargs=(targets, notes)) as pool:
            results = pool.map(_work, todo, [args.start] * len(todo),
                               [not args.no_figures] * len(todo), [str(out_root)] * len(todo))
            for r in results:
                rows.append(r)
                _report(r)
    else:
        _init_worker(targets, notes)
        for row in todo:
            r = _work(row, args.start, not args.no_figures, str(out_root))
            rows.append(r)
            _report(r)

    df = rank(rows)
    out_root.mkdir(parents=True, exist_ok=True)
    df.to_csv(out_root / "ranking.csv", index=False, encoding="utf-8")
    write_ranking_md(df, out_root / "ranking.md", keys)
    show = ["panel_name", "verdict", "clear_passes", "marginal_passes", "transform", "years", "best_rmse_ratio"]
    print("\n" + df[[c for c in show if c in df.columns]].to_string(index=False))
    print(f"\nwrote {out_root / 'ranking.csv'} and ranking.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
