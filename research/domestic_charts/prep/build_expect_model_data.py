"""CSVs behind the expectations-model graphs (expect_residual, expect_pivot), from the Beaudry-Carter-Lahiri model run.

Reads ../../expectations_model/out/residuals.json and model.json (run that folder's scripts first, see its README)
and writes ../data/expect_residuals.csv and ../data/expect_pivot_policy.csv.

expect_residuals.csv: BOS firms' 2-year expected inflation (implied mean of the answer bins), the value predicted by
    the CPI-trim specification (lagged CPI-trim and lagged V/U, OLS 2001 Q2 on), and the residuals of three
    specifications: CPI-trim, headline CPI, and CPI-trim fitted on data to 2019 only.
expect_pivot_policy.csv: the model's optimal policy stance by past overheating x (value function iteration, paper
    calibration).
Run: python prep/build_expect_model_data.py
"""
import json
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
MODEL_OUT = HERE.parents[1] / "expectations_model" / "out"
OUT = HERE.parent / "data"

r = json.loads((MODEL_OUT / "residuals.json").read_text())["specs"]
trim, cpi, pre = r["ca_bos_trim"], r["ca_bos_cpi"], r["ca_bos_pre2020"]
assert trim["dates"] == cpi["dates"] == pre["dates"]
res = pd.DataFrame({"date": trim["dates"], "expected": trim["actual"], "predicted": trim["fitted"],
                    "resid_trim": trim["resid"], "resid_cpi": cpi["resid"], "resid_pre2020": pre["resid"]})
res.to_csv(OUT / "expect_residuals.csv", index=False, float_format="%.3f")

b = json.loads((MODEL_OUT / "model.json").read_text())["baseline"]
pd.DataFrame({"x": b["x"], "stance": b["ph"]}).to_csv(OUT / "expect_pivot_policy.csv", index=False, float_format="%.4f")
print(res.tail(3)); print("pivot rows", len(b["x"]))
