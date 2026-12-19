# Bitcoin Long in February, March and October (`btc-feb-mar-oct-months-hamurcu-2022`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Examining The Existence Of Day-Of-Week And Month-Of-Year Anomalies In Bitcoin (Çağrı Hamurcu, 2022). https://doi.org/10.53306/klujfeas.1062270
- Found by: openalex (`doi:10.53306/klujfeas.1062270#bitcoin-long-in-february-march-and-october`); text used: open-access PDF (https://dergipark.org.tr/en/download/article-file/2209725), read in memory
- One of several strategies in this paper: Bitcoin long in February, March and October: On BTC-USD, daily rebalance: hold long during the calendar months February, March and October (the months with significantly positive mean-return dummies in the paper's full sample), and stay in cash in the other months. A monthly calendar signal with a much longer holding horizon than the Monday rule.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's full-sample mean-equation dummies show significantly positive Bitcoin returns in February, March and October. A long-only calendar-month rule on BTC-USD is directly testable with daily crypto data and differs from the Monday rule in signal and holding horizon.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Rule 2 is the authoritative one: on decision date t, target weight 1.0 if date t's next calendar day (t+1) falls in February, March or October, else 0. Fills occur at the close of t+1, so the position effectively captures returns from the close of the first day of the month onward through the close of the last day plus one day lag; disregard rules 3 and 4 wording if they conflict. Simplest consistent implementation: weight(t) = 1 if month(t) in {2,3,10}, else 0 (decision at the close of day t, filled at the close of t+1). Use this simple form. Daily rebalance, weights 0 or 1.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review btc-feb-mar-oct-months-hamurcu-2022 --match yes` (or `--match no --note "..."`)
