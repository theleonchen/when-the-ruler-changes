# When the Ruler Changes: code and data

Code and data for "When the Ruler Changes: A Screen for Benchmark Changes Under the EU General-Purpose AI Code of Practice" (Liangyu (Leon) Chen, CS283, Stanford University, December 2026). The paper proposes a two-question screen for deciding when a benchmark change should prompt a provider to review a conclusion in a Model Report, tests it on ten cases against two simpler rules, and measures how often Terminal-Bench revisions changed supported comparisons.

## Structure
- `data/`: leaderboard scores transcribed from public sources (see Data sources).
- `configs/protocol_2026-11-12.md`: the protocol fixed on November 12, 2026, before any rule was scored: the screen, margins, cases, conclusions, rule coding, and the Code-required decision for each case. It is unchanged since that date (SHA-256 `e61b5787289209754705ae9761d03ea5e2965150da2b431968884d4201cd13bc`).
- `scripts/`: one script per result; each has a docstring.
- `results/`: the outputs the scripts produce.

## Setup and run
Python 3.10 or later. Only the figure needs a third-party package.

    pip install -r requirements.txt
    python scripts/cases.py > results/cases_output.txt
    python scripts/pairs.py > results/pairs_output.txt
    python scripts/figure2.py

Runtime is a few seconds on a laptop, with no GPU or network. The scripts are deterministic: there is no random sampling, so no seed is needed.

## Where each result comes from
| Paper item | Script | Output |
|---|---|---|
| Table 2, Appendix B (screen decisions; caught, missed, and extra reviews) | `scripts/cases.py` | `results/cases_output.txt` |
| Section 5.3 exploratory checks (refined defect question, screen without Question 1, square-root bounds, R3 relabeled) | `scripts/cases.py` | `results/cases_output.txt` |
| Section 5.1 counts (22 of 28 and 4; 453 and 11; orders 582, 3, and 10; reversals, none of which hold in the opposite direction; score-shift ranges) and the Section 5.3 square-root counts (487 and 8) | `scripts/pairs.py` | `results/pairs_output.txt` |
| Figure 2 and the median half-width (3.25) | `scripts/figure2.py` | `results/figure2.png` |
| Table 1 scores | `data/*.csv`; cases R4 and R5 from the Anthropic system cards and issue #2218 (values in `scripts/cases.py`) | — |
| Section 4.2 worked examples | Arithmetic on the R2 and R3 inputs in `scripts/cases.py`; the two-decimal bounds (64.76 and 61.74) are from the Terminal-Bench 4.1 release post | `results/cases_output.txt` (decisions) |
| Figure 1 (flowchart of the screen) | Drawn in the paper's LaTeX source from the protocol, section 1; no code | — |
| Code-required decisions and their reasons | `configs/protocol_2026-11-12.md`, section 4 | — |

## Data sources and licenses
- `tb20_21.csv`: Terminal-Bench 2.1 release post (https://www.tbench.ai/news/terminal-bench-2-1, May 6, 2026), 14 agent-model pairs. No uncertainty bounds are published.
- `tb30.csv`, `tb40.csv`, `tb41.csv`: official Harbor Hub leaderboards for Terminal-Bench 3.0, 4.0, and 4.1 (https://hub.harborframework.com/orgs/terminal-bench/datasets/terminal-bench). Columns: agent, model, reasoning effort, accuracy (%), and the 95% confidence-interval half-width. Every row was checked against the live pages on November 12, 2026. Version 4.1 regraded the stored 4.0 runs; thirteen 4.0 entries have no 4.1 entry.
- Case R4 (entered in `scripts/cases.py`): Claude Opus 4.8 system card (May 28, 2026), p. 64; Claude Sonnet 5 system card (June 30, 2026), pp. 43–44.
- Case R5 (entered in `scripts/cases.py`): Terminal-Bench issue #2218 (https://github.com/harbor-framework/terminal-bench/issues/2218), an open proposal that was not applied as of November 18, 2026.

Licenses: no redistribution license was identified for the Terminal-Bench and Harbor Hub leaderboard figures, the Anthropic system cards, or the GitHub issue. The few numbers taken from them are reproduced here as factual data for research, with citation, and remain subject to their publishers' terms. The code in `scripts/` may be reused with attribution.
