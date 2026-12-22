# Anomaly Factor ETF Spread Combination (`anomaly-etf-spread-combo-lochstoer-2016`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: What Drives Anomaly Returns? (Lars A. Lochstoer, Paul C. Tetlock, 2016). https://doi.org/10.1111/jofi.12876
- Found by: openalex (`doi:10.1111/jofi.12876`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. It describes long-short anomaly portfolios (value, momentum, size, profitability, investment) and their mean-variance combination, which can be approximated with factor-ETF spreads that are neutral to the market.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the last 252 daily returns up to and including the decision date. Skip the decision if there is less than a year of data. Compute spread vols from the difference of daily simple returns of the two legs. Return net ETF weights per ticker (SPY and IWF can be net short or long).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review anomaly-etf-spread-combo-lochstoer-2016 --match yes` (or `--match no --note "..."`)
