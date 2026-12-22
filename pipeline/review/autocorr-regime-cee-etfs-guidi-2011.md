# Rolling Autocorrelation Sign Rule on CEE-Region Country ETFs (`autocorr-regime-cee-etfs-guidi-2011`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Weak-form Market Efficiency and Calendar Anomalies for Eastern Europe Equity Markets (Francesco Guidi, Rakesh Gupta, Suneel Maheshwari, 2011). https://doi.org/10.1177/097265271101000304
- Found by: openalex (`doi:10.1177/097265271101000304`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract finds serial correlation in Central and Eastern European equity returns and says informed investors can profit from past prices. That can be tested with a rolling-autocorrelation sign rule on liquid country ETFs, so I implemented it from the abstract alone.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use pandas Series.autocorr(lag=1) on the last 250 daily returns for each ETF. Return weights for all three tickers on every day (0 when no signal).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review autocorr-regime-cee-etfs-guidi-2011 --match yes` (or `--match no --note "..."`)
