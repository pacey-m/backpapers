# Commodity Futures Momentum Quintile Long-Short (`commodity-momentum-fuertes-2015`)

- Outcome: **published** on 2027-01-01 (AI-generated, unverified)
- Paper: Commodity Strategies Based on Momentum, Term Structure, and Idiosyncratic Volatility (Ana-María Fuertes, Joëlle Miffre, Adrián Fernández-Pérez, 2015). https://doi.org/10.1002/fut.21656
- Found by: openalex (`doi:10.1002/fut.21656#commodity-futures-momentum-quintile-long-short`); text used: full text (https://openaccess.city.ac.uk/id/eprint/6418/1/JFM_SSRN_13Jan2014.pdf), read in memory, references and proofs removed (6,816 characters)
- One of several strategies in this paper: Commodity Futures Momentum Quintile Long-Short: Each month, buy the fifth of commodity futures with the best past return and short the fifth with the worst, over ranking periods of 1, 3, 6 and 12 months, equal-weighted, fully collateralised and held one month.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines and tests a monthly long-short momentum quintile strategy on commodity futures that needs only futures prices. We have 21 of its 27 markets, so the authors' rule can be built in full on most of their universe.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.3788, annual return: 0.0485, annual vol: 0.127
- Where: Table 2, Momentum, 'Average' column (Panels A and C), February 1985 to August 2011, gross excess returns. These are averages of the statistics of the R = 1, 3, 6 and 12 portfolios, not the statistics of the combined portfolio. The return is the annualised arithmetic mean.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2, Data); our own choice: The 21-market subset, the front contract by open interest and month-end decision on the last session.
- Rule 2: found in the paper (Section 3.2); our own choice: Compounded return and the full-window data requirement.
- Rule 3: found in the paper (Section 3.2); our own choice: Rounding the number per side to the nearest integer.
- Rule 4: found in the paper (Section 3.2)
- Rule 5: found in the paper (Section 4.1, discussion of Figure 1)
- Rule 6: found in the paper (Section 3.2)

## Notes from extraction to coding
Take month-end closes from the daily back-adjusted series and compute return = close[month-end t] / close[month-end t-R] - 1 using ratios only. The first decision needs 12 completed month-ends before it for the R=12 leg; the history available from 2015 covers this. If a commodity lacks data for a given R, leave it out of that R's ranking only. Break ties deterministically, for example by ticker order. Gross exposure is at most 1. Do not use roll yields or volatility here.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review commodity-momentum-fuertes-2015 --match yes` (or `--match no --note "..."`)
