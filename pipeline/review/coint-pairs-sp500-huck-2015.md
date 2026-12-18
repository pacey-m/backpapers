# Cointegration Pairs Trading on S&P 500 Stocks (`coint-pairs-sp500-huck-2015`)

- Outcome: **published** on 2026-12-18 (AI-generated, unverified)
- Paper: Pairs trading: does volatility timing matter? (Nicolas Huck, 2015). https://doi.org/10.1080/00036846.2015.1068923
- Found by: openalex (`doi:10.1080/00036846.2015.1068923`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a dollar-neutral pairs trading system on S&P 500 stocks with cointegration-based pair selection, which can be built from daily adjusted closes of point-in-time index members. The details are not in the abstract, so they are filled with the standard choices from the pairs-trading literature.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Vectorise pair SSD with numpy over about 500 stocks (use matrix identities: SSD = sum a^2 + sum b^2 - 2 a.b). Keep state (pairs, positions) between calls; the function only sees about 700 sessions, so the window of 252 is fine. Detect a formation date as the first session of a new Jan/Jul month relative to the previous call's date. Test the pair's z only on days after formation. If a pair is stopped out or exited, flat until next formation (stop) or re-entry allowed after exit at zero.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review coint-pairs-sp500-huck-2015 --match yes` (or `--match no --note "..."`)
