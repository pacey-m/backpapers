# Volume-Confirmed Golden Ratio Risk Overlay on the Nasdaq-100 (`vgre-chan-2026`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Volume-Weighted Golden Ratio Estimator (vGRE) for Drawdown and Tail-Risk Control in Wealth Management Portfolios (Lanz CWJ Chan, Wing‐Keung Wong, 2026). https://doi.org/10.47654/ijwm-v2y2026p1-23
- Found by: openalex (`doi:10.47654/ijwm-v2y2026p1-23`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The core idea, a golden-ratio swing-level overlay with volume confirmation on intraday Nasdaq-100 prices, can be tested with QQQ intraday bars, which include volume. Only the abstract is available, so the exact estimator and its thresholds are our assumptions.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 2.34, annual return: None, annual vol: None
- Where: Abstract: Sharpe ratio of the vGRE overlay on 5-minute NAS100 data, January 2024 to January 2026 (compared with 1.76 for VWAP and 1.28 for buy-and-hold). The abstract does not say whether it is net of costs or how it is annualised.

## Notes from extraction to coding
Compute the state statelessly at each decision: build p and the volume ratio for all bars in the available history, and take the most recent bar with an exit or entry signal. This keeps results deterministic and independent of earlier calls. If the history available to the function is short, use as much as it provides, but at least several hundred sessions are not needed: 65 bars plus 20 prior sessions of same-time volume are enough to evaluate a bar. Look back far enough (for example 60 sessions) to find the last signal. A bar is ineligible until it has 65 bars of range history and 20 earlier same-time observations. Label bars by their time of day so early-close sessions are handled naturally; on those days, decision times after the close have no new bar and should leave the position unchanged. Use only completed bars at each decision time. Return 'no change' when the target state equals the current position, to avoid needless trades from weight drift.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review vgre-chan-2026 --match yes` (or `--match no --note "..."`)
