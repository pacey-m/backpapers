# 10-Day Moving Average Timing on the S&P 500 (`sma10-timing-parveen-kumar-2026`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: Backtest Validator: a test battery for killing false positives in trading-signal research (Naresh Kumar Parveen Kumar, 2026). https://doi.org/10.5281/zenodo.25536055
- Found by: openalex (`doi:10.5281/zenodo.25536055#10-day-moving-average-timing`); text used: full text (https://zenodo.org/records/25536056/files/backtest-validator-paper.pdf), read in memory, references and proofs removed (2,787 characters)
- One of several strategies in this paper: 10-day moving average timing: The winner of the paper's 912-rule search: long the S&P 500 (SPY) when it closes above its 10-day simple moving average, otherwise cash; decided daily.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The rule needs only SPY prices, with BIL standing in for the paper's T-bill cash, and the paper states it clearly. It shares the moving-average idea with the library's 200-day entry, but holds positions for days rather than months and uses no volatility sizing, so its trading path is clearly different.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2.1, Data, timing and costs); our own choice: Deciding one minute before the close so the fill is at the close
- Rule 2: found in the paper (Section 4.2, Data mining); our own choice: Simple average including the current day; price one minute before the close standing in for the close
- Rule 3: found in the paper (Section 4.2, Data mining); our own choice: Weight of 100% of NAV
- Rule 4: found in the paper (Section 2.1, Data, timing and costs); our own choice: BIL as the T-bill holding; no short side; estimate of time out of the market
- Rule 5: our own choice: No volatility scaling, stop-loss or other filter

## What a second reading of the paper found
Sent back for correction before the code was written.

- The rules hold zero-interest cash when out of SPY, but the paper's cash is the 3-month T-bill. Nothing forces this, since T-bill ETFs are available. When SPY is at or below its average, hold 100% in a T-bill ETF such as BIL. (the paper: "the 3-month T-bill (FRED TB3MS, lagged one month) as cash")

## Notes from extraction to coding
Universe is SPY and BIL, intraday, with a single decision time of "close-1". The signal uses SPY only. The 9 earlier values are the official session closes (last regular-hours bar of each prior session, or daily bars); do not use earlier intraday prices in the average. Keep all 10 prices on the same adjustment basis. Early-close days use their own close-1. If fewer than 9 prior closes are available, hold 100% BIL. A tie (price equal to the average) means BIL. If the target equals the current position, returning no change is fine. BIL may have no trade in a given minute; it is never needed for the signal.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review sma10-timing-parveen-kumar-2026 --match yes` (or `--match no --note "..."`)
