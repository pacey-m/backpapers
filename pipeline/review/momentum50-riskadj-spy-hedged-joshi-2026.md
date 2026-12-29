# Momentum 50 (BSE 500 construction) (`momentum50-riskadj-spy-hedged-joshi-2026`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: Nifty500 Momentum 50 versus BSE 500 Momentum 50 – a comparative study (Joshi Ajay, 2026). https://doi.org/10.5281/zenodo.25487788
- Found by: openalex (`doi:10.5281/zenodo.25487788`); text used: full text (https://zenodo.org/records/25487789/files/NSE-BSE-Momentum-Factor-Comparative-Study-v1.pdf), read in memory
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The note's momentum indices are long-only, price-based stock selections from a 500-stock universe, so they can be tested on S&P 500 members. The authors shortlist the BSE 500 Momentum 50 construction (12-month signal, quarterly review).

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.613, annual return: 0.1859, annual vol: 0.2151
- Where: Sharpe: Table 8.3, p. 25, BSE momentum row (excess over Indian 91-day T-bill yields). Return (CAGR) and volatility: Table 8.1, p. 24, BSE momentum row. All cover the long-only BSE 500 Momentum 50 total return index from 1 August 2006 to 15 December 2026, gross of costs and mostly backtested.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Table 2.1, p. 7 (Scheduled reviews row)); our own choice: Month-end decision date, trading at the next close, and forming the first portfolio in any month.
- Rule 2: found in the paper (Table 2.1, p. 7 (Stock-level risk measure row)); our own choice: Skipping the most recent month and requiring a complete price history.
- Rule 3: found in the paper (Table 2.1, p. 7 (Signal row)); our own choice: Z-score limits of plus or minus 3 and the score transformation.
- Rule 4: found in the paper (Table 2.1, p. 7 (Rank buffer row))
- Rule 5: found in the paper (Table 2.1 and the note below it, p. 7 (Weighting and stock cap)); our own choice: Dropping free-float market capitalisation from the weights and the method of redistributing capped excess.
- Rule 6: found in the paper (Disclaimer, p. 2)

## What a second reading of the paper found
Sent back for correction before the code was written.

- The rules short SPY at -100% of NAV against the longs (200% gross). The paper's strategy is the long-only Momentum 50 index; the parent is only a benchmark for measuring returns, alpha and beta, never a short position. Hold the 50 stocks long at 100% of NAV, with no SPY hedge. (the paper: "Momentum remains equity exposure and can suffer large losses or lag")

## Notes from extraction to coding
Take month-end closes as the last session of each calendar month. The window runs from the month-end 13 months back (M-13) to the month-end 1 month back (M-1), and daily returns are those after the M-13 close up to and including the M-1 close. Do not forward-fill over missing history, and exclude stocks with zero or undefined standard deviation or no price on the decision date. Incumbents are the names with a positive current weight that are still members and eligible. A held stock that has left the index is dropped at the next review. On the first call with no holdings (any month), build the portfolio with no incumbents; step 4 then gives simply the top 50. Break rank ties by ticker name. If fewer than 50 stocks are eligible, hold those available under the 4% cap and leave any remainder in cash.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review momentum50-riskadj-spy-hedged-joshi-2026 --match yes` (or `--match no --note "..."`)
