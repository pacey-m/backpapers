# Minimum-Variance DJIA Portfolio on a Physics-Inspired Neural Covariance Forecast (`pinc-minvar-djia-ranco-2026`)

- Outcome: **not_replicable** on 2026-12-12 (AI-generated, unverified)
- Paper: Do Econophysics-Inspired Inputs Improve Neural Covariance Forecasting? A Leakage-Free Walk-Forward Study of Intraday DJIA Data (Gabriele Ranco, 2026). https://arxiv.org/abs/2611.27616
- Found by: arxiv (`arxiv:2611.27616`); text used: arXiv HTML (https://arxiv.org/html/2611.27616)
- Model: claude-opus-5-5
- Decision: not_replicable. The only tradable strategy is a long-only minimum-variance portfolio of 29 DJIA stocks built on a neural covariance forecast. That forecast is trained on realised covariances, jump tests and Hawkes intensities from 1-minute bars, with nested walk-forward hyper-parameter search, which the daily-price engine cannot reproduce.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: 1.19, annual return: 0.102, annual vol: 0.0855
- Where: Table 4, MV-PINC row (identical to MV-PlainNN): out-of-sample 2014-02-06 to 2015-01-06 (231 days), net of 10 bps costs, risk-free rate zero.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review pinc-minvar-djia-ranco-2026 --match yes` (or `--match no --note "..."`)
