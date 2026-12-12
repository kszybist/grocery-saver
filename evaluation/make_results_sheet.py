"""Create a blank results sheet for the paired evaluation (work item 14).

python evaluation/make_results_sheet.py
"""

import sys
from pathlib import Path

import pandas as pd

PROMPTS = Path("evaluation/prompts.csv")
RESULTS = Path("evaluation/results.csv")

# Columns the tester fills in while running each prompt in Claude Desktop.
RECORD_COLUMNS = [
    "before_selected_product_id",
    "before_reported_no_match",
    "after_selected_product_id",
    "after_reported_no_match",
    "clarification_appropriate",
    "unnecessary_question",
    "size_rule_pass",
    "notes",
]


def make_results_sheet(prompts_path: Path, results_path: Path) -> pd.DataFrame:
    """Copy each prompt's labels and add empty columns for recorded results.

    Input: path to prompts.csv and the path for the new sheet.
    Output: the sheet as a DataFrame, also written to results_path.
    """
    prompts = pd.read_csv(prompts_path, dtype=str, keep_default_na=False)
    sheet = pd.DataFrame(
        {
            "prompt_id": range(1, len(prompts) + 1),
            "prompt": prompts["prompt"],
            "category": prompts["category"],
            "expected_product_id": prompts["expected_product_id"],
            "clarification_reply": prompts["clarification_reply"],
            "has_size_rule": prompts["expected_size_handling"].str.strip() != "",
        }
    )
    for column in RECORD_COLUMNS:
        sheet[column] = ""

    results_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.to_csv(results_path, index=False)
    return sheet


if __name__ == "__main__":
    if RESULTS.exists() and "--overwrite" not in sys.argv:
        sys.exit(f"{RESULTS} already exists. Pass --overwrite to replace it.")
    created = make_results_sheet(PROMPTS, RESULTS)
    print(f"Wrote {len(created)} rows to {RESULTS}")
