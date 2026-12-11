"""Generate figures/results.png from the scored evaluation summary."""

from pathlib import Path

import pandas as pd
from matplotlib.figure import Figure
from matplotlib.ticker import MaxNLocator

from score_results import OUTCOMES, SUMMARY

OUTPUT = Path("figures/results.png")


def main() -> None:
    """Read the scored summary and save the grouped bar chart as a PNG."""
    summary = pd.read_csv(SUMMARY).set_index("measure")
    outcomes = summary.loc[OUTCOMES, ["before", "after"]].astype(int)
    total = int(summary.loc["Correct match", "out_of"])
    match_before, match_after = outcomes.loc["Correct match"]
    unresolved_before, unresolved_after = outcomes.loc["Unresolved"]
    width = 0.34

    fig = Figure(figsize=(12, 6.75), facecolor="white")
    ax = fig.subplots()
    fig.subplots_adjust(left=0.095, right=0.96, bottom=0.23, top=0.73)
    fig.text(
        0.095,
        0.928,
        f"Correct matches went from {match_before} to {match_after}",
        fontsize=29,
        fontweight="bold",
        color="#142438",
    )
    fig.text(
        0.095,
        0.873,
        f"Grocery Saver · Unresolved prompts went from {unresolved_before} to "
        f"{unresolved_after} across {total} selected prompts",
        fontsize=15,
        color="#334155",
    )

    for condition, label, offset, color in [
        ("before", "First response", -width / 2, "#7d91aa"),
        ("after", "Final scored response", width / 2, "#087166"),
    ]:
        counts = outcomes[condition]
        positions = [index + offset for index in range(len(OUTCOMES))]
        bars = ax.bar(positions, counts, width, label=label, color=color)
        ax.bar_label(bars, padding=6, fontsize=15, fontweight="bold", color="#142438")

    ax.set_ylabel("Number of prompts", fontsize=13)
    ax.set_xticks(range(len(OUTCOMES)), OUTCOMES, fontsize=14)
    ax.set_ylim(0, max(1, int(outcomes.max().max())) * 1.24)
    ax.yaxis.set_major_locator(MaxNLocator(integer=True, nbins=5))
    ax.set_axisbelow(True)
    ax.grid(axis="y", color="#dce4ec")
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.spines["bottom"].set_color("#94a3b8")
    ax.tick_params(axis="both", length=0, pad=9, colors="#334155")
    ax.tick_params(axis="y", labelsize=12)
    ax.legend(
        loc="lower left",
        bbox_to_anchor=(0, 1.05),
        borderaxespad=0,
        ncol=2,
        frameon=False,
        fontsize=13,
    )
    fig.text(
        0.095,
        0.115,
        "The final score includes the reply after a scripted clarification, when applicable.\n"
        "Otherwise, the first score is carried forward. Each set of bars totals "
        f"{total} prompts.",
        fontsize=11,
        color="#475569",
        linespacing=1.5,
    )

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUTPUT, dpi=180)
    print(f"Wrote {OUTPUT}")


if __name__ == "__main__":
    main()
