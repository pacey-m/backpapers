# Monday Effect in Emerging-Market ETF (Pakistan Day-of-Week Anomaly) (`weekday-monday-eem-jebran-2017`)

- Outcome: **published** on 2026-12-18 (AI-generated, unverified)
- Paper: Examining anomalies in Islamic equity market of Pakistan (Khalil Jebran, Shihua Chen, 2017). https://doi.org/10.1080/20430795.2017.1289455
- Found by: openalex (`doi:10.1080/20430795.2017.1289455#day-of-week-effect-on-frontier-market-etf`); text used: abstract only (no open full text)
- One of several strategies in this paper: Day-of-week effect on frontier-market ETF: Long the iShares MSCI Frontier ETF (FM) only on the weekday(s) with historically positive returns (e.g., hold from Monday close through Wednesday close or similar), daily rebalance; weekday choice assumed from the abstract.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract reports a significant day-of-week effect in Pakistan's Islamic equity index. This can be tested as a weekday-timing rule on a liquid emerging-market ETF using daily closes. The weekday is not stated in the abstract, so it is assumed. The ticker problem is fixed by replacing FM, which has no Yahoo data, with EEM.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Decision at session d: weight 1.0 if d is the second-to-last session of its calendar week, else 0. Fill is at the next session's close, so the held window is Friday close to Monday close. EEM has traded since 2003, so history is sufficient. No warm-up is needed.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review weekday-monday-eem-jebran-2017 --match yes` (or `--match no --note "..."`)
