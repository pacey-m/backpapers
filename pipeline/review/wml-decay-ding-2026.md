# US Stock Momentum: Winners Minus Losers (`wml-decay-ding-2026`)

- Outcome: **published** on 2027-01-01 (AI-generated, unverified)
- Paper: Post-Publication Decay of Classic Asset-Pricing Factors: An Updated International Replication through 2026 (铭扬 丁, 2026). https://doi.org/10.5281/zenodo.24852975
- Found by: openalex (`doi:10.5281/zenodo.24852975#cross-asset-futures-momentum-12-1-long-short`); text used: full text (https://zenodo.org/records/24852976/files/manuscript.pdf), read in memory, references and proofs removed (2,225 characters)
- One of several strategies in this paper: Cross-Asset Futures Momentum (12-1, Long-Short): Each month, rank commodity, Treasury and currency futures (for example CL=F, NG=F, GC=F, HG=F, ZC=F, ZS=F, ZW=F, LE=F, ZN=F, ZB=F, 6E=F, 6J=F, 6B=F, 6A=F) by their 12-month return skipping the latest month, then buy the top 30% and short the bottom 30% in equal weights.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The second reader is right that the paper has no futures strategy: its momentum strategy is the Kenneth French winners-minus-losers (WML) factor on stocks, so the entry is rebuilt on S&P 500 members. The paper names the factor without defining it, so the standard French signal and breakpoints are assumed and confidence is low.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: 0.0147, annual vol: None
- Where: Table 3, US column, WML row: annualised arithmetic mean (monthly mean times 12) for 2016-2026, gross of costs, on the Kenneth French factor. No Sharpe ratio is shown for it.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 4, Results (summary in the Abstract)); our own choice: Restricting the US universe to S&P 500 members
- Rule 2: found in the paper (Abstract, p. 1); our own choice: The 12-2 formation window; the paper only names the momentum factor
- Rule 3: found in the paper (Section 1, Introduction); our own choice: The 30% breakpoints and rounding; the paper does not state them
- Rule 4: found in the paper (Section 1, Introduction); our own choice: Equal weights within each side and 100% of NAV per side
- Rule 5: found in the paper (Section 2, Data); our own choice: Month-end rebalancing and no overlays follow the standard factor; the paper only uses monthly returns

## What a second reading of the paper found
Sent back for correction before the code was written.

- The paper contains no futures or cross-asset momentum strategy, main or side. It only measures decay of Kenneth French stock factors, including equity WML. The entry should be dropped, or rebuilt as stock winners-minus-losers momentum, for example on S&P 500 members.

## Notes from extraction to coding
Take month-end closes as the last available close in each calendar month up to the decision date. With month-end series m, momentum = m.iloc[-2] / m.iloc[-13] - 1, which needs at least 13 month-end observations. The current month-end close is not used in the signal. Exclude a stock if either signal price is missing or it has no price on the decision date; do not forward-fill across missing data. Use n = int(0.3*N + 0.5). If n < 1, hold nothing. Break ties deterministically by ticker order. Gross exposure is exactly 2, so guard against floating-point sums slightly above 2.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review wml-decay-ding-2026 --match yes` (or `--match no --note "..."`)
