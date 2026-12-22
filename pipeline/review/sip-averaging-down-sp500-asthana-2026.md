# Systematic Averaging Down into S&P 500 Drawdown Stocks (`sip-averaging-down-sp500-asthana-2026`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Systematic Investment Averaging Strategy for Loss Recovery in Concentrated Equity Positions (Somil Asthana, 2026). https://doi.org/10.38124/ijisrt/26feb698
- Found by: openalex (`doi:10.38124/ijisrt/26feb698`); text used: open-access PDF (https://www.ijisrt.com/assets/upload/files/IJISRT26FEB698.pdf), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper only gives two single-stock case studies, but its mechanical rule (average down monthly into a stock that is more than 20% below its high, exit when price is back above average cost) can be run on point-in-time S&P 500 members using daily closes. The test is a loose proxy because the investor's original entry is not observable.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Keep per-stock state (units, total cost, months held) in a dict across calls, since the engine only gives entry date and price. Units are measured as fraction-of-NAV-at-purchase divided by price; the target weight is units times the current price, capped at 5%. Without a prior state the first decision just evaluates entry candidates. Drop stocks absent from the current members' columns. Skip candidates with NaN prices.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review sip-averaging-down-sp500-asthana-2026 --match yes` (or `--match no --note "..."`)
