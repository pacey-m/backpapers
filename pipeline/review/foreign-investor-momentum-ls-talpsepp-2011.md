# Foreign-Investor Style Momentum Long-Short on S&P 500 Stocks (`foreign-investor-momentum-ls-talpsepp-2011`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Reverse Disposition Effect of Foreign Investors (Tõnn Talpsepp, 2011). https://doi.org/10.1080/15427560.2011.606387
- Found by: openalex (`doi:10.1080/15427560.2011.606387`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract says foreign investors follow momentum (buy past winners, sell past losers). That can be tested as a price-based cross-sectional momentum rule on point-in-time S&P 500 stocks, though it is a loose proxy for the Estonian transaction-data study.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the 126-session and 21-session offsets on each stock's close series. Drop stocks with NaN in the window. If fewer than 50 valid stocks, hold flat. Decile size = floor(n*0.1), at least 1.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review foreign-investor-momentum-ls-talpsepp-2011 --match yes` (or `--match no --note "..."`)
