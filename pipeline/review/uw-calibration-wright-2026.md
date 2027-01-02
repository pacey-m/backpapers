# Utility-Weighted Forecast Calibration for Minute-Level E-mini S&P 500 Trading (`uw-calibration-wright-2026`)

- Outcome: **not_replicable** on 2027-01-02 (AI-generated, unverified)
- Paper: Utility-Weighted Forecasting and Calibration for Risk-Adjusted Decisions under Trading Frictions (Craig S Wright, 2026). https://arxiv.org/abs/2601.07852
- Found by: arxiv (`arxiv:2601.07852`); text used: full text (https://arxiv.org/html/2601.07852), read in memory, references and proofs removed (11,267 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The paper tests a minute-by-minute forecast-and-optimise strategy on E-mini S&P 500 futures, but never says which forecasting model, inputs, horizon or decision parameters produced the results. It also needs intraday futures and quote data, which the engine does not have.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: -2.29, annual return: None, annual vol: None
- Where: Section 8.1 (text below Table 4) and abstract: annualised Sharpe ratio of the utility-weighted calibrated strategy, net of costs, minute-level E-mini S&P 500 sample of December 2025 (the uncalibrated baseline is -3.62).

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review uw-calibration-wright-2026 --match yes` (or `--match no --note "..."`)
