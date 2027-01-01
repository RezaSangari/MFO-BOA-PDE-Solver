#!/usr/bin/env python3
"""Current-code Burgers benchmark (not thesis Table 3-2 reproduction).

Usage: python reproduce.py --config configs/current_code_benchmark.json
Writes results/raw_runs.csv and results/summary.json; checks expected.json
when present (relative tolerance from config).
"""
import argparse, csv, json, os, statistics, sys, time
os.environ.setdefault("MPLBACKEND", "Agg")
os.environ.setdefault("NB_MODE", "DEMO")
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "src"))
from mfo_boa_pde.experiment import run_one

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--config", default="configs/current_code_benchmark.json")
    ap.add_argument("--out-dir", default="results"); args = ap.parse_args()
    cfg = json.load(open(args.config)); os.makedirs(args.out_dir, exist_ok=True)
    rows = []
    for alg in cfg["algorithms"]:
        for run in range(cfg["n_runs"]):
            t0 = time.perf_counter()
            rec, _, _ = run_one(cfg["problem"], alg, run, cfg["nx"], cfg["nt"],
                                cfg["n_pop"], cfg["max_evals"], {})
            rec["runtime_s"] = time.perf_counter() - t0; rows.append(rec)
            print(alg, run, rec["seed"], f"RMSE={rec['RMSE']:.6g}")
    fields = ["problem","algorithm","run","seed","RMSE","MaxAE","n_evals","n_coeffs","best_F","runtime_s"]
    with open(os.path.join(args.out_dir, "raw_runs.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields); w.writeheader()
        for r in rows: w.writerow({k: r[k] for k in fields})
    summary = {}
    for alg in cfg["algorithms"]:
        vals = [r["RMSE"] for r in rows if r["algorithm"] == alg]
        summary[alg] = {"mean_RMSE": statistics.fmean(vals),
                        "sd_RMSE": statistics.pstdev(vals), "n": len(vals)}
    json.dump({"config": cfg, "summary": summary,
               "claim": "current-code benchmark; not thesis Table 3-2 reproduction"},
              open(os.path.join(args.out_dir, "summary.json"), "w"), indent=2)
    print(json.dumps(summary, indent=2))
    exp_path = os.path.join(os.path.dirname(args.config), "expected.json")
    if os.path.exists(exp_path):
        exp = json.load(open(exp_path)); tol = cfg.get("rel_tolerance", 0.05)
        for alg, e in exp["summary"].items():
            got = summary[alg]["mean_RMSE"]
            if abs(got - e["mean_RMSE"]) > tol * abs(e["mean_RMSE"]):
                raise SystemExit(f"MISMATCH {alg}: got {got} expected {e['mean_RMSE']} tol {tol}")
        print("EXPECTED CHECK: PASS within rel tolerance", tol)
if __name__ == "__main__":
    main()
