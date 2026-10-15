"""Public reading entry point for the saved US-export-level CPI comparison."""
from pathlib import Path
import argparse
import importlib.util
import json

REPO = Path(__file__).resolve().parents[4]
NOTEBOOK = REPO / 'notebooks/2026-10-14_US_export_levels_CPI.ipynb'
_spec = importlib.util.spec_from_file_location('export_level_report', Path(__file__).parent/'engine/export_level_report.py')
_report = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_report)


def read(notebook=NOTEBOOK, output=None):
    """Validate and materialize embedded summary evidence without raw draws or R."""
    return _report.read(notebook, output or REPO/'reports/export_levels')


def plot_cpi(saved, duration=8):
    """Plot absolute headline CPI forecasts on common axes."""
    return _report.plot_cpi(saved, duration)


def plot_cpi_comparison(saved, duration=8):
    """Overlay baseline, -5% and -10% medians with a shaded forecast period."""
    return _report.plot_cpi_comparison(saved, duration)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--read', action='store_true', required=True)
    parser.add_argument('--notebook', type=Path, default=NOTEBOOK)
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    saved, checks = read(args.notebook, args.output)
    print(json.dumps(dict(saved=str(saved), **checks), indent=2))


if __name__ == '__main__':
    main()
