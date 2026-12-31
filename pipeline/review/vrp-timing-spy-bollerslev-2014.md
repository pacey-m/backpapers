# Global Equity Timing with the Variance Risk Premium (`vrp-timing-spy-bollerslev-2014`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: Stock Return Predictability and Variance Risk Premia: Statistical Inference and International Evidence (Tim Bollerslev, James Marrone, Lai Xu, Hao Zhou, 2014). https://doi.org/10.1017/s0022109014000453
- Found by: openalex (`doi:10.1017/s0022109014000453`); text used: full text (https://www.federalreserve.gov/pubs/feds/2011/201152/201152pap.pdf), read in memory, references and proofs removed (6,971 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The predictor (implied minus realized variance) can be computed from ^VIX and ^GSPC, and the markets studied have liquid US-listed country ETFs. The paper reports predictive regressions rather than a trading rule, so the conversion into positions is our choice.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: NOT found in the paper
- Rule 2: found in the paper (Section 3.1, Data and Summary Statistics); our own choice: Log returns and the division of squared VIX by 12 to express it in monthly units.
- Rule 3: found in the paper (Section 3.3, footnote 17); our own choice: Using the US premium as the proxy for the global one.
- Rule 4: our own choice: The whole threshold rule: 24-month trailing median.
- Rule 5: found in the paper (Introduction, panel regression results); our own choice: Overlapping four-month holding of monthly signals.
- Rule 6: our own choice: Equal weighting, long-or-cash positions, no leverage.

## What a second reading of the paper found
Sent back for correction before the code was written.

- The rules trade eight ETFs, adding the Netherlands (EWN) and Belgium (EWK) at 1/8 weight each. The paper studies only France, Germany, Japan, Switzerland, the UK and the US, and has no results for the other two. Trade SPY, EWQ, EWG, EWJ, EWL and EWU, each at E/6. (the paper: "our attention to the six major ﬁnancial markets of France, Germany,")

## Notes from extraction to coding
Build the monthly series from the daily history by calendar month, using the last available ^GSPC and ^VIX closes in each month. Forward-fill an isolated missing ^VIX value within the month. Discard the first month in the history window if it may be incomplete, since its realized variance would be truncated. Four signals with 24-month medians need 27 complete monthly premia, about 570 sessions. If fewer are available, return all zeros. The current decision date is the month-end of month m. If an ETF has no price on the decision date, keep its E/8 slice in cash.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review vrp-timing-spy-bollerslev-2014 --match yes` (or `--match no --note "..."`)
