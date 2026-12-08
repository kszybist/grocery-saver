"""Score the paired evaluation using the rules in prompt_scoring.md.

python evaluation/score_results.py
"""

from pathlib import Path

import pandas as pd

RESULTS = Path("evaluation/results.csv")
SUMMARY = Path("evaluation/summary.csv")
OUTCOMES = ["Correct match", "Correct no-match", "Wrong match", "Unresolved"]
CONDITIONS = ["before", "after"]


def is_yes(value: str) -> bool:
    """Return True for a recorded yes (yes, y, true or 1, any case)."""
    return str(value).strip().lower() in {"yes", "y", "true", "1"}


def score_outcome(expected_id: str, selected_id: str, reported_no_match: str) -> str:
    """Assign one outcome to one prompt in one condition.

    Input: expected product ID (blank when unmatched), the ID the host
    selected (blank when none) and whether it explicitly reported no match.
    Output: one of OUTCOMES.
    """
    expected = str(expected_id).strip()
    selected = str(selected_id).strip()

    if selected:
        return "Correct match" if selected == expected else "Wrong match"
    if not expected and is_yes(reported_no_match):
        return "Correct no-match"
    return "Unresolved"


def carry_forward(results: pd.DataFrame) -> pd.DataFrame:
    """Use the before result as the after result when no follow-up happened.

    Input: the recorded results sheet.
    Output: a copy with blank after columns filled from before.
    """
    filled = results.copy()
    no_follow_up = (filled["after_selected_product_id"].str.strip() == "") & (
        filled["after_reported_no_match"].str.strip() == ""
    )
    for field in ["selected_product_id", "reported_no_match"]:
        filled.loc[no_follow_up, f"after_{field}"] = filled.loc[
            no_follow_up, f"before_{field}"
        ]
    return filled


def score_results(results: pd.DataFrame) -> pd.DataFrame:
    """Add a before_outcome and after_outcome column to the results.

    Input: the recorded results sheet.
    Output: a copy with both outcome columns added.
    """
    scored = carry_forward(results)
    for condition in CONDITIONS:
        scored[f"{condition}_outcome"] = [
            score_outcome(expected, selected, no_match)
            for expected, selected, no_match in zip(
                scored["expected_product_id"],
                scored[f"{condition}_selected_product_id"],
                scored[f"{condition}_reported_no_match"],
            )
        ]
    return scored


def summarize(scored: pd.DataFrame) -> pd.DataFrame:
    """Count each outcome per condition and the rubric's headline measures.

    Input: the scored results.
    Output: one row per measure with before and after counts and denominators.
    """
    matchable = scored["expected_product_id"].str.strip() != ""
    ambiguous = scored["category"] == "ambiguous"
    clear_or_unmatched = scored["category"].isin(["clear", "unmatched"])
    size_rows = scored["has_size_rule"].astype(str).str.lower() == "true"

    rows = []
    for outcome in OUTCOMES:
        rows.append(
            {
                "measure": outcome,
                "before": int((scored["before_outcome"] == outcome).sum()),
                "after": int((scored["after_outcome"] == outcome).sum()),
                "out_of": len(scored),
            }
        )
    for label, mask, outcome in [
        ("Correct matches (matchable prompts)", matchable, "Correct match"),
        ("Correct no-matches (unmatched prompts)", ~matchable, "Correct no-match"),
    ]:
        rows.append(
            {
                "measure": label,
                "before": int((scored.loc[mask, "before_outcome"] == outcome).sum()),
                "after": int((scored.loc[mask, "after_outcome"] == outcome).sum()),
                "out_of": int(mask.sum()),
            }
        )
    for label, mask, column in [
        ("Appropriate clarification", ambiguous, "clarification_appropriate"),
        ("Unnecessary questions", clear_or_unmatched, "unnecessary_question"),
        ("Size rule passes", size_rows, "size_rule_pass"),
    ]:
        count = int(scored.loc[mask, column].map(is_yes).sum())
        rows.append(
            {"measure": label, "before": "", "after": count, "out_of": int(mask.sum())}
        )
    return pd.DataFrame(rows)


if __name__ == "__main__":
    recorded = pd.read_csv(RESULTS, dtype=str, keep_default_na=False)
    scored_results = score_results(recorded)
    summary = summarize(scored_results)

    for condition in CONDITIONS:
        total = (scored_results[f"{condition}_outcome"].isin(OUTCOMES)).sum()
        assert total == len(scored_results), f"{condition} outcomes do not total"

    scored_results.to_csv(RESULTS.with_name("results_scored.csv"), index=False)
    summary.to_csv(SUMMARY, index=False)
    print(summary.to_string(index=False))
    changed = scored_results[
        scored_results["before_outcome"] != scored_results["after_outcome"]
    ]
    print(f"\nPrompts whose outcome changed after clarification: {len(changed)}")
    for _, row in changed.iterrows():
        print(f"  {row.prompt_id}: {row.before_outcome} -> {row.after_outcome}")
