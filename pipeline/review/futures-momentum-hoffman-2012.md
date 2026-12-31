# Cross-Sectional 12-1 Month Momentum across Futures Markets (`futures-momentum-hoffman-2012`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: Stock return anomalies: Evidence from the Johannesburg Stock Exchange (Alwyn Jakobus Hoffman, 2012). https://doi.org/10.1080/10293523.2012.11082542
- Found by: openalex (`doi:10.1080/10293523.2012.11082542#cross-sectional-momentum-across-futures-markets`); text used: full text (https://repository.nwu.ac.za/bitstream/10394/10773/1/2-12Stockreturnanomalies%20iaj-75-no-2-hoffman-final.pdf), read in memory, references and proofs removed (4,540 characters)
- One of several strategies in this paper: Cross-sectional momentum across futures markets: Each month, rank equity-index, Treasury, energy, metal, grain, livestock and currency futures (ES=F, NQ=F, ZN=F, ZB=F, CL=F, NG=F, GC=F, HG=F, ZC=F, ZS=F, ZW=F, LE=F, HE=F, 6E=F, 6J=F, 6B=F, 6A=F) by their return from twelve months ago to one month ago. Go long the top fifth and short the bottom fifth with equal weights for one month.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper sorts JSE shares into quintiles on their return from 12 months to 1 month ago and compares the top and bottom groups over the next month. It has no futures test, but this entry applies that price-only rule unchanged to another market, futures across asset classes.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: our own choice: The whole universe of 17 futures; the paper uses JSE shares.
- Rule 2: found in the paper (Section 3.2, Defining the indicators, item 7); our own choice: Use of month-end closes and dropping markets without both prices.
- Rule 3: found in the paper (Section 3.5, Evaluating predictors based on sorted returns); our own choice: Rounding of the group size.
- Rule 4: found in the paper (Section 3.5, hedged portfolio returns)
- Rule 5: found in the paper (Section 3.5, aggregate return formulae); our own choice: Choosing equal weights and 100% of NAV per side.
- Rule 6: found in the paper (Section 3.5, Evaluating predictors based on sorted returns)

## What a second reading of the paper found
Sent back for correction before the code was written.

- The rules rank 17 equity-index, Treasury, commodity and currency futures. The paper has no futures or cross-asset momentum; it sorts listed shares only. US stocks are available, so run the 12-to-1-month quintile long-short on S&P 500 members (closest to the paper's Big stocks), equal weighted, instead of futures. (the paper: "including as far as possible all stocks that were listed on the JSE")

## Notes from extraction to coding
Take month-end closes by resampling the price history to the last available session of each calendar month; the current decision date is month t. P(t-1) is the previous month-end and P(t-12) is the month-end 11 months before that, so at least 13 month-end observations are needed. Use ratios only, because the prices are back-adjusted. Forward-fill a missing close within a month. n = int(round(N_eligible / 5)). If n is less than 1, hold nothing. Each long gets +1/n and each short -1/n. Break ties deterministically by instrument order (stable sort).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review futures-momentum-hoffman-2012 --match yes` (or `--match no --note "..."`)
