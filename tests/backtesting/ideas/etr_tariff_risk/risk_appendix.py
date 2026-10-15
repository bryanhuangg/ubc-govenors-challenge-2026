"""Read the frozen export-risk slides and ETR appendix evidence."""
from pathlib import Path
import argparse
import importlib.util
import json

REPO = Path(__file__).resolve().parents[4]
NOTEBOOK = REPO / 'notebooks/2026-10-15_export_risk_and_ETR_appendix.ipynb'
_spec = importlib.util.spec_from_file_location(
    'risk_appendix_report', Path(__file__).parent / 'engine/risk_appendix_report.py')
_report = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_report)


def read(notebook=NOTEBOOK, output=None):
    """Check and unpack summary evidence without downloads or estimation."""
    return _report.read(notebook, output or REPO / 'reports/risk_appendix')


def plot_forecast(saved, variable='CPI_TOTAL', duration=8, intervals=False, display_end=None):
    return _report.plot_forecast(saved, variable, duration, intervals, display_end)


def plot_effects(saved, duration=8, amount=None, growth=False):
    return _report.plot_effects(saved, duration, amount, growth)


def plot_etr(saved, stationary=False):
    return _report.plot_etr(saved, stationary)


def plot_sensitivity(saved, variable):
    return _report.plot_sensitivity(saved, variable)


def plot_appendix(saved):
    """Plot the six panels on the single presentation appendix page."""
    return _report.plot_appendix(saved)


def slide_packet(saved):
    """Return the literal native-chart data shared by notebook and PowerPoint."""
    return _report.slide_packet(saved)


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
