#!/usr/bin/env python3
"""Build every chart in the README from the cleaned CSV.

Static PNGs, matplotlib only, so the analysis is readable without Tableau or
Power BI. Run from the repository root:

    python scripts/make_charts.py
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
import pandas as pd

INK = "#1f2d3d"
MUTED = "#b8c2cc"
ACCENT = "#33658A"
WARN = "#C8792A"
GRID = "#e3e8ee"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 11,
    "axes.edgecolor": MUTED,
    "axes.labelcolor": INK,
    "text.color": INK,
    "xtick.color": INK,
    "ytick.color": INK,
    "axes.titlesize": 15,
    "axes.titleweight": "bold",
    "figure.dpi": 200,
})

df = pd.read_csv("data/content_reactions_clean.csv", parse_dates=["reacted_at"])

by_score = df.groupby("category")["score"].sum().sort_values()
by_count = df["category"].value_counts().sort_values()
avg_score = df.groupby("category")["score"].mean().sort_values()
overall_mean = df["score"].mean()
top5 = set(df.groupby("category")["score"].sum().nlargest(5).index)


def barh(series, path, title, subtitle, xlabel, fmt):
    fig, ax = plt.subplots(figsize=(9, 6.2))
    colors = [ACCENT if i in top5 else MUTED for i in series.index]
    bars = ax.barh(series.index, series.values, color=colors, height=0.72)
    for bar, val in zip(bars, series.values):
        ax.text(bar.get_width() + series.max() * 0.012, bar.get_y() + bar.get_height() / 2,
                fmt.format(val), va="center", fontsize=9.5, color=INK)
    ax.set_xlim(0, series.max() * 1.14)
    ax.set_title(title, loc="left", pad=32)
    ax.text(0, 1.015, subtitle, transform=ax.transAxes, fontsize=10.5, color="#5b6b7b")
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:,.0f}"))
    ax.set_xlabel(xlabel)
    ax.grid(axis="x", color=GRID, linewidth=0.9)
    ax.set_axisbelow(True)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.tick_params(axis="y", length=0)
    fig.tight_layout()
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)


# 1. Total score by category
barh(by_score, "images/01-total-score-by-category.png",
     "Animals, science and healthy eating lead on total score",
     "Total reaction score by category, top five highlighted",
     "Total score", "{:,.0f}")

# 2. Reaction count by category
barh(by_count, "images/02-reactions-by-category.png",
     "The same five categories lead on reaction count",
     "Number of reactions by category, top five by score highlighted",
     "Reactions", "{:,.0f}")

# 3. Average score per reaction
fig, ax = plt.subplots(figsize=(9, 6.2))
colors = [ACCENT if i in top5 else MUTED for i in avg_score.index]
stem_left = min(avg_score.min() - 0.25, overall_mean)
ax.hlines(y=avg_score.index, xmin=stem_left, xmax=avg_score.values,
          color=MUTED, linewidth=1)
ax.scatter(avg_score.values, avg_score.index, s=70, color=colors, zorder=3)
ax.axvline(overall_mean, color=WARN, linestyle="--", linewidth=1.2)
ax.text(overall_mean + 0.03, -0.9, f"overall mean {overall_mean:.2f}",
        color=WARN, fontsize=9.5, va="center")
ax.set_ylim(-1.4, len(avg_score) - 0.4)
ax.set_xlim(stem_left - 0.15, avg_score.max() + 0.45)
ax.set_title("Score per reaction varies little across every category", loc="left", pad=32)
ax.text(0, 1.015, "Average score per reaction, all 16 categories. Top five by total score highlighted",
        transform=ax.transAxes, fontsize=10.5, color="#5b6b7b")
ax.set_xlabel("Average score per reaction")
ax.grid(axis="x", color=GRID, linewidth=0.9)
ax.set_axisbelow(True)
for side in ("top", "right", "left"):
    ax.spines[side].set_visible(False)
ax.tick_params(axis="y", length=0)
fig.tight_layout()
fig.savefig("images/03-score-per-reaction.png", bbox_inches="tight")
plt.close(fig)

# 4. Sentiment mix
sent = df["sentiment"].value_counts()
order = ["positive", "negative", "neutral"]
sent = sent.reindex(order)
pct = 100 * sent / sent.sum()
cols = {"positive": ACCENT, "negative": WARN, "neutral": MUTED}
fig, ax = plt.subplots(figsize=(9, 1.9))
left = 0
for k in order:
    ax.barh([0], [pct[k]], left=left, color=cols[k], height=0.62, edgecolor="white")
    ax.text(left + pct[k] / 2, 0, f"{k}\n{pct[k]:.1f}%", ha="center", va="center",
            color="white" if k != "neutral" else INK, fontsize=10.5, fontweight="bold")
    left += pct[k]
ax.set_xlim(0, 100)
ax.set_ylim(-0.42, 0.42)
ax.axis("off")
fig.suptitle("Sentiment mix across 24,573 reactions", x=0.012, y=0.985,
             ha="left", va="top", fontsize=15, fontweight="bold")
fig.subplots_adjust(left=0.02, right=0.98, top=0.72, bottom=0.05)
fig.savefig("images/04-sentiment-mix.png", bbox_inches="tight")
plt.close(fig)

# 5. Sentiment by content type
ct = pd.crosstab(df["content_type"], df["sentiment"], normalize="index").mul(100)
ct = ct.reindex(columns=order).sort_values("positive", ascending=True)
fig, ax = plt.subplots(figsize=(9, 3.6))
left = pd.Series(0.0, index=ct.index)
for k in order:
    ax.barh(ct.index, ct[k], left=left, color=cols[k], height=0.6, edgecolor="white")
    for y, (l, v) in enumerate(zip(left, ct[k])):
        if v > 6:
            ax.text(l + v / 2, y, f"{v:.1f}%", ha="center", va="center", fontsize=9.5,
                    color="white" if k != "neutral" else INK,
                    fontweight="bold" if k == "positive" else "normal")
    left += ct[k]
ax.set_xlim(0, 100)
ax.set_title("Content type barely moves sentiment", loc="left", pad=32)
ax.text(0, 1.03, "Share of reactions by sentiment, within each content type",
        transform=ax.transAxes, fontsize=10.5, color="#5b6b7b")
ax.set_xlabel("Share of reactions (%)")
for side in ("top", "right", "left"):
    ax.spines[side].set_visible(False)
ax.tick_params(axis="y", length=0)
fig.tight_layout()
fig.savefig("images/05-sentiment-by-content-type.png", bbox_inches="tight")
plt.close(fig)

# 6. Monthly volume
monthly = df.groupby(df["reacted_at"].dt.to_period("M")).size()
labels = [str(p) for p in monthly.index]
partial = {labels[0], labels[-1]}
colors = [WARN if l in partial else ACCENT for l in labels]
fig, ax = plt.subplots(figsize=(9, 4))
ax.bar(labels, monthly.values, color=colors, width=0.68)
for x, v in enumerate(monthly.values):
    ax.text(x, v + 30, f"{v:,}", ha="center", fontsize=9, color=INK)
ax.set_ylim(0, monthly.max() * 1.15)
ax.set_title("Reaction volume is even across the year", loc="left", pad=32)
ax.text(0, 1.03, "Reactions per month. The two edge months are partial and shown in orange",
        transform=ax.transAxes, fontsize=10.5, color="#5b6b7b")
ax.set_ylabel("Reactions")
ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:,.0f}"))
ax.grid(axis="y", color=GRID, linewidth=0.9)
ax.set_axisbelow(True)
for side in ("top", "right"):
    ax.spines[side].set_visible(False)
plt.setp(ax.get_xticklabels(), rotation=45, ha="right", fontsize=9)
fig.tight_layout()
fig.savefig("images/06-monthly-volume.png", bbox_inches="tight")
plt.close(fig)

print("charts written to images/")
print("total score top5:", by_score.sort_values(ascending=False).head(5).to_dict())
print("count top5:", by_count.sort_values(ascending=False).head(5).to_dict())
print("avg score range:", round(avg_score.min(), 2), round(avg_score.max(), 2),
      "overall mean:", round(overall_mean, 2))
print("sentiment pct:", pct.round(1).to_dict())
print("positive by content type:", ct["positive"].round(1).to_dict())
print("monthly:", monthly.min(), monthly.max())
