# Turn-of-Month in Emerging Market Equities (EEM) (`tom-eem-jebran-2017`)

- Outcome: **published** on 2026-12-18 (AI-generated, unverified)
- Paper: Examining anomalies in Islamic equity market of Pakistan (Khalil Jebran, Shihua Chen, 2017). https://doi.org/10.1080/20430795.2017.1289455
- Found by: openalex (`doi:10.1080/20430795.2017.1289455#turn-of-month-on-em-equity-futures-like-etf`); text used: abstract only (no open full text)
- One of several strategies in this paper: Turn-of-month on EM equity futures-like ETF: Long EEM from the last session of the month through the third session of the next month, cash otherwise, daily rebalance.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The turn-of-month effect can be tested with daily closes of an emerging-market equity ETF (EEM). It uses a different instrument from the other turn-of-month entries in the library, so it is not a near-copy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Compute month position from the NYSE session index of the price data. The last session of a month is the last session before the month changes. Since decisions execute at the next session's close, the target weight should be decided so the position is held from the last session's close through the third session's close: on the second-to-last session's decision the target is 1, and the target stays 1 through the decision of the 2nd session of the new month, then goes to 0 at the 3rd session's decision. Check that the realised holding covers the returns of sessions 1 to 3 of the new month. On a daily rebalance, the last session of the month cannot be known before the month ends. Using the next-session calendar from the index is acceptable only if it is derived from the NYSE calendar. Otherwise approximate with the last session being the date with at least 20 sessions since the previous month's last session.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review tom-eem-jebran-2017 --match yes` (or `--match no --note "..."`)
