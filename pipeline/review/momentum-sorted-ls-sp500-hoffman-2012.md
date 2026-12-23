# Sorted-Returns Momentum Long-Short on S&P 500 Stocks (JSE anomaly study) (`momentum-sorted-ls-sp500-hoffman-2012`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Stock return anomalies: Evidence from the Johannesburg Stock Exchange (Alwyn Jakobus Hoffman, 2012). https://doi.org/10.1080/10293523.2012.11082542
- Found by: openalex (`doi:10.1080/10293523.2012.11082542`); text used: abstract only (open-access PDF: HTTP 403 for https://www.tandfonline.com/doi/abs/10.1080/10293523.2012.11082542)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the momentum anomaly in the abstract can be built from daily prices; the other anomalies need market cap, book value, share issuance or accruals. I implemented momentum as a long-short sort on S&P 500 members, with the missing details filled in from the abstract only.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the 21-session skip and 252-session lookback relative to the decision date's last row. Drop stocks with NaN in either price. If fewer than 50 eligible stocks, hold no positions. Quintile size is floor(N/5).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review momentum-sorted-ls-sp500-hoffman-2012 --match yes` (or `--match no --note "..."`)
