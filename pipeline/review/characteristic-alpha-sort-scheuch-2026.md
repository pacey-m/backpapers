# Characteristic-Alpha Sort of Anomaly Factors (`characteristic-alpha-sort-scheuch-2026`)

- Outcome: **not_replicable** on 2026-12-04 (AI-generated, unverified)
- Paper: The construction premium (Christoph Scheuch, Stefan Voigt, 2026). https://arxiv.org/abs/2612.01559
- Found by: arxiv (`arxiv:2612.01559#characteristic-alpha-sort`); text used: arXiv HTML (https://arxiv.org/html/2612.01559)
- One of several strategies in this paper: Characteristic-alpha sort: Each month, sort the 154-170 stock characteristics into deciles by their posterior characteristic alpha from the same Bayesian model, holding each through its average factor across all 23,040 specifications. Go long the top decile and short the bottom decile for one month (Table A1).
- Model: claude-opus-5-5
- Decision: not_replicable. The strategy ranks about 170 stock-level anomaly characteristics by a Bayesian posterior alpha. That alpha is estimated from long-short factors built from CRSP/Compustat stock data across 23,040 construction specifications, over windows that start in 1960. Neither the factors nor the decades of history behind them can be rebuilt from free daily ETF prices with a window of about 700 sessions.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: 0.46, annual return: 0.038, annual vol: None
- Where: Appendix E.3, Table A1, row 'High minus low': out-of-sample sort of characteristics on posterior characteristic alpha, January 1994 to December 2025. Mean 3.8% per year (t=2.3), Sharpe 0.46; CAPM alpha 6.1% per year.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review characteristic-alpha-sort-scheuch-2026 --match yes` (or `--match no --note "..."`)
