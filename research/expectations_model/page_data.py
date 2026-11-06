"""Compact the model and regression outputs into out/page_data.json for the explainer page."""
import json
from pathlib import Path
O = Path(__file__).parent / "out"
m = json.load(open(O / "model.json")); r = json.load(open(O / "residuals.json"))
r3 = lambda v: [round(float(a), 3) for a in v]
step = 4  # thin the policy grids (561 points -> 141)
pd_ = {
  "cal": m["calibration"],
  "policy": {"x": r3(m["baseline"]["x"][::step]), "base": r3(m["baseline"]["ph"][::step]), "myopic": r3(m["baseline"]["myopic_ph"][::step]),
             "threshold": m["baseline"]["threshold"], "myopic_threshold": m["baseline"]["myopic_threshold"],
             "k": {k: {"ph": r3(v["ph"][::step]), "thr": v["threshold"]} for k, v in m["sens_k"].items()},
             "mu": {k: {"ph": r3(v["ph"][::step]), "thr": v["threshold"]} for k, v in m["sens_mu"].items()}},
  "scen": {n: [{k: round(float(x), 3) for k, x in row.items()} for row in m["scenarios"][n]] for n in ["optimal", "too_late", "too_gradual"]},
  "scen_loss": m["scenarios"]["cum_loss"], "pivot_t": m["scenarios"]["pivot_t"],
  "mtest": {"coef": m["model_test"]["coef"], "phbar": m["model_test"]["phbar"],
            "tail": [{k: round(float(x), 3) for k, x in row.items() if k in ("t", "x_prev", "ph", "exp_pi", "resid", "shock", "pi", "N")} for row in m["model_test"]["tail"]]},
  "canada_now": m["canada_now"],
  "specs": {k: {kk: v[kk] for kk in ["name", "y", "xs", "start", "end", "fit_end", "n", "params", "se", "r2", "resid_sd", "dates", "actual", "fitted", "resid"]}
            for k, v in r["specs"].items()},
}
json.dump(pd_, open(O / "page_data.json", "w"), separators=(",", ":"))
print((O / "page_data.json").stat().st_size, "bytes")
