# Semi-Monthly Effect on Nasdaq-100 Futures (First Half of Month Long) (`semimonthly-nq-garg-2010`)

- Outcome: **published** on 2026-12-18 (AI-generated, unverified)
- Paper: Seasonal Anomalies in Stock Returns: A Study of Developed and Emerging Markets (Ashish Kumar Garg, Bhag Singh Bodla, Sangeeta Chhabra, 2010). https://doi.org/10.1177/ims.2010.1.2.165
- Found by: openalex (`doi:10.1177/ims.2010.1.2.165#semi-monthly-effect-on-nasdaq-futures`); text used: abstract only (no open full text)
- One of several strategies in this paper: Semi-monthly effect on Nasdaq futures: Long NQ=F from the close of the last session of a month through the close of the 15th calendar day or the nearest prior session (first half of the month), flat in the second half; daily rebalancing.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The semi-monthly effect is a calendar rule that can be tested directly on Nasdaq-100 E-mini futures (NQ=F) with daily prices. It uses a different instrument from the existing ES entry, so it is not a near-copy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Compute the month-end and window-end sessions from the NQ=F index dates. On each date, the target weight is 1 if the date is the month's last session, or if it falls in the next month before that month's window-end session. Otherwise it is 0. Return the weight explicitly each day. With the roughly 700-session history, no warm-up is needed beyond the dates themselves.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review semimonthly-nq-garg-2010 --match yes` (or `--match no --note "..."`)
