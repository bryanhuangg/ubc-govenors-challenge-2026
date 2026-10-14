"""Public runner for the exploratory ETR-path evaluation, not an estimator.

Reading the committed notebook replays hash-checked saved evidence. Explicit
--estimate runs the pinned, unchanged team R code in a new reports directory.
"""
from __future__ import annotations

import argparse
import base64
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import runpy
import shutil
import subprocess
import sys
import zlib

REPO = Path(__file__).resolve().parents[4]
IDEA = Path(__file__).resolve().parent
NOTEBOOK = REPO / "notebooks/2026-10-13_tariff_risk_team_aligned_p8.ipynb"
DATA = REPO / "data/raw/etr_tariff_risk_2026-10-13"
TEAM_COMMIT = "5b3e5e1fbb1cd7b8f9426cff7e6ed82ec8a7367f"
TEAM_R_SHA256 = "c9c42c07ccbb5ebad02f6887cd8d9ec6370b2a09c9f6237278416a21cf694cd1"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, value):
    path.write_text(json.dumps(value, indent=2, allow_nan=False), encoding="utf-8")


def materialize_snapshot(notebook=NOTEBOOK, repo=REPO) -> Path:
    """Unpack saved notebook evidence under reports; no downloads or fitting."""
    notebook, repo = Path(notebook).resolve(), Path(repo).resolve()
    snapshot = read_json(notebook)["metadata"]["etr_risk_snapshot"]
    payload = zlib.decompress(base64.b64decode(snapshot["payload"]))
    if hashlib.sha256(payload).hexdigest() != snapshot["sha256"]:
        raise ValueError("Notebook evidence digest does not match")
    folder = repo / "reports/etr_tariff_risk" / ("reading_" + snapshot["sha256"][:16])
    folder.mkdir(parents=True, exist_ok=True)
    for relative, encoded in json.loads(payload).items():
        path = (folder / relative).resolve()
        if not path.is_relative_to(folder.resolve()):
            raise ValueError(f"Evidence path escapes output directory: {relative}")
        raw = base64.b64decode(encoded)
        if path.suffix in (".json", ".py", ".R", ".csv"):
            # Placeholders are presentation/output paths, never model inputs.
            text = raw.decode("utf-8")
            if path.suffix == ".json":
                text = text.replace("@RUN@", str(folder).replace("\\", "\\\\"))
                text = text.replace("@REPO@", str(repo).replace("\\", "\\\\"))
            else:
                text = text.replace("@RUN@", str(folder)).replace("@REPO@", str(repo))
            raw = text.encode("utf-8")
        if path.exists():
            if path.read_bytes() != raw:
                raise ValueError(f"Existing evidence cache differs: {path}")
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(raw)
    return folder


def verify_inputs() -> dict:
    hashes = read_json(DATA / "sha256.json")
    for name, digest in hashes.items():
        if sha(DATA / name) != digest:
            raise ValueError(f"Frozen input changed: {name}")
    snapshot = materialize_snapshot()
    for name, digest in hashes.items():
        if sha(snapshot / "inputs" / name) != digest:
            raise ValueError(f"Notebook and committed input disagree: {name}")
    return {"frozen_input_files": len(hashes), "input_hashes_passed": True,
            "notebook_snapshot": str(snapshot)}


def verify_saved(folder: Path) -> dict:
    """Read raw saved runs independently; do not refit or modify their files."""
    import numpy as np
    import pandas as pd

    folder = folder.resolve()
    design = read_json(folder / "locked_design.json")
    if sha(folder / "source_team/models/bsvars_fit.R") != TEAM_R_SHA256:
        raise ValueError("Saved team R source differs from the pinned version")
    if sha(folder / "source_original/models/bsvars_fit.R") != design["original_R_sha256"]:
        raise ValueError("Saved original model source changed")
    for name, digest in read_json(folder / "input_hashes.json").items():
        if sha(folder / "inputs" / name) != digest:
            raise ValueError(f"Saved input changed: {name}")
    pairs = 0
    for config in design["configs"]:
        base = folder / "results" / config["key"]
        if not (base / "gate.json").exists():
            raise ValueError(f"Incomplete saved configuration: {config['key']}")
        for seed in (1, 2, 3, 4):
            chain = base / f"chain{seed}"
            for scenario in ("reference", "persistent_1pp", "temporary_1pp"):
                path = chain if scenario == "reference" else chain / scenario
                if (path / "original/forecast.csv").read_bytes() != (path / "export/forecast.csv").read_bytes():
                    raise ValueError(f"Original/export mismatch: {path}")
                if (path / "export/export_rng_unchanged.txt").read_text().strip() != "TRUE":
                    raise ValueError(f"Export changed RNG: {path}")
                for name in ("A.f64", "B.f64", "all_retained_posterior.rds", "forecast_end_rng.rds"):
                    if (chain / "export" / name).read_bytes() != (path / "export" / name).read_bytes():
                        raise ValueError(f"Path changed posterior or RNG: {path / name}")
                pairs += 1
        diagnostic = pd.read_csv(base / "mcmc_diagnostics.csv")
        free = diagnostic[~diagnostic.expected_constant]
        fields = ["rhat", "ess_bulk", "ess_tail", "mcse_mean", "mcse_q05", "mcse_median", "mcse_q95"]
        valid = (np.isfinite(free[fields]).all(axis=1) & (free.rhat <= 1.01)
                 & (free.ess_bulk >= 400) & (free.ess_tail >= 400)).all()
        if bool(valid) != read_json(base / "gate.json")["diagnostic_gate_passed"]:
            raise ValueError("Saved MCMC gate does not match diagnostic table")
        for record in read_json(base / "chain_validation.json"):
            if max(record["paired_effect_max_error_over_bound"].values()) > 1:
                raise ValueError("Saved paired numerical validation failed")
    control_pairs = 0
    controls = [folder / "results/team_full_history_p8_seed1"]
    controls += [folder / "results/six_control_p8" / f"chain{s}" for s in (1, 2, 3, 4)]
    for path in controls:
        for name in ("forecast.csv", "irf.csv"):
            if (path / "original" / name).read_bytes() != (path / "export" / name).read_bytes():
                raise ValueError(f"Control original/export mismatch: {path / name}")
            if (path / "team_no_exogenous" / name).exists():
                if (path / "original" / name).read_bytes() != (path / "team_no_exogenous" / name).read_bytes():
                    raise ValueError(f"No-exogenous team compatibility failed: {path / name}")
            control_pairs += 1
    return {"saved_ETR_forecast_pairs_verified": pairs,
            "control_forecast_IRF_export_pairs_verified": control_pairs,
            "posterior_and_RNG_equality_verified": True, "MCMC_gate_recomputed": True}


def prepare(output: Path) -> Path:
    """Freeze inputs and exact Git source bytes into a fresh output folder."""
    verify_inputs()
    snapshot = materialize_snapshot()
    if output.exists():
        raise FileExistsError(f"Choose a fresh output directory: {output}")
    try:
        raw = subprocess.check_output(["git", "show", f"{TEAM_COMMIT}:src/models/bsvars_fit.R"], cwd=REPO)
    except subprocess.CalledProcessError as exc:
        raise RuntimeError(f"Pinned team code is unavailable. Run: git fetch origin {TEAM_COMMIT}") from exc
    if hashlib.sha256(raw).hexdigest() != TEAM_R_SHA256:
        raise ValueError("Pinned team R code hash does not match")
    original = REPO / "src/models/bsvars_fit.R"
    saved = snapshot / "source_original/models/bsvars_fit.R"
    if original.read_bytes().replace(b"\r\n", b"\n") != saved.read_bytes().replace(b"\r\n", b"\n"):
        raise ValueError("Current original model differs from the audited model; stop without replacing it")
    output.mkdir(parents=True)
    shutil.copytree(DATA, output / "inputs")
    shutil.copytree(REPO / "src/models", output / "source_original/models", ignore=shutil.ignore_patterns("__pycache__"))
    (output / "source_team/models").mkdir(parents=True)
    for name in ("bsvars_fit.R", "bsvars.py", "_r.py"):
        content = subprocess.check_output(["git", "show", f"{TEAM_COMMIT}:src/models/{name}"], cwd=REPO)
        (output / "source_team/models" / name).write_bytes(content)
    (output / "code").mkdir()
    for name in ("diagnose.R", "export_team_external.R", "export_original_control.R"):
        shutil.copy2(IDEA / "engine" / name, output / "code" / name)
    (output / "results").mkdir()
    design = read_json(snapshot / "locked_design.json")
    design.update(output_root=str(output), original_R_sha256=sha(original), prior_results_root="embedded notebook evidence")
    write_json(output / "locked_design.json", design)
    shutil.copy2(DATA / "sha256.json", output / "input_hashes.json")
    tracked = subprocess.check_output(["git", "ls-files", "-z"], cwd=REPO).decode().split("\0")
    write_json(output / "original_integrity_reference.json",
               {"original_root": str(REPO), "original_sha256": {p: sha(REPO / p) for p in tracked if p}})
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--check", action="store_true", help="Verify frozen inputs and saved notebook evidence only")
    action.add_argument("--verify-saved", type=Path, help="Verify a full saved raw run without R estimation")
    action.add_argument("--prepare-only", action="store_true", help="Prepare a fresh immutable run without estimating")
    action.add_argument("--estimate", action="store_true", help="Run the locked p8 experiment, stopping on failed gates")
    parser.add_argument("--output", type=Path, help="Fresh output directory; default reports/etr_tariff_risk/<UTC run>")
    args = parser.parse_args()
    if args.check:
        print(json.dumps(verify_inputs(), indent=2)); return
    if args.verify_saved:
        print(json.dumps(verify_saved(args.verify_saved), indent=2)); return
    output = (args.output or REPO / "reports/etr_tariff_risk" /
              datetime.now(timezone.utc).strftime("run_%Y%m%dT%H%M%SZ")).resolve()
    prepare(output)
    if args.prepare_only:
        print(json.dumps({"prepared": str(output), "models_run": False}, indent=2)); return
    os.environ["ETR_RISK_RUN"] = str(output)
    sys.path.insert(0, str(IDEA / "engine"))
    import audit_engine
    version_check = subprocess.run(
        [audit_engine.ENV["RSCRIPT"], "-e",
         'stopifnot(getRversion() >= "4.5", as.character(packageVersion("bsvars")) == "4.0", '
         'as.character(packageVersion("posterior")) == "1.7.0"); sessionInfo()'],
        env=audit_engine.ENV, capture_output=True, text=True)
    (output / "runtime_versions.txt").write_text(version_check.stdout + version_check.stderr, encoding="utf-8")
    if version_check.returncode:
        raise RuntimeError("Recorded R package versions are unavailable; no model fit started. See runtime_versions.txt")
    runpy.run_path(str(IDEA / "engine/run_team_aligned.py"), run_name="__main__")
    state = read_json(output / "execution_status.json")
    if state["status"] != "completed_team_aligned_p8_comparison":
        raise RuntimeError(f"Stopped without adjustment: {state['status']}; see {output}")
    print(json.dumps(verify_saved(output), indent=2))


if __name__ == "__main__":
    main()
