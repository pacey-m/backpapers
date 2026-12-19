# Turn-of-Month on US Equity Index Futures (Last Day to Third Day) (`tom-us-index-futures-rossi-2018`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Efficient Market Hypothesis And Stock Market Anomalies: Empirical Evidence In Four European Countries (Matteo Rossi, Ardi Gunardi, 2018). https://doi.org/10.19030/jabr.v34i1.10111
- Found by: openalex (`doi:10.19030/jabr.v34i1.10111#turn-of-month-on-equity-index-futures`); text used: abstract only (open-access PDF unreadable or too short)
- One of several strategies in this paper: Turn-of-month on equity index futures: Hold long ES=F, NQ=F, RTY=F and YM=F in equal weight from the close of the last session of each month to the close of the third session of the next month, and stay flat otherwise. Rebalance daily.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's turn-of-month calendar effect can be tested directly on US equity index futures (ES, NQ, RTY, YM), a different market and instrument set from the main European country-ETF entry. The abstract gives no turn-of-month window, so the window comes from the assignment.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Execution is at the next session's close. Entry is therefore decided on the second-to-last session of the month and fills at the last session's close. The position stays long through decisions on the last session and on session 1. The decision on session 2 sets weights to 0 and fills at session 3's close. Month membership is defined by NYSE sessions in the data. Return the target weights explicitly each day.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review tom-us-index-futures-rossi-2018 --match yes` (or `--match no --note "..."`)
