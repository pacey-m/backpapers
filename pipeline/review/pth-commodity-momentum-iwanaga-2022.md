# Price-to-High Commodity Futures Momentum (`pth-commodity-momentum-iwanaga-2022`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Commodity momentum decomposition (Yasuhiro Iwanaga, Ryuta Sakemoto, 2022). https://doi.org/10.1002/fut.22382
- Found by: openalex (`doi:10.1002/fut.22382#price-to-high-commodity-momentum-pth`); text used: full text (https://ousar.lib.okayama-u.ac.jp/files/public/6/63990/20241002090955626670/fulltext20221017-5.pdf), read in memory, references and proofs removed (11,607 characters)
- One of several strategies in this paper: Price-to-high commodity momentum (PTH): Each month, sort the same commodity futures on PTH, the log ratio of the month-end t-2 price to the highest price over months t-12 to t-2. Go long the top tercile and short the bottom tercile, equal-weighted, for one month; its reported correlation with HTP is only 0.33.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines and tests a monthly long-short tercile portfolio on the price-to-high signal, which can be built as a loose copy on 21 of its 27 commodity futures using back-adjusted prices. Its signal (distance below the formation-window high) differs from the high-to-price entry already in the library, with a reported return correlation of 0.33.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.25, annual return: 0.0446, annual vol: 0.1796
- Where: Table 1, PTH column: equal-weighted tercile long-short portfolio, 27 commodity futures, January 1986 to December 2021, excess returns before costs.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2, Data); our own choice: Only the 21 markets available to the engine; back-adjusted front contract instead of unadjusted nearest contract.
- Rule 2: found in the paper (Section 2, Data)
- Rule 3: found in the paper (Section 3, Methodology)
- Rule 4: found in the paper (Section 2, Data; Section 3, before equation (5))
- Rule 5: found in the paper (Section 3, equation (5) and footnote 8); our own choice: Back-adjusted prices stand in for the paper's unadjusted nearest-contract prices.
- Rule 6: found in the paper (Section 2, Data); our own choice: The eligibility requirement of a full formation window.
- Rule 7: found in the paper (Section 3, Methodology); our own choice: Rounding of the tercile size and tie-breaking.
- Rule 8: found in the paper (Section 3, Methodology)
- Rule 9: found in the paper (Section 3, Methodology)

## What a second reading of the paper found
Sent back for correction before the code was written.

- The rules take the high from daily closes and call this their choice, saying the paper is silent. Section 2 says monthly portfolios are built from end-of-month prices. The high should be the maximum of the 11 month-end closes from m-11 to m-1. (the paper: "We employ the end-of-month prices to construct monthly portfolios.")
- The rules compute PTH on back-adjusted prices by preference. The paper's signal is a ratio of raw nearest-to-maturity contract prices, and it acknowledges that the maturities differ. Use unadjusted front-contract month-end prices for the signal, keeping roll-adjusted returns for profit and loss. (the paper: "are the prices on the nearest-to-maturity contract, while the maturity date")

## Notes from extraction to coding
Resample each market's daily back-adjusted closes to the last available close of each calendar month. At a decision on the last session of month m, take the 11 month-end values for months m-11 through m-1 (exclude month m). The numerator is the m-1 value and the high is the maximum of the 11 values, including the m-1 value, so PTH <= 0. Several markets can have PTH exactly 0, possibly more than k, so the sort must be deterministic: sort by (-PTH, ticker), take the first k as longs and the last k as shorts. With all 21 markets eligible, k = 7. If k = 0, hold cash. Use only ratios of the back-adjusted prices. Do not forward-fill a market into months where it has no data.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review pth-commodity-momentum-iwanaga-2022 --match yes` (or `--match no --note "..."`)
