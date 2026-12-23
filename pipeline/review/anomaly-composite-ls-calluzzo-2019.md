# Price-Based Anomaly Composite Long-Short (Institutional Arbitrage Proxy) (`anomaly-composite-ls-calluzzo-2019`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: When Anomalies Are Publicized Broadly, Do Institutions Trade Accordingly? (Paul Calluzzo, Fabio Moneta, Selim Topaloglu, 2019). https://doi.org/10.1287/mnsc.2018.3066
- Found by: openalex (`doi:10.1287/mnsc.2018.3066`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available, and it does not give the 14 anomaly definitions. Many of the anomalies need accounting data, so I test a price-only composite long-short (12-1 momentum plus low volatility) on point-in-time S&P 500 members as a loose proxy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use only the stocks with a full 253-session history on the decision date. Sessions are NYSE sessions. Skip the month if fewer than 50 stocks are eligible. Target weights should be exactly +1 total on the long side and -1 total on the short side.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review anomaly-composite-ls-calluzzo-2019 --match yes` (or `--match no --note "..."`)
