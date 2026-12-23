# Quarterly Earnings-Cycle Seasonality Long-Short (S&P 500) (`quarterly-cycle-seasonal-ls-johnson-2019`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Expectations Management and Stock Returns (Travis L. Johnson, Jinhwan Kim, Eric C. So, 2019). https://doi.org/10.1093/rfs/hhz141
- Found by: openalex (`doi:10.1093/rfs/hhz141`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract's core claim is a quarterly cycle in stock returns around earnings announcements, which can be proxied from prices alone as same-quarter-phase return seasonality in S&P 500 stocks. Earnings dates are not available, so this is a loose proxy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use month-end closes derived from the daily panel (last session of each calendar month in the window). Drop stocks with NaN in any needed month-end close. Use the 10% cut-off as floor(n*0.1), at least 1 name per side. The 700-session window covers about 18 months plus margin.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review quarterly-cycle-seasonal-ls-johnson-2019 --match yes` (or `--match no --note "..."`)
