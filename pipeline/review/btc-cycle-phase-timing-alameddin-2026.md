# Bitcoin Four-Year Cycle-Phase Timing (`btc-cycle-phase-timing-alameddin-2026`)

- Outcome: **published** on 2026-12-07 (AI-generated, unverified)
- Paper: A Rate-Cumulative Valuation Model for Bitcoin, with a Next-Cycle Forecast and an Out-of-Sample Backtest (C Alameddin, 2026). https://doi.org/10.5281/zenodo.24349247
- Found by: openalex (`doi:10.5281/zenodo.24349247#bitcoin-damped-four-year-cycle-phase-timing`); text used: open-access PDF (https://zenodo.org/records/24358810/files/A_Rate-Cumulative_Valuation_Model_for_Bitcoin_with_a_Next-Cycle_Forecast_and_an_Out-of-Sample_Backtest.pdf), read in memory
- One of several strategies in this paper: Bitcoin damped four-year cycle-phase timing: Calendar-only cycle factor V_n = 4 - 3.5*|sin(0.06955 n + 7.8)|^0.5, with month index n = 1 in January 2012 (period of about 45 months, peaks Nov 2013, Sep 2017, Jun 2021, Mar 2025, Dec 2028). Hold BTC-USD while V is rising from its trough toward its peak and stay in cash while it falls, rebalancing monthly. This is our derived rule: the paper does not test it as a trading strategy.
- Model: claude-opus-5-5
- Decision: replicate. The cycle factor V is a fixed function of the calendar month, so a timing rule on BTC-USD can be built from it with no data beyond daily BTC prices. It is distinct from the main entry, whose valuation base needs on-chain transaction volumes; here the signal is calendar-only.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use calendar months on the crypto (UTC daily) calendar; the month-end decision date is the last available session of each month. Compute n from the decision date's year and month: n = 12*(year-2012) + month. Use numpy sin in radians and sqrt of the absolute value. Compare V(n+1) with V(n) strictly; exact ties are practically impossible. Return weight 1.0 or 0.0 for BTC-USD at every month-end, even when unchanged. No warm-up lookback is needed.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review btc-cycle-phase-timing-alameddin-2026 --match yes` (or `--match no --note "..."`)
