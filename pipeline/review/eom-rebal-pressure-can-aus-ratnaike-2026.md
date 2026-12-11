# Month-End Rebalancing Pressure and Reversal in Canada and Australia (`eom-rebal-pressure-can-aus-ratnaike-2026`)

- Outcome: **published** on 2026-12-11 (AI-generated, unverified)
- Paper: Do Local Rebalancing Signals Predict Equity Returns? Evidence from Canada and Australia (Yasanji Ratnaike, 2026). https://doi.org/10.2139/ssrn.7771500
- Found by: ssrn (`doi:10.2139/ssrn.7771500#month-end-rebalancing-pressure-canada-australia`); text used: abstract only (no open full text)
- One of several strategies in this paper: Month-end rebalancing pressure (Canada/Australia): Near each month-end, trade each country's local equity-minus-bond spread against its month-to-date equity-minus-bond return, since calendar rebalancers must sell the winner. Uses XIU.TO/XBB.TO and STW.AX/IAF.AX, positioned over the last few sessions of the month and the first days of the next.
- Model: claude-opus-5-5
- Decision: replicate. The month-end signal only needs daily closes of local equity and bond ETFs in Canada and Australia, so it can be tested directly. It is a calendar trade held for a few sessions around each month-end, which is a different signal and horizon from the library's daily Threshold-signal entry.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
To know whether today is L4 or L1, the code needs to know how many sessions remain in the month. Count future weekdays in the current calendar month, excluding the NYSE holidays known from the engine calendar if it is available. If it is not, use pandas business days and accept that a holiday can occasionally shift the timing by one session. Take the 'previous month's last session' close as the last available close dated in the previous calendar month. If any of the four tickers has a missing close on a signal day, set that country's s to 0, or forward-fill the last close if that is available. On the first decisions before a full prior month-end exists, return no change. When a new month starts while the reversal position is open, keep it until F2 issues the exit.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review eom-rebal-pressure-can-aus-ratnaike-2026 --match yes` (or `--match no --note "..."`)
