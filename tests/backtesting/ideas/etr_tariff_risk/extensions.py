"""Public facade for saved ETR innovations and US-export-growth experiments.

This is an evaluation/analysis layer. Estimation always calls the unchanged
team R script. Notebook replay never downloads data or estimates a model.
"""
from __future__ import annotations

import argparse
import base64
from datetime import datetime, timezone
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import zlib

REPO = Path(__file__).resolve().parents[4]
IDEA = Path(__file__).resolve().parent
DATA = REPO / "data/raw/etr_extensions_2026-10-13"
COMMON = REPO / "data/raw/etr_tariff_risk_2026-10-13"
NOTEBOOK = REPO / "notebooks/2026-10-13_ETR_innovation_responses.ipynb"
TEAM_COMMIT = "5b3e5e1fbb1cd7b8f9426cff7e6ed82ec8a7367f"
TEAM_SHA = "c9c42c07ccbb5ebad02f6887cd8d9ec6370b2a09c9f6237278416a21cf694cd1"
ORIGINAL_LF_SHA = "ed4fb62da4f7a1b286411932538fde4fb644b7d05906c24291713ded39bbe7cc"


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def write_json(path, value):
    Path(path).write_text(json.dumps(value, indent=2, allow_nan=False), encoding="utf-8")


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def materialize_snapshot(notebook=NOTEBOOK):
    """Materialize hash-checked CSV/JSON/reference evidence, never posterior draws."""
    snapshot = read_json(notebook)["metadata"]["etr_extensions_snapshot"]
    payload = zlib.decompress(base64.b64decode(snapshot["payload"]))
    if hashlib.sha256(payload).hexdigest() != snapshot["sha256"]:
        raise ValueError("Saved notebook evidence digest differs")
    output = REPO / "reports/etr_extensions" / ("reading_" + snapshot["sha256"][:16])
    output.mkdir(parents=True, exist_ok=True)
    for relative, encoded in json.loads(payload).items():
        path = (output / relative).resolve()
        if not path.is_relative_to(output.resolve()):
            raise ValueError("Evidence path escapes the report directory")
        data = base64.b64decode(encoded)
        if path.exists():
            if path.read_bytes() != data:
                raise ValueError(f"Existing evidence differs: {path}")
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
    return output


def check_inputs():
    """Verify the exact frozen source files and cross-check the model panels."""
    import numpy as np
    import pandas as pd

    count = 0
    for folder in (COMMON, DATA):
        for name, digest in read_json(folder / "sha256.json").items():
            if sha(folder / name) != digest:
                raise ValueError(f"Frozen input changed: {folder / name}")
            count += 1
    six = pd.read_csv(COMMON / "matched_six_panel.csv", float_precision="round_trip")
    for name in ("panel_etr_aggregate.csv", "panel_etr_weighted.csv", "panel_exports.csv"):
        panel = pd.read_csv(DATA / name, float_precision="round_trip")
        if len(panel) != 46 or not np.array_equal(panel[six.columns].to_numpy(), six.to_numpy()):
            raise ValueError(f"Common macro panel changed: {name}")
        if not np.isfinite(panel.to_numpy()).all():
            raise ValueError(f"Nonfinite model input: {name}")
    return {"frozen_files_verified": count, "same_46_quarter_macro_panel": True,
            "no_downloads": True, "no_estimation": True}


def load_module(path, name):
    loader = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(loader)
    sys.modules[name] = module
    loader.loader.exec_module(module)
    return module


def rscript():
    """Direct reuse of the team's existing RSCRIPT/PATH lookup."""
    return load_module(REPO / "src/models/_r.py", "extension_team_r_lookup").rscript_path()


def prepare(experiment, output):
    """Prepare a fresh, frozen run. No R execution or source downloads."""
    check_inputs()
    output = Path(output).resolve()
    if output.exists():
        raise FileExistsError(f"Choose a new output directory: {output}")
    original = REPO / "src/models/bsvars_fit.R"
    if hashlib.sha256(original.read_bytes().replace(b"\r\n", b"\n")).hexdigest() != ORIGINAL_LF_SHA:
        raise ValueError("Original team estimator differs from the audited version")
    try:
        pinned = subprocess.check_output(["git", "show", f"{TEAM_COMMIT}:src/models/bsvars_fit.R"], cwd=REPO)
    except subprocess.CalledProcessError as exc:
        raise RuntimeError(f"Pinned source unavailable. Fetch explicitly: git fetch origin {TEAM_COMMIT}") from exc
    if hashlib.sha256(pinned).hexdigest() != TEAM_SHA:
        raise ValueError("Pinned external-path team R differs")
    output.mkdir(parents=True)
    for name in ("inputs", "code", "results"):
        (output / name).mkdir()
    for folder in (COMMON, DATA):
        for path in folder.iterdir():
            if path.is_file() and path.name not in ("README.md", "sha256.json", ".gitattributes"):
                destination = output / "inputs" / path.name
                if destination.exists() and destination.read_bytes() != path.read_bytes():
                    raise ValueError(f"Frozen input names collide: {path.name}")
                shutil.copy2(path, destination)
    shutil.copytree(REPO / "src/models", output / "workspace/src/models", ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copytree(REPO / "src/models", output / "source_original/models", ignore=shutil.ignore_patterns("__pycache__"))
    (output / "source_team/models").mkdir(parents=True)
    (output / "source_team/models/bsvars_fit.R").write_bytes(pinned)
    for name in ("innovation_engine.py", "export_growth_engine.py", "export_innovations.R",
                 "diagnose_innovations.R", "export_team_external.R", "diagnose.R"):
        shutil.copy2(IDEA / "engine" / name, output / "code" / name)
    # The recorded analysis calls this exporter name. Its content is unchanged.
    shutil.copy2(IDEA / "engine/export_innovations.R", output / "code/export_original.R")
    hashes = {p.name: sha(p) for p in (output / "inputs").iterdir()}
    write_json(output / "input_hashes.json", hashes)
    tracked = subprocess.check_output(["git", "ls-files", "-z"], cwd=REPO).decode().split("\0")
    before = {"original_root": str(REPO), "original_sha256": {p: sha(REPO / p) for p in tracked if p},
              "inputs_sha256": hashes}
    write_json(output / "before.json", before)
    write_json(output / "original_integrity_reference.json", before)
    design = {"experiment": experiment, "sample": ["2015Q1", "2026Q2", 46],
              "seeds": [1, 2, 3, 4], "burn": 1000, "retained": 5000,
              "team_commit": TEAM_COMMIT, "team_R_sha256": TEAM_SHA,
              "original_R_sha256": sha(original), "standardize": True, "shrink": 1,
              "hyper_s_AA": 10, "dummies": [], "forecast_quarters": [str(q) for q in __import__('pandas').period_range('2026Q3', periods=10, freq='Q')],
              "no_data_refresh": True, "retain_unstable_draws": True,
              "gate": {"Rhat": 1.01, "bulk_ESS": 400, "tail_ESS": 400, "finite_MCSE": True}}
    if experiment == "exports":
        design["configs"] = [{"key": "exports_p8", "measurement": "exports", "external_name": "US_EXPORT_GROWTH",
            "lags": 8, "endog_order": ["BCPI_GROWTH", "USDCAD", "GDP_GROWTH", "UNEMP", "CPI_TOTAL", "POLICY_RATE"],
            "stationary_flags": "1,0,1,1,1,0,1", "exogenous_flags": "0,0,0,0,0,0,1"}]
    else:
        design.update(primary_lags=2, lag_checks=[1, 4], prior_check="p2 main stationary=False versus True on identical level data",
                      fixed_retry_rule="Only when explicitly enabled: at most one 5000-burn/20000-retained follow-up per failed configuration.")
    write_json(output / "locked_design.json", design)
    return output


def configure_r():
    path = str(rscript())
    os.environ["RSCRIPT"] = path
    expression = 'cat(as.character(getRversion()),as.character(packageVersion("bsvars")),as.character(packageVersion("posterior")),sep="\\n")'
    proc = subprocess.run([path, "-e", expression], capture_output=True, text=True)
    if proc.returncode:
        raise RuntimeError("R dependencies unavailable. See project README and this evaluation's README.\n" + proc.stderr)
    if proc.stdout.strip().splitlines() != ["4.5.2", "4.0", "1.7.0"]:
        raise RuntimeError("Exact replay requires recorded R 4.5.2, bsvars 4.0, posterior 1.7.0. No packages were changed.")
    return path


def original_baseline(output, engine):
    """Run original full-history p8/seed1 before the separate extension."""
    folder = output / "results/team_full_history_p8_seed1"
    args = [output / "inputs/team_full_history_panel.csv", folder / "original",
            8, 5000, 1000, 10, 16, 1, "1,0,1,1,1,0", 1, 1, 10, "none"]
    engine.invoke(engine.ORIGINAL, args, folder / "original")
    previous = engine.ENV["TEAM_SBVAR_R"]
    engine.ENV["TEAM_SBVAR_R"] = str(engine.ORIGINAL)
    try:
        engine.invoke(output / "code/export_original.R", [args[0], folder / "export", *args[2:]], folder / "export")
    finally:
        engine.ENV["TEAM_SBVAR_R"] = previous
    for name in ("forecast.csv", "irf.csv"):
        if (folder / "original" / name).read_bytes() != (folder / "export" / name).read_bytes():
            raise ValueError("Original baseline and exporter disagree")
    write_json(folder / "validation.json", {"quarters": 121, "lags": 8, "seed": 1,
        "start": "1996Q2", "end": "2026Q2", "original_export_byte_identical": True})


def estimate(experiment, output, measurement="both", fixed_budget_followup=False):
    """Run unchanged team R in a new directory. Never overwrite saved evidence."""
    import pandas as pd

    configure_r()
    output = prepare(experiment, output)
    env_key = "ETR_RISK_RUN" if experiment == "exports" else "ETR_EXTENSION_RUN"
    os.environ[env_key] = str(output)
    engine = load_module(output / "code" / ("export_growth_engine.py" if experiment == "exports" else "innovation_engine.py"), "extension_analysis_engine")
    if experiment == "innovations":
        shutil.copy2(output / "code/diagnose_innovations.R", output / "code/diagnose.R")
    status = {"status": "running", "completed": [], "started_utc": datetime.now(timezone.utc).isoformat(),
              "fixed_budget_followup_enabled": fixed_budget_followup}
    write_json(output / "execution_status.json", status)
    try:
        original_baseline(output, engine)
        status["original_full_history_baseline_passed"] = True
        if experiment == "exports":
            if shutil.disk_usage(output).free < 1800 * 1024**2:
                raise RuntimeError("Insufficient space for the complete four-chain three-path export experiment")
            os.environ["ETR_EXTENSION_RUN"] = str(output)
            controls = load_module(output / "code/innovation_engine.py", "extension_control_engine")
            control_panel = pd.read_csv(output / "inputs/matched_six_panel.csv", float_precision="round_trip")
            control = controls.run_configuration(control_panel, "six_control_p8", controls.SIX, 8, False)
            status["completed"].append(control)
            if not control["diagnostic_gate_passed"]:
                raise RuntimeError("Same-sample p8 control gate failed. No settings were adjusted.")
            result = engine.run_configuration(read_json(output / "locked_design.json")["configs"][0])
            status["completed"].append(result)
            if not result["diagnostic_gate_passed"]:
                raise RuntimeError("Export MCMC gate failed. No budget, prior or threshold was adjusted.")
        else:
            six = pd.read_csv(output / "inputs/matched_six_panel.csv", float_precision="round_trip")
            queue = [(f"six_control_p{p}", six, engine.SIX, p, False) for p in (1, 2, 4)]
            measures = ["aggregate", "weighted"] if measurement == "both" else [measurement]
            for measure in measures:
                panel = pd.read_csv(output / "inputs" / f"panel_etr_{measure}.csv", float_precision="round_trip")
                queue += [(f"{measure}_main_p2", panel, engine.ORDERS["main"], 2, False),
                          (f"{measure}_main_p2_stationary", panel, engine.ORDERS["main"], 2, True)]
                queue += [(f"{measure}_{order}_p{p}", panel, names, p, False)
                          for order, names in engine.ORDERS.items() for p in (1, 2, 4) if not (order == "main" and p == 2)]
            for key, panel, names, p, stationary in queue:
                if shutil.disk_usage(output).free < 800 * 1024**2:
                    raise RuntimeError("Storage preflight failed. No results were removed.")
                engine.S_DRAWS, engine.BURN = 5000, 1000
                result = engine.run_configuration(panel, key, names, p, stationary)
                status["completed"].append(result)
                write_json(output / "execution_status.json", status)
                if not result["diagnostic_gate_passed"] and fixed_budget_followup and not key.startswith("six_control_"):
                    if shutil.disk_usage(output).free < 2300 * 1024**2:
                        raise RuntimeError("Fixed-retry storage preflight failed. No results were removed.")
                    engine.S_DRAWS, engine.BURN = 20000, 5000
                    result = engine.run_configuration(panel, key + "_fixed_retry", names, p, stationary)
                    if (output / "results" / key / "panel.csv").read_bytes() != (output / "results" / (key + "_fixed_retry") / "panel.csv").read_bytes():
                        raise ValueError("Fixed follow-up input differs")
                    status["completed"].append(result)
                    write_json(output / "execution_status.json", status)
                if not result["diagnostic_gate_passed"]:
                    raise RuntimeError("MCMC gate failed. No further setting adjustment permitted.")
        status["status"] = "completed"
    except Exception as exc:
        status.update(status="stopped_without_setting_adjustment", error=str(exc))
        raise
    finally:
        status["finished_utc"] = datetime.now(timezone.utc).isoformat()
        status["integrity_after"] = engine.integrity() if experiment == "exports" else engine.check_integrity()
        write_json(output / "execution_status.json", status)
    return output


def verify_saved(folder):
    """Recheck saved diagnostic gates and original/export bytes without fitting."""
    import numpy as np
    import pandas as pd

    folder = Path(folder).resolve()
    gates = list(folder.rglob("gate.json"))
    if not gates:
        raise ValueError("No saved model gates found")
    file_pairs = 0
    for gate in gates:
        model = gate.parent
        diagnostic = pd.read_csv(model / "mcmc_diagnostics.csv")
        free = diagnostic[~diagnostic.expected_constant]
        finite = np.isfinite(free[["rhat", "ess_bulk", "ess_tail", "mcse_mean", "mcse_q05", "mcse_median", "mcse_q95"]]).all(axis=1)
        passed = bool((finite & (free.rhat <= 1.01) & (free.ess_bulk >= 400) & (free.ess_tail >= 400)).all())
        if passed != read_json(gate)["diagnostic_gate_passed"]:
            raise ValueError(f"Gate/table mismatch: {gate}")
        for original in model.glob("chain*/**/original/forecast.csv"):
            exported = original.parent.parent / "export"
            if original.read_bytes() != (exported / "forecast.csv").read_bytes():
                raise ValueError(f"Original/export forecast differs: {original}")
            file_pairs += 1
            if (original.parent / "irf.csv").exists():
                if (original.parent / "irf.csv").read_bytes() != (exported / "irf.csv").read_bytes():
                    raise ValueError("Original/export IRF differs")
                file_pairs += 1
            if (exported / "export_rng_unchanged.txt").read_text(encoding="utf-8").strip() != "TRUE":
                raise ValueError("Exporter changed RNG")
            if (exported / "forecast_end_rng.rds").exists():
                chain_root = model / original.relative_to(model).parts[0]
                for name in ("A.f64", "B.f64", "all_retained_posterior.rds", "forecast_end_rng.rds"):
                    if (exported / name).read_bytes() != (chain_root / "export" / name).read_bytes():
                        raise ValueError(f"Path changed the posterior or RNG: {exported / name}")
    return {"attempts_checked": len(gates), "byte_identical_output_pairs": file_pairs,
            "saved_MCMC_gates_recomputed": True, "no_estimation": True}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--check", action="store_true")
    action.add_argument("--prepare-only", action="store_true")
    action.add_argument("--estimate", action="store_true")
    action.add_argument("--verify-saved", type=Path)
    parser.add_argument("--experiment", choices=("innovations", "exports"), default="innovations")
    parser.add_argument("--measurement", choices=("aggregate", "weighted", "both"), default="both")
    parser.add_argument("--fixed-budget-followup", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.check:
        result = check_inputs(); result["reading_cache"] = str(materialize_snapshot()); print(json.dumps(result, indent=2)); return
    if args.verify_saved:
        print(json.dumps(verify_saved(args.verify_saved), indent=2)); return
    output = args.output or REPO / "reports/etr_extensions" / (args.experiment + "_" + datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ"))
    result = estimate(args.experiment, output, args.measurement, args.fixed_budget_followup) if args.estimate else prepare(args.experiment, output)
    print(result)


if __name__ == "__main__":
    main()
