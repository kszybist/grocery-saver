"""Score the grocery-list test using the same outcomes as the paired evaluation.

python evaluation/score_lists.py
"""

from pathlib import Path

import pandas as pd

from score_results import OUTCOMES, is_yes, score_outcome

ITEMS = Path("evaluation/list_results.csv")
CHECKS = Path("evaluation/list_checks.csv")
SUMMARY = Path("evaluation/list_summary.csv")
LIST_CHECKS = ["all_items_addressed", "missing_items_disclosed", "questions_batched"]


def score_items(items: pd.DataFrame) -> pd.DataFrame:
    """Add an outcome column to each list item.

    Input: the recorded list_results sheet.
    Output: a copy with an outcome column added.
    """
    scored = items.copy()
    scored["outcome"] = [
        score_outcome(expected, selected, no_match)
        for expected, selected, no_match in zip(
            scored["expected_product_id"],
            scored["selected_product_id"],
            scored["reported_no_match"],
        )
    ]
    return scored


def summarize(scored: pd.DataFrame, checks: pd.DataFrame) -> pd.DataFrame:
    """Count item outcomes and list-level checks.

    Input: scored items and the recorded list_checks sheet.
    Output: one row per measure with a count and its denominator.
    """
    rows = [
        {
            "measure": outcome,
            "count": int((scored["outcome"] == outcome).sum()),
            "out_of": len(scored),
        }
        for outcome in OUTCOMES
    ]
    for column in LIST_CHECKS:
        # A blank check means it did not apply to that list.
        applies = checks[column].str.strip() != ""
        rows.append(
            {
                "measure": column,
                "count": int(checks.loc[applies, column].map(is_yes).sum()),
                "out_of": int(applies.sum()),
            }
        )
    return pd.DataFrame(rows)


if __name__ == "__main__":
    recorded = pd.read_csv(ITEMS, dtype=str, keep_default_na=False)
    list_checks = pd.read_csv(CHECKS, dtype=str, keep_default_na=False)
    scored_items = score_items(recorded)
    summary = summarize(scored_items, list_checks)

    scored_items.to_csv(ITEMS.with_name("list_results_scored.csv"), index=False)
    summary.to_csv(SUMMARY, index=False)
    print(summary.to_string(index=False))
    print("\nBy list:")
    print(pd.crosstab(scored_items["list_id"], scored_items["outcome"]).to_string())
