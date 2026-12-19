# Market-Implied Macro Dashboard: Equity vs Treasury Tilt (`macro-dashboard-taa-clewell-2017`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Macroeconomic Dashboards for Tactical Asset Allocation (David Clewell, Chris Faulkner-MacDonagh, David Giroux, Sébastien Page, Charles Shriver, 2017). https://doi.org/10.3905/jpm.2018.44.2.050
- Found by: openalex (`doi:10.3905/jpm.2018.44.2.050`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper describes macro dashboards for discretionary tactical allocation, and the abstract gives no rules. A price-only proxy dashboard of market-implied macro indicators (credit, cyclicals, inflation, metals, dollar) can be tested as an equity-versus-Treasury tilt.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use month-end closes of the daily series; the 63-session change is the ratio's value now divided by its value 63 sessions earlier, minus 1. For UUP the vote is +1 when the change is below 0. If any indicator lacks history, skip the decision. Never trade the signal-only tickers (weights 0).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review macro-dashboard-taa-clewell-2017 --match yes` (or `--match no --note "..."`)
