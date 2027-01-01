"""Reproducible current-code benchmark for MFO-BOA-PDE-Solver.

This benchmark exercises the code currently in this repository. It is NOT a
reproduction of the thesis-reported results: the recorded mean RMSE values
(~0.58-0.61) are far from the thesis table, and that gap is reported honestly
rather than hidden. Running this script regenerates results/raw_runs.csv and
results/summary.json from configs/current_code_benchmark.json.

Usage:
    python reproduce.py [--config configs/current_code_benchmark.json]
"""

from __future__ import annotations

import argparse
import csv
import json
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "src"
if SRC.is_dir() and str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from mfo_boa_pde.experiment import run_one  # noqa: E402

CAVEAT = (
    "Current-code benchmark only; not a reproduction of the "
    "thesis-reported results."
)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--config",
        default=str(ROOT / "configs" / "current_code_benchmark.json"),
        help="Path to the benchmark configuration JSON.",
    )
    args = parser.parse_args()

    config = json.loads(Path(args.config).read_text(encoding="utf-8"))
    rows: list[dict] = []
    for algorithm in config["algorithms"]:
        for run in range(config["runs"]):
            row = run_one(
                config["problem"],
                algorithm,
                run,
                nx=config["nx"],
                nt=config["nt"],
                n_pop=config["n_pop"],
                max_evals=config["max_evals"],
                alg_kw=config.get("algorithm_kwargs", {}).get(algorithm, {}),
            )
            rows.append(row)
            print(algorithm, run, row["rmse"])

    results_dir = ROOT / "results"
    results_dir.mkdir(exist_ok=True)
    raw_path = results_dir / "raw_runs.csv"
    with raw_path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

    summary = {
        "benchmark": "current_code",
        "caveat": CAVEAT,
        "config": config,
        "mean_rmse": {
            algorithm: statistics.fmean(
                row["rmse"] for row in rows if row["algorithm"] == algorithm
            )
            for algorithm in config["algorithms"]
        },
    }
    (results_dir / "summary.json").write_text(
        json.dumps(summary, indent=2) + "\n", encoding="utf-8"
    )
    print(CAVEAT)
    print(json.dumps(summary["mean_rmse"], indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
