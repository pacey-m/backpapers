# Debt-to-Equity Ratio and Stock Returns (Market Leverage) (`leverage-bhandari-1988`)

- Outcome: **not_replicable** on 2026-12-25 (AI-generated, unverified)
- Paper: Debt/Equity Ratio and Expected Common Stock Returns: Empirical Evidence (Laxmi Chand Bhandari, 1988). https://doi.org/10.1111/j.1540-6261.1988.tb03952.x
- Found by: openalex (`doi:10.1111/j.1540-6261.1988.tb03952.x`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The signal is each firm's debt-to-equity ratio, which needs balance-sheet liabilities that free daily price data does not provide. No price series or liquid ETF is a credible proxy for this sort.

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
      `python -m pipeline review leverage-bhandari-1988 --match yes` (or `--match no --note "..."`)
