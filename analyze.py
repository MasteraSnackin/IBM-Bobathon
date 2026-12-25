"""Breakdown-risk analysis for KM-Waechter.

Summary: km since last service (+4,400 km vs the cars that kept going), daily km (+28) and load factor (+0.09) predict breakdowns; the cars that fail are driven furthest since service and worked hardest.
Total mileage and age show no gap at all (53,448 vs 53,302 km; 5.9 vs 5.9 years), so they say nothing and are left out of the score.
"""

import pandas as pd

SEPARATION_THRESHOLD = 0.5  # |effect size| needed to count a column as a real signal

df = pd.read_csv("fleet_history.csv")
columns = [c for c in df.columns if c not in ("car_id", "broke_down")]

# Step 1: compare the cars that broke down with the ones that did not, column by column.
# Effect size = gap between the group means, measured in standard deviations, so columns with
# different units (km, years, 0-1) can be compared fairly.
broke, ok = df[df.broke_down == 1], df[df.broke_down == 0]
effect = (broke[columns].mean() - ok[columns].mean()) / df[columns].std()

comparison = pd.DataFrame(
    {"broke_down": broke[columns].mean(), "kept_going": ok[columns].mean(), "effect_size": effect}
)
print("Group comparison (26 broke down vs 94 kept going):")
print(comparison.round(2).to_string())

signals = effect[effect.abs() >= SEPARATION_THRESHOLD]
print(f"\nColumns that separate the groups: {', '.join(signals.index)}")
print(f"Columns that do not:              {', '.join(effect.index.difference(signals.index))}")

# Step 2: risk score 0-100. Each signal column becomes a percentile rank (0 = lowest in the
# fleet, 1 = highest), weighted by how strongly it separates the groups.
weights = signals.abs() / signals.abs().sum()
ranks = df[signals.index].rank(pct=True)
df["risk_score"] = (ranks.mul(weights).sum(axis=1) * 100).round(1)

print("\nWeights:", ", ".join(f"{c} {w:.0%}" for c, w in weights.items()))
print("Average risk score:", ", ".join(f"{label} {g.risk_score.mean():.1f}" for label, g in
                                       (("broke down", df[df.broke_down == 1]),
                                        ("kept going", df[df.broke_down == 0]))))

# Steps 3: rank by risk, highest first.
top10 = df.sort_values("risk_score", ascending=False).head(10)
print("\nTop 10 cars by breakdown risk:")
print(top10[["car_id", "risk_score", *signals.index, "broke_down"]].to_string(index=False))
