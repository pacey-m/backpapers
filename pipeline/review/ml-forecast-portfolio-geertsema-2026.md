# Machine-Learning Forecast Long-Short Stock Portfolio (`ml-forecast-portfolio-geertsema-2026`)

- Outcome: **not_replicable** on 2026-12-08 (AI-generated, unverified)
- Paper: Return Differences Across Stocks Are Not Compensation for Common Risk (Paul G. Geertsema, 2026). https://doi.org/10.2139/ssrn.7690320
- Found by: ssrn (`doi:10.2139/ssrn.7690320`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: not_replicable. The paper's main contribution is an asset-pricing bound, but it does build a tradable long-short stock portfolio from machine-learning return forecasts. Those forecasts almost certainly rely on a large set of firm characteristics, including accounting data, across all US stocks and 22 other developed markets, with a long training history. None of this can be built from free daily prices of S&P 500 members.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review ml-forecast-portfolio-geertsema-2026 --match yes` (or `--match no --note "..."`)
