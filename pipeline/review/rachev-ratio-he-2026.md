# Rachev-Ratio Allocation across 12 Multi-Asset ETFs (`rachev-ratio-he-2026`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Rachev-Ratio Portfolio Optimization with TimeGAN Scenarios: Replacement versus Supplementation (Yifan He, 2026). https://arxiv.org/abs/2610.24544
- Found by: arxiv (`arxiv:2610.24544`); text used: arXiv HTML (https://arxiv.org/html/2610.24544), references and proofs removed (4,557 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's historical Rachev-ratio portfolio, its main comparator, needs only daily ETF prices and a T-bill yield. The TimeGAN scenario generator cannot be trained within the engine's limits, so only the historical-scenario allocation is tested.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.26, annual return: 0.0348, annual vol: 0.0942
- Where: Table 3, row 'Historical RRP': net of 10 bp costs, 756-day window, 20-day rebalancing, earned returns April 2010 to December 2025. Return is annualised geometric and Sharpe is in excess of the 3-month Treasury yield.

## Notes from extraction to coding
With 660 scenarios the 5% tail is exactly 33 observations. Use the integer 33 rather than floor(0.05 * 660) computed in floating point.

Sort x to pick the tails; a stable sort (kind='stable') keeps ties deterministic.

Use the standard sort-based Euclidean projection onto the probability simplex.

Forward-fill ^IRX if it is missing on the decision date. Do not let gaps in ^IRX remove ETF return rows.

The 21 starts can be run as a vectorised batch (660 x 21 matrix) for speed; the result must match the per-start description. A start that stops on a zero gradient simply stays where it is.

Set tiny weights (below 1e-6) to 0 and renormalise. Return 0 for ^IRX.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: forbidden_calls: line 99: 'global'/'nonlocal' is not allowed (no global state); line 153: 'global'/'nonlocal' is not allowed (no global state)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review rachev-ratio-he-2026 --match yes` (or `--match no --note "..."`)
