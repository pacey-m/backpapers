# Last-30-Minute Continuation of the Day's Move on SPY (`late-day-continuation-spy-trainor-2010`)

- Outcome: **published** on 2026-12-21 (AI-generated, unverified)
- Paper: Do Leveraged ETFs Increase Volatility (William J. Trainor, 2010). https://doi.org/10.4236/ti.2010.13026
- Found by: openalex (`doi:10.4236/ti.2010.13026`); text used: open-access PDF (http://www.scirp.org/journal/PaperDownload.aspx?paperID=2498), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper is mainly descriptive, but it documents testable intraday patterns in the S&P 500: continuation of the day's direction into the last 30 minutes, and next-open reversal after that move. Both can be traded on SPY with intraday bars.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Open price = the 09:30 bar's open of the same day. If using 30-minute bars, the 15:30 decision uses the close of the 15:00-15:30 bar. Skip half-day sessions, or use the close-based exit where the session ends early.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review late-day-continuation-spy-trainor-2010 --match yes` (or `--match no --note "..."`)
