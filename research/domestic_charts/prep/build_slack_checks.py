"""Slack checks for the slack appendix graph (writes ../data/slack_checks.csv).

The numbers are the Okun deep dive's output at 2026 Q3, copied from ../../okun_deep_dive/results_part5.txt (printed by
okun5.py, October 31, 2026, after the October MPR). Rerun okun5.py when a new quarter or vintage arrives, then update
the rows below. lo/hi are 68% intervals where the deep dive gives one. Rows plot bottom to top.
Run: python prep/build_slack_checks.py
"""
from pathlib import Path

import pandas as pd

OUT = Path(__file__).resolve().parents[1] / "data"
checks = pd.DataFrame([
    ("Firms short of capacity (Q3)", "check", 0.47, None, None, "results_part5.txt 'cap 2026-07'"),
    ("Firms reporting labour shortages (Q3)", "check", -0.67, None, None, "results_part5.txt 'lsh 2026-07'"),
    ("Okun, drifting u* (Q3)", "check", -0.37, -1.0, 0.26,
     "results_part5.txt drifting u* 2026-07 (u* drift 0.13 pt/yr)"),
    ("Okun, real-time gaps (Q3)", "check", -0.65, -1.03, -0.27, "results_part5.txt real-time 2026-07, 68% PI"),
    ("Bank of Canada, staff estimate (Q2)", "bank", -0.9, None, None, "Valet INDINF_OUTGAPMPR_Q, 2026Q2 (Oct 31 vintage)"),
], columns=["label", "kind", "gap", "lo", "hi", "from"])
checks.to_csv(OUT / "slack_checks.csv", index=False)
print(checks)
