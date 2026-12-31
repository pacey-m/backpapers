# Quantile-Forecast Timing of Commodity Futures with Realised Variance (`quantile-commodity-timing-pedersen-2015`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: Predictable Return Distributions (Thomas Quistgaard Pedersen, 2015). https://doi.org/10.1002/for.2323
- Found by: openalex (`doi:10.1002/for.2323#quantile-distribution-timing-on-commodity-futures`); text used: full text (https://pure.au.dk/ws/files/21591975/rp10_38.pdf), read in memory, references and proofs removed (7,430 characters)
- One of several strategies in this paper: Quantile-distribution timing on commodity futures: Monthly, for each of CL=F, NG=F, GC=F, HG=F, ZC=F, ZS=F, ZW=F and LE=F, forecast 11 quantiles of next month's return by quantile regression on that market's own monthly sum of squared daily returns, and hold the log-utility-optimal long weight between 0 and 1, with equal capital per market.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's portfolio study defines a tradable rule: forecast the return quantiles from a state variable and hold the weight that maximises expected power utility. One of its state variables, the monthly sum of squared daily returns, can be computed for any futures market, so the authors' rule can be applied to commodity futures.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 6.1, Optimal portfolio choice); our own choice: Applying the rule to commodity futures
- Rule 2: found in the paper (Section 3, Data)
- Rule 3: found in the paper (Section 4.2, Out-of-sample forecasts); our own choice: Window limited by the engine's history; minimum of 24 pairs
- Rule 4: found in the paper (Section 2.1, Univariate quantile regression models); our own choice: No sorting of crossed quantiles
- Rule 5: found in the paper (Section 6.1, after the discretised optimisation formula)
- Rule 6: found in the paper (Section 6.1, Optimal portfolio choice); our own choice: Zero cash return, handling of ties and of non-positive wealth
- Rule 7: our own choice: Equal capital share of one eighth per market and the expected time out of the market

## Notes from extraction to coding
Treat each market separately. Take month-end as the last session of each calendar month in the history. Drop the first calendar month in the window, which may be partial and has no previous month-end. The later months give monthly x and y; pairs are (x[t], y[t+1]) for consecutive valid months, and the forecast uses x of the current month.

With one regressor plus a constant, an exact quantile-regression optimum passes through two observations. Enumerate all pairs (i, j) with x[i] != x[j], compute a and b, evaluate the check loss over all observations, and keep the minimum (first found on ties, in i<j order). This needs no iterative solver. Also handle the degenerate case where all x are equal by using b = 0 and the empirical quantile.

Skip NaN daily prices when computing returns. A market without a valid current-month x or enough pairs gets weight 0. The divisor stays 8 in every case.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review quantile-commodity-timing-pedersen-2015 --match yes` (or `--match no --note "..."`)
