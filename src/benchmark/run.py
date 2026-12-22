"""Thực nghiệm (người phụ trách: Khôi): python -m src.benchmark.run --runs 10"""
import argparse
import csv
import statistics
from pathlib import Path

from ..algorithms import bat_algorithm, hill_climbing
from ..core.problem import TSPProblem

OPTIMAL = {"eil51": 426, "berlin52": 7542, "kroA100": 21282}
CONFIGS = {f"HC-{v}": (hill_climbing, {"variant": v}) for v in hill_climbing.VARIANTS}
CONFIGS["Bat"] = (bat_algorithm, {})


def write_csv(path, rows):
    with open(path, "w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)


def summarize(name, problem, algo, results):
    costs = [r.cost for r in results]
    optimal = OPTIMAL.get(name)
    mean = statistics.mean(costs)
    return {"data": name, "n": problem.n, "algorithm": algo,
            "best": round(min(costs), 2), "mean": round(mean, 2),
            "std": round(statistics.pstdev(costs), 2),
            "gap_percent": round(100 * (mean - optimal) / optimal, 2) if optimal else "",
            "time_s": round(statistics.mean(r.runtime_s for r in results), 3),
            "evaluations": round(statistics.mean(r.evaluations for r in results)),
            "feasible_percent": 100 * sum(r.feasible for r in results) / len(results)}


def plot(summary, out):
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("Chưa có matplotlib nên bỏ qua biểu đồ")
        return
    for data in dict.fromkeys(row["data"] for row in summary):
        rows = [row for row in summary if row["data"] == data]
        figure, axes = plt.subplots(1, 2, figsize=(10, 4))
        for axis, key, title in ((axes[0], "mean", "Độ dài trung bình"),
                                 (axes[1], "time_s", "Thời gian (s)")):
            axis.bar([r["algorithm"] for r in rows], [r[key] for r in rows])
            axis.set_title(f"{title}: {data}")
        figure.tight_layout()
        figure.savefig(out / f"{data}.png", dpi=150)
        plt.close(figure)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--runs", type=int, default=10)
    parser.add_argument("--time-limit", type=float, default=60)
    args = parser.parse_args()
    out = Path("results")
    out.mkdir(exist_ok=True)
    files = sorted(Path("data/random").glob("*.json")) + sorted(Path("data/tsplib").glob("*.tsp"))
    raw, summary = [], []
    for path in files:
        problem = TSPProblem.load(path)
        for algo, (module, params) in CONFIGS.items():
            results = []
            for seed in range(args.runs):
                r = module.solve(problem, seed=seed, time_limit_s=args.time_limit, **params)
                results.append(r)
                raw.append({"data": path.stem, "algorithm": algo, "seed": seed,
                            "cost": r.cost, "time_s": r.runtime_s,
                            "evaluations": r.evaluations, "feasible": r.feasible})
            summary.append(summarize(path.stem, problem, algo, results))
            print(summary[-1], flush=True)
            write_csv(out / "runs.csv", raw)  # ghi dần, lỡ dừng giữa chừng vẫn còn
            write_csv(out / "summary.csv", summary)
    plot(summary, out)


if __name__ == "__main__":
    main()
