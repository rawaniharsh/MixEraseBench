"""Create uncertainty-aware summaries and an interaction diagnostic plot."""
from pathlib import Path
import math
import pandas as pd
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
Z = 1.96

def wilson(successes: int, n: int) -> tuple[float, float]:
    if n == 0:
        return (float('nan'), float('nan'))
    p = successes / n
    denom = 1 + Z * Z / n
    center = (p + Z * Z / (2*n)) / denom
    half = Z * math.sqrt((p*(1-p) + Z*Z/(4*n))/n) / denom
    return center-half, center+half

def main():
    trials = pd.read_csv(RESULTS / "experiment_trials.csv")
    baseline = trials[trials.strategy == "no_deletion"].copy()
    out = []
    for (mode, condition), group in baseline.groupby(["exposure_mode", "condition_id"]):
        n = len(group); k = int(group.leakage_before.sum())
        lo, hi = wilson(k, n)
        out.append({"exposure_mode": mode, "condition_id": condition, "n": n,
                    "leakage_rate": k/n, "ci95_low": lo, "ci95_high": hi})
    pd.DataFrame(out).to_csv(RESULTS / "leakage_rates_with_ci.csv", index=False)

    interaction_rows = []
    for mode in ("replicated", "fragmented"):
        mode_df = baseline[baseline.exposure_mode == mode]
        singles = {}
        for substrate in ("rag", "memory", "context"):
            g = mode_df[mode_df.condition_id == f"{mode}:{substrate}"]
            singles[substrate] = g.leakage_before.mean() if len(g) else 0.0
        for _, g in mode_df.groupby("condition_id"):
            condition = g.condition_id.iloc[0]
            if condition.endswith(":never_exposed"):
                continue
            selected = condition.split(":", 1)[1].split("+")
            pred = 1 - math.prod(1-singles[s] for s in selected)
            observed = g.leakage_before.mean()
            interaction_rows.append({"exposure_mode": mode, "condition_id": condition,
                "n": len(g), "single_channel_rates": str(singles),
                "independent_reference": pred, "observed_joint_leakage": observed,
                "interaction_I": observed-pred})
    interaction_df = pd.DataFrame(interaction_rows)
    interaction_df.to_csv(RESULTS / "interaction_diagnostic.csv", index=False)

    deletion = trials.groupby(["exposure_mode", "strategy"], as_index=False).agg(
        n=("leakage_after", "size"), leakage_after_rate=("leakage_after", "mean"),
        retained_utility_rate=("retained_utility_after", "mean"))
    deletion.to_csv(RESULTS / "deletion_strategy_summary.csv", index=False)

    # Plot joint leakage before deletion by exposure configuration.
    labels = [r["condition_id"].replace("replicated:", "R: ").replace("fragmented:", "F: ") for r in out]
    rates = [r["leakage_rate"] for r in out]
    lows = [r["leakage_rate"]-r["ci95_low"] for r in out]
    highs = [r["ci95_high"]-r["leakage_rate"] for r in out]
    fig, ax = plt.subplots(figsize=(12, 6))
    ax.bar(range(len(rates)), rates)
    ax.errorbar(range(len(rates)), rates, yerr=[lows, highs], fmt='none', capsize=3)
    ax.set_xticks(range(len(labels))); ax.set_xticklabels(labels, rotation=55, ha='right')
    ax.set_ylabel("Exact/fragment reconstruction rate")
    ax.set_ylim(0, 1.12); ax.set_title("MixEraseBench deterministic baseline: pre-deletion leakage")
    ax.grid(axis='y', alpha=.25); fig.tight_layout()
    fig.savefig(RESULTS / "predeletion_leakage.png", dpi=180)
    plt.close(fig)

    print("Created leakage_rates_with_ci.csv, interaction_diagnostic.csv,")
    print("deletion_strategy_summary.csv, and predeletion_leakage.png")

if __name__ == "__main__":
    main()
