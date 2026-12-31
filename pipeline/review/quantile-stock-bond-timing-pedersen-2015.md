# Quantile-Regression Distribution Timing of Stocks and Bonds (`quantile-stock-bond-timing-pedersen-2015`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: Predictable Return Distributions (Thomas Quistgaard Pedersen, 2015). https://doi.org/10.1002/for.2323
- Found by: openalex (`doi:10.1002/for.2323`); text used: full text (https://pure.au.dk/ws/files/21591975/rp10_38.pdf), read in memory, references and proofs removed (7,430 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's trading application is a monthly power-utility allocation to the S&P 500, 5-year Treasuries and cash, using return distributions forecast by quantile regression. One of its state variables, monthly stock variance, can be computed exactly from daily prices; the earlier median-sign timing rule is not the authors' strategy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 6.1, Optimal portfolio choice); our own choice: The 50/50 split between the stock and bond portfolios, and the ETFs used.
- Rule 2: found in the paper (Section 3, Data); our own choice: Choosing stock variance among the paper's state variables.
- Rule 3: found in the paper (Section 3, Data); our own choice: Using ^IRX divided by 12 as the monthly rate.
- Rule 4: found in the paper (Section 4.2, Out-of-sample forecasts); our own choice: The window limited to the available history and the minimum of 24 pairs.
- Rule 5: found in the paper (Section 2.1, Univariate quantile regression models)
- Rule 6: found in the paper (Section 6.1, Optimal portfolio choice)
- Rule 7: found in the paper (Section 6.1, Optimal portfolio choice); our own choice: Using risk aversion 1 and the tie-break.
- Rule 8: found in the paper (Section 6.1, Optimal portfolio choice); our own choice: The half weighting of each portfolio.

## Notes from extraction to coding
Quantile regression with an intercept and one regressor has an exact solution through two observations. For each tau, loop over all pairs of observations with distinct x, compute the line, and keep the one with the smallest total check loss. Also include the flat lines (b=0, a = each y). On ties within 1e-12, keep the first found, in chronological order. This is deterministic and needs only numpy. Do not sort or repair crossing quantiles; use them as they are.

Month handling: drop the first calendar month in the history window if it may be partial, meaning any month without a prior month's last close. The decision date is a month-end, so the current month is complete and supplies the forecast x; it has no y yet. Forward-fill ^IRX and ^GSPC gaps. A slightly negative ^IRX value may be used as it is.

If 1 + w*q + Rf <= 0 for any quantile, that w is not allowed. Each asset is solved independently with the same x.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review quantile-stock-bond-timing-pedersen-2015 --match yes` (or `--match no --note "..."`)
