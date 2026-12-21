# SPY Overnight Reversal After Late-Day Move (`overnight-reversal-late-day-spy-trainor-2010`)

- Outcome: **published** on 2026-12-21 (AI-generated, unverified)
- Paper: Do Leveraged ETFs Increase Volatility (William J. Trainor, 2010). https://doi.org/10.4236/ti.2010.13026
- Found by: openalex (`doi:10.4236/ti.2010.13026#overnight-reversal-after-late-day-move`); text used: open-access PDF (http://www.scirp.org/journal/PaperDownload.aspx?paperID=2498), read in memory
- One of several strategies in this paper: Overnight reversal after late-day move: Using SPY intraday: if the last 30 minutes (15:30 to close) return is negative, go long at the close and exit at the next day's open; if positive, go short at the close and exit at the next open. The paper reports a 54% chance of a higher open after a late-day fall and 61% of a lower open after a late-day rise in autumn 2008.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's late-day reversal test (fade the last-30-minute move of SPY, hold overnight) can be built from SPY intraday bars. It is a different signal and holding window from the main entry, which covers continuation into the close.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: The paper reports only reversal probabilities (54% higher open after a late-day fall; 61% lower open after a late-day rise in Aug-Nov 2008), not Sharpe ratios.

## Notes from extraction to coding
Position is flat between the 09:30 exit and the 15:59 entry. If the 15:30 bar is missing (early-close days), do nothing. The exit at 09:30 must occur even if the 15:59 signal is skipped on that day. Weekend and holiday gaps are held through normally.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: interface: decision time 09:30 is outside 09:31-16:00 (regular trading hours, US Eastern)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review overnight-reversal-late-day-spy-trainor-2010 --match yes` (or `--match no --note "..."`)
