# Liquidity Premium from Days Without Trading (`zero-trade-liquidity-liu-2006`)

- Outcome: **not_replicable** on 2026-12-25 (AI-generated, unverified)
- Paper: A liquidity-augmented capital asset pricing model (Weimin Liu, 2006). https://doi.org/10.1016/j.jfineco.2005.10.001
- Found by: openalex (`doi:10.1016/j.jfineco.2005.10.001`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The signal counts days with no trading volume and adjusts that count by share turnover, but the daily stock data has only adjusted closing prices. Counting zero-return days instead would be a different measure that carries almost no information for S&P 500 stocks.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review zero-trade-liquidity-liu-2006 --match yes` (or `--match no --note "..."`)
