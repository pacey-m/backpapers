# Fama-MacBeth Price-Characteristic Long-Short on S&P 500 (`fm-price-characteristics-ls-green-2017`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: The Characteristics that Provide Independent Information about Average U.S. Monthly Stock Returns (Jeremiah Green, John R. M. Hand, Frank Zhang, 2017). https://doi.org/10.1093/rfs/hhx019
- Found by: openalex (`doi:10.1093/rfs/hhx019`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. It describes ranking stocks on multiple characteristics via Fama-MacBeth regressions. I implemented a price-only version on the S&P 500 using six characteristics, with a monthly long-short on predicted return.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Month = 21 sessions. Use only stocks with full 252+ sessions of history. Forward return for the cross-section at T-21k is price(T-21(k-1))/price(T-21k)-1. If fewer than 50 valid stocks, return no change. Decile size = max(1, n//10).

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: data_coverage: SP500 prices start 2016-01-04 (Alpaca's free history); lookback 505 reaches back further, so use a lookback of at most 502

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review fm-price-characteristics-ls-green-2017 --match yes` (or `--match no --note "..."`)
