"""Growth that holds unemployment steady (the orange line on the growth slide). Writes ../data/speed_limit.csv.

Okun's law in growth form with working-age population growth (Okun deep dive, ../../okun_deep_dive/okun2.py):

    du4 = a + b * g4 + c * pop4        fitted by OLS, quarterly, 2003 to 2019

du4 is the four-quarter change in the 15+ unemployment rate, g4 four-quarter real GDP growth (log points) and pop4
four-quarter growth of the LFS 15+ population. Unemployment is steady when du4 = 0, so the growth needed is

    breakeven = -(a + c * pop4) / b

okun2.py prints the same fit with Newey-West (HAC) standard errors: a 0.09, b -0.372, c 0.41, R2 0.82, so about 4.1%
in 2024 Q2 and 1.0% in 2026 Q2.

Inputs (committed): ../../okun_deep_dive/okun_panel.csv (real GDP and quarterly unemployment, written by okun.py)
and the LFS 15+ population in ../../productivity_eda/data/raw (refresh with productivity_eda/fetch_data.py).
Run: python prep/build_speed_limit.py
"""
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parents[1]
OUT = HERE.parent / "data"

D = pd.read_csv(RESEARCH / "okun_deep_dive" / "okun_panel.csv", index_col=0, parse_dates=True)
pop = pd.read_csv(RESEARCH / "productivity_eda" / "data" / "raw" / "statcan_14100287__15plus_population.csv",
                  parse_dates=["ref_period"]).set_index("ref_period")["value"].resample("QS").mean()

g4 = (np.log(D.gdp) * 100).diff(4)
du4 = D.ur_15p.diff(4)
pg4 = (np.log(pop) * 100).diff(4)
ok = pd.concat([g4.rename("g"), du4.rename("du"), pg4.rename("pg")], axis=1)
tr = ok.loc["2003":"2019"].dropna()
X = np.column_stack([np.ones(len(tr)), tr.g, tr.pg])
a, b, c = np.linalg.lstsq(X, tr.du, rcond=None)[0]

sl = pd.DataFrame({"gdp_growth": ok.g, "breakeven": -(a + c * ok.pg) / b, "pop_growth": ok.pg}).loc["2015":].dropna()
sl.index.name = "date"
sl.round(3).to_csv(OUT / "speed_limit.csv")
print("growth form: const %.3f g %.3f pop %.3f" % (a, b, c))
print(sl.loc["2024":].round(2))
