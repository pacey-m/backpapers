# Market Timing from Factor-ETF Anomaly Spreads (`anomaly-spread-market-timing-cakici-2023`)

- Outcome: **published** on 2026-12-18 (AI-generated, unverified)
- Paper: Do Anomalies Really Predict Market Returns? New Data and New Evidence (Nusret Cakici, Christian Fieberg, Daniel Metko, Adam Zaremba, 2023). https://doi.org/10.1093/rof/rfad025
- Found by: openalex (`doi:10.1093/rof/rfad025`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's full text is not available. Its core idea, forecasting the aggregate market return from long-short anomaly returns, can be approximated with price-based factor ETF spreads, so I implemented a loose proxy from the abstract alone. The paper's own conclusion is that such predictability is largely absent, so this is a test of a null result.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use month-end closes. All ETFs listed trade since 2013. Weights: SPY only; others 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review anomaly-spread-market-timing-cakici-2023 --match yes` (or `--match no --note "..."`)
