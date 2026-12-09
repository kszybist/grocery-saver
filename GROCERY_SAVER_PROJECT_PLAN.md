# Grocery Saver project plan

**Review date:** December 9, 2026

**`main` commit inspected:** [`a8e95b5e248fe2b81a416bb283469a2e4cc30307`](https://github.com/kszybist/grocery-saver/commit/a8e95b5e248fe2b81a416bb283469a2e4cc30307)

## Where we stand

Since the December 8 baseline, the repo added [item 10 host-test notes](https://github.com/kszybist/grocery-saver/blob/main/item-10-host-validation.md), closed [issue #18](https://github.com/kszybist/grocery-saver/issues/18), and merged [PR #23](https://github.com/kszybist/grocery-saver/pull/23), recording Codex tool-call tests.

The evidence is mixed: the malformed-size test did reach the tool and returned `invalid_input`, but the peanut-butter request recorded an **eggs** lookup call. Item 10 therefore needs correction or a successful retest; closing the issue did not resolve that mismatch.

The biggest documented blocker is [issue #22, “14 Run paired matching evaluation”](https://github.com/kszybist/grocery-saver/issues/22), which is still open. There is no `results.csv` or results chart on `main`, and the README says results are pending. Manual validation of pasta clarification and the saved real quote also needs stronger, reviewable evidence.

All PRs found in this review are merged; none is open. The repository has no recorded check runs for the inspected `main` commit.

## Project plan

“Owner” reflects the GitHub assignee when available. A/B/C labels are retained where the December 8 plan specified them.

| Item | Owner as documented | Status | Linked evidence | Action to finish |
|---|---|---|---|---|
| **01 — Create foundational database tables** | `kendallcurry` | **Done on `main`** | [Issue #1](https://github.com/kszybist/grocery-saver/issues/1); [`create_products.sql`](https://github.com/kszybist/grocery-saver/blob/main/create_products.sql), [`create_stores.sql`](https://github.com/kszybist/grocery-saver/blob/main/create_stores.sql), [`create_store_products.sql`](https://github.com/kszybist/grocery-saver/blob/main/create_store_products.sql); [PR #10](https://github.com/kszybist/grocery-saver/pull/10) | No code action identified. Include these scripts in the clean-clone/database setup check. |
| **02 — Load initial data collection** | `kendallcurry` | **Loader on `main`; clean-database count not independently recorded** | [Issue #2](https://github.com/kszybist/grocery-saver/issues/2); [`load_grocery_seed.sql`](https://github.com/kszybist/grocery-saver/blob/main/load_grocery_seed.sql); [PR #17](https://github.com/kszybist/grocery-saver/pull/17) | Run against a fresh database and record 25 products, 5 stores, and 125 observation rows. |
| **03 — Create `requirements.txt`** | `jjjulia22` | **Done on `main`** | [Issue #3](https://github.com/kszybist/grocery-saver/issues/3); [`requirements.txt`](https://github.com/kszybist/grocery-saver/blob/main/requirements.txt); [PR #7](https://github.com/kszybist/grocery-saver/pull/7) | No code action identified. Verify installation in the clean-clone check. |
| **04 — Create Python MCP file** | `kendallcurry` | **Implemented on `main`; full planned test coverage is missing** | [Issue #4](https://github.com/kszybist/grocery-saver/issues/4); [`grocery_mcp.py`](https://github.com/kszybist/grocery-saver/blob/main/grocery_mcp.py); [PR #6](https://github.com/kszybist/grocery-saver/pull/6) | Item 04 is the Python MCP server. It exposes `lookup_prices` and `write_price`, and handles PostgreSQL access, validation, clarification, writes, and duplicate detection. Add the remaining tests. |
| **05 — Create README** | `kszybist` | **Created and expanded; final results remain incomplete** | [Issue #5](https://github.com/kszybist/grocery-saver/issues/5); [`README.md`](https://github.com/kszybist/grocery-saver/blob/main/README.md) | Complete the results/findings section and remove the duplicate title heading. |
| **06 — Add peanut-butter lookup SQL** | No assignee recorded | **Merged on `main`; filename housekeeping remains** | [Issue #8](https://github.com/kszybist/grocery-saver/issues/8); [`03_peanut_butter_lookup (1).sql`](https://github.com/kszybist/grocery-saver/blob/main/03_peanut_butter_lookup%20%281%29.sql); [PR #9](https://github.com/kszybist/grocery-saver/pull/9) | Rename the “(1)” file and update references, preferably under `sql/`. |
| **07 — SQL organization** | No separate issue identified | **Schema/query files exist** | [PR #10](https://github.com/kszybist/grocery-saver/pull/10); [repository tree](https://github.com/kszybist/grocery-saver/tree/main) | Confirm intended scope with the team, then keep setup and evaluation SQL in a clear structure without breaking links. |
| **08 — Connect both tools to MCP host** | No assignee recorded | **Configuration exists; host use partly evidenced** | [Issue #11](https://github.com/kszybist/grocery-saver/issues/11); [PR #16](https://github.com/kszybist/grocery-saver/pull/16); [`.env.example`](https://github.com/kszybist/grocery-saver/blob/main/.env.example); [README](https://github.com/kszybist/grocery-saver/blob/main/README.md) | Have a teammate verify both tools in the intended demo host and record the host/model configuration. Codex evidence does not prove Claude Desktop setup. |
| **09 — Tests (C)** | C in the December 8 plan | **Partial on `main`** | [PR #20](https://github.com/kszybist/grocery-saver/pull/20); [`tests/test_potato_lookup.py`](https://github.com/kszybist/grocery-saver/blob/main/tests/test_potato_lookup.py) | Add FastMCP in-memory tests for vague lookup, five-store lookup, invalid write, valid write then lookup, and duplicate detection. Clean test rows and record `pytest` and `black --check .`. |
| **10 — Free-text host validation (B)** | `kszybist`; [issue #18](https://github.com/kszybist/grocery-saver/issues/18) | **Partial/needs correction** | [Issue comments](https://github.com/kszybist/grocery-saver/issues/18); [PR #23](https://github.com/kszybist/grocery-saver/pull/23); [`item-10-host-validation.md`](https://github.com/kszybist/grocery-saver/blob/main/item-10-host-validation.md) | Retest peanut butter: the recorded tool call used eggs arguments rather than peanut butter. Preserve the five valid calls and the malformed-size call that returned `invalid_input`. Evidence is Codex CLI, not Claude Desktop. |
| **11 — Clarification behavior** | `kszybist`; [issue #14](https://github.com/kszybist/grocery-saver/issues/14) | **Pasta behavior implemented; host behavior unverified** | [PR #15](https://github.com/kszybist/grocery-saver/pull/15); [`grocery_mcp.py`](https://github.com/kszybist/grocery-saver/blob/main/grocery_mcp.py) | Prove in a host transcript that “pasta” asks for shape and that spaghetti/penne proceed normally. Document ambiguous and off-catalog behavior. |
| **12 — Save a human-sourced quote (C)** | Issue #19 | **Evidence is merged; save/retrieval transcript is not explicit** | [Issue #19](https://github.com/kszybist/grocery-saver/issues/19); [PR #21](https://github.com/kszybist/grocery-saver/pull/21); [`sql/12_quote_history.sql`](https://github.com/kszybist/grocery-saver/blob/main/sql/12_quote_history.sql); [screenshots](https://github.com/kszybist/grocery-saver/tree/main/docs/demo) | Confirm screenshots show confirmed write and retrieval with source URL and date. Add a teammate-confirmed transcript if possible. |
| **13 — Prompt set and rubric** | `kszybist`; [issue #12](https://github.com/kszybist/grocery-saver/issues/12) | **Done on `main`** | [`prompts.csv`](https://github.com/kszybist/grocery-saver/blob/main/prompts.csv); [`prompt_scoring.md`](https://github.com/kszybist/grocery-saver/blob/main/prompt_scoring.md); [PR #13](https://github.com/kszybist/grocery-saver/pull/13) | Keep labels fixed and record the labels, server, host/model, and database snapshot used. |
| **14 — Paired matching evaluation (C)** | `kendallcurry`; [issue #22](https://github.com/kszybist/grocery-saver/issues/22) | **Open / not run** | [Issue #22](https://github.com/kszybist/grocery-saver/issues/22); [scoring protocol](https://github.com/kszybist/grocery-saver/blob/main/prompt_scoring.md) | Run all 29 prompts twice against the same database, without and with scripted clarification replies. Produce `results.csv` with correct, wrong, unresolved, clarification, and size outcomes. |
| **15 — Results chart (B)** | B in the December 8 plan | **Not started** | [README pending-results note](https://github.com/kszybist/grocery-saver/blob/main/README.md) | Create `figures/results.png`, explain sample size, and document limitations. |
| **16 — README/project documentation (A)** | A in the December 8 plan | **Partial** | [`README.md`](https://github.com/kszybist/grocery-saver/blob/main/README.md) | Add findings, exact reproduction commands, test evidence, and measured results. |
| **17 — Clean-clone verification (C)** | C in the December 8 plan | **No verification record found** | [README setup](https://github.com/kszybist/grocery-saver/blob/main/README.md) | A teammate should follow setup from a fresh clone and fresh database and record counts, host setup, and test outcomes. |
| **18 — Contribution check** | Team | **Not demonstrated** | [Issue list](https://github.com/kszybist/grocery-saver/issues); [main history](https://github.com/kszybist/grocery-saver/commits/main) | Verify two issues and five commits per person under the course counting rules. |
| **19 — Timed demo (A)** | A in the December 8 plan | **No script/timing evidence found** | [`README.md`](https://github.com/kszybist/grocery-saver/blob/main/README.md) | Time a 10-minute demo plus 5 minutes of Q&A. |
| **20 — Rehearsal/access/backups** | Team | **No evidence found** | [Demo screenshots](https://github.com/kszybist/grocery-saver/tree/main/docs/demo) | Confirm presentation-network access, rehearse, fix failures, and retain backup screenshots. |
| **21 — Presentation** | Team | **Not found** | [Repository tree](https://github.com/kszybist/grocery-saver/tree/main) | Create and review slides matching the completed evaluation and documented limitations. |
| **Housekeeping — SQL layout, seed proof, formatting** | Team | **Partial** | [SQL files](https://github.com/kszybist/grocery-saver/tree/main); [`sql/12_quote_history.sql`](https://github.com/kszybist/grocery-saver/blob/main/sql/12_quote_history.sql) | Rename the query file, organize SQL, verify 125 seed observations, and run `black --check .`. No CI checks were recorded for the inspected commit. |

## Contribution check

| GitHub identity | Assigned issues found | Commits attributed by GitHub | Against requirement |
|---|---:|---:|---|
| [`kendallcurry`](https://github.com/kendallcurry) | 4: #1, #2, #4, #22 | 9 | Meets 2 issues and 5 commits |
| [`kszybist`](https://github.com/kszybist) | 4: #5, #12, #14, #18 | 7 | Meets |
| [`jjjulia22`](https://github.com/jjjulia22) | 1: #3 | 5 | Meets commits; one issue short |
| [`renoschubert`](https://github.com/renoschubert) | 0 | 4 | One issue and one commit short |
| [`bertolikimberly`](https://github.com/bertolikimberly) | 0 | 2 | Three issues/commits need confirmation or remediation |

**Team total: 27 commits against 30 required — 3 short.** The GitHub contributor API and the reviewed `main` history both report 27 distinct records.

### Counting caveats

- Issue counts mean issues assigned to an identity, not issues authored or contributed to.
- Unassigned issues #8, #11, and #19 may represent work but do not establish ownership.
- `bertolikimberly` commits show the author name “Julia Kapusta,” while `jjjulia22` is also associated with Julia. If these identities are the same person, confirm and merge the totals.
- `renoschubert` commits use placeholder metadata such as “Your Name” and `your-email@example.com`; confirm authorship.
- Merge/squash behavior can change whether commit totals count merge commits or branch commits.

## Next three actions

1. **Finish and reconcile manual host validation** using [issue #18](https://github.com/kszybist/grocery-saver/issues/18) and [PR #23](https://github.com/kszybist/grocery-saver/pull/23). Completion: five requests have correct tool calls, the malformed request returns `invalid_input`, pasta clarification is verified, and the host/model configuration is recorded.
2. **Run the paired evaluation** under [issue #22](https://github.com/kszybist/grocery-saver/issues/22). Completion: all 29 prompts have before/after outcomes in `results.csv`, using the same database snapshot and model configuration.
3. **Turn results into final project evidence**. Completion: `results.csv` and `figures/results.png` are on `main`, README findings match the data, a teammate verifies setup from a clean clone, and demo/presentation materials are ready.
