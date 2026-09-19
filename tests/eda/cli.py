"""Command line: ``python -m eda ...``."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd

from .engine.analyze import _say, analyze
from .engine.config import REPO
from .engine.report import save
from .engine.variable import from_csv, from_statcan, from_valet, load_shortlist


def _print_verdict(result: dict) -> None:
    ver = result["verdict"]
    cov = result["coverage"]
    line = "─" * 72
    print(f"\n{line}")
    print(f"  {result['variable']['name']}")
    print(line)
    print(f"  {ver['recommendation']}")
    print(f"  Enter as      : {ver['recommended_transform']} ({ver['recommended_transform_label']})")
    print(f"                  {ver['transform_reason']}")
    print(f"  Read as       : {result['transform_choice']['read_as']}")
    print(f"  Integration   : {ver['integration_order']}")
    print(f"  Seasonality   : {ver['seasonality']}")
    print(f"  History       : {cov['years_of_history']}y, {cov['n_obs']} obs, {ver['frequency']}")
    if ver["strengths"]:
        print("  Strengths     :")
        for x in ver["strengths"]:
            print(f"      + {x}")
    if ver["red_flags"]:
        print("  Red flags     :")
        for x in ver["red_flags"]:
            print(f"      ! {x}")
    print(line)


def build_parser():
    p = argparse.ArgumentParser(
        prog="python -m eda",
        description="Exploratory data analysis for one candidate macro variable.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""examples:
  python -m eda valet FXUSDCAD --start 2000-01-01
  python -m eda statcan v65201210 --targets cpi,rate
  python -m eda csv data/raw/x.csv --column starts --date-col REF_DATE
  python -m eda valet CPI_TRIM --shortlist shortlist.json
""",
    )
    sub = p.add_subparsers(dest="kind", required=False)

    v = sub.add_parser("valet", help="a Bank of Canada Valet series")
    v.add_argument("series_id")

    sc = sub.add_parser("statcan", help="a Statistics Canada vector, e.g. v65201210")
    sc.add_argument("vector")

    c = sub.add_parser("csv", help="a column of a local CSV")
    c.add_argument("path")
    c.add_argument("--column", required=True)
    c.add_argument("--date-col", default=None)

    for s in (v, sc, c):
        s.add_argument("--name", default=None, help="override the display name")
        s.add_argument("--start", default=None, help="earliest date to load (YYYY-MM-DD)")
        s.add_argument("--end", default=None, help="latest date to load (Valet only)")
        s.add_argument("--targets", default=None,
                       help="comma-separated target keys, or 'all' (default: cpi,cpi_trim,gdp_m,unemp,rate)")
        s.add_argument("--horizons", default="1,3,6,12",
                       help="forecast horizons in periods for the predictive regressions")
        s.add_argument("--max-lag", type=int, default=12,
                       help="maximum lead/lag for the cross-correlogram")
        s.add_argument("--units", choices=["auto", "percent", "index", "level", "price"],
                       default="auto",
                       help="override how the series is read: 'percent' if it is already "
                            "a rate (so it is differenced, not grown), 'index'/'level'/"
                            "'price' if it is a level (default: inferred from the data)")
        s.add_argument("--shortlist", default=None,
                       help="wide CSV or JSON spec list of variables already selected")
        s.add_argument("--out", default=None,
                       help="output directory (default: reports/eda/<slug>)")
        s.add_argument("--no-figures", action="store_true", help="skip chart generation")
        s.add_argument("--quiet", action="store_true", help="suppress progress output")

    p.add_argument("--list-targets", action="store_true", help="list available targets and exit")
    return p


def main(argv: list[str] | None = None) -> int:
    from helpers import targets as tg

    # Box-drawing and Greek characters in the verdict crash a cp1252 console (Windows
    # default); degrade them to "?" instead of failing after the report was written.
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")

    parser = build_parser()
    args = parser.parse_args(argv)

    if getattr(args, "list_targets", False):
        have_key = tg.fred_key() is not None
        print(f"{'key':<12} {'source':<40} label")
        for k, t in tg.TARGETS.items():
            mark = "" if (not t.needs_fred or have_key) else "  [needs FRED_API_KEY, unset]"
            print(f"{k:<12} {t.source:<40} {t.label}{mark}")
        print(f"\ndefault: {','.join(tg.DEFAULT_TARGETS)}")
        if not have_key:
            print("FRED_API_KEY is not set; FRED targets will be skipped. "
                  "Get a free key at https://fredaccount.stlouisfed.org/apikeys")
        return 0

    if not args.kind:
        parser.print_help()
        return 1

    verbose = not args.quiet
    _say(verbose, f"Loading {args.kind}...")
    if args.kind == "valet":
        var = from_valet(args.series_id, start=args.start, end=args.end, name=args.name)
    elif args.kind == "statcan":
        var = from_statcan(args.vector, start=args.start, name=args.name)
    else:
        var = from_csv(args.path, args.column, args.date_col, name=args.name)
        if args.start:
            var.series = var.series.loc[pd.Timestamp(args.start):]

    shortlist = None
    if args.shortlist:
        _say(verbose, f"Loading shortlist from {args.shortlist}...")
        shortlist = load_shortlist(args.shortlist)

    target_keys = [t.strip() for t in args.targets.split(",")] if args.targets else None
    horizons = [int(h) for h in args.horizons.split(",") if h.strip()]

    _say(verbose, f"Analysing {var.name} ({len(var.series)} observations)...")
    result = analyze(var, target_keys=target_keys, max_lag=args.max_lag,
                     horizons=horizons, shortlist=shortlist, units=args.units,
                     verbose=verbose)

    outdir = Path(args.out) if args.out else REPO / "reports" / "eda" / var.slug
    paths = save(result, outdir, figures=not args.no_figures)

    _print_verdict(result)
    print(f"\n  report  : {paths['report']}")
    print(f"  summary : {paths['summary']}")
    if paths["figures"]:
        print(f"  figures : {len(paths['figures'])} charts in {paths['outdir'] / 'figures'}")
    return 0
