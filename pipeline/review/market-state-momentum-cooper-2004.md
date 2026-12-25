# Momentum Conditional on the Market State (`market-state-momentum-cooper-2004`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Market States and Momentum (Michael J. Cooper, Roberto C. Gutierrez, Allaudeen Hameed, 2004). https://doi.org/10.1111/j.1540-6261.2004.00665.x
- Found by: openalex (`doi:10.1111/j.1540-6261.2004.00665.x`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The core idea, running cross-sectional stock momentum only after the market has risen, needs only daily prices of S&P 500 members and SPY. Only the abstract was available, so the details follow the widely documented setup of this classic paper.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Take month-end closes by grouping the daily history by calendar month and using the last row of each; the last row is the decision date. SPY needs 25 month-ends and the stocks need 13 (m-12 for the oldest cohort). If SPY lacks 25 month-ends, or no stock is eligible for some cohort with k >= 1, return all zeros. Exclude SPY from the ranking columns. To avoid floating-point rounding pushing gross exposure above 2, scale the weights down if the sum of absolute values exceeds 2.0, or multiply by 0.999999.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: data_coverage: SP500 prices start 2016-01-04 (Alpaca's free history); lookback 507 reaches back further, so use a lookback of at most 502

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review market-state-momentum-cooper-2004 --match yes` (or `--match no --note "..."`)
