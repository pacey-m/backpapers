# Weekly Commodity Futures Skewness Spread (`commodity-skew-weekly-chi-2025`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: News Sentiment and Commodity Futures Investing (Yeguang Chi, Lina El-Jahel, Thanh Vu, 2026). https://doi.org/10.2139/ssrn.7827262
- Found by: ssrn (`doi:10.2139/ssrn.7827262#commodity-futures-skewness-long-short-weekly`); text used: full text (https://openrepository.aut.ac.nz/server/api/core/bitstreams/90d2efd6-4b85-4c20-bdfe-4eca92cc321c/content), read in memory, references and proofs removed (4,526 characters)
- One of several strategies in this paper: Commodity futures skewness long-short (weekly): Each week, sort commodity futures into quartiles on the skewness of their returns over the past year, go long the lowest-skew quartile and short the highest, trade at the next Monday's close and hold for one week. The paper tests this in Table 3 on 24 commodities; our futures list covers 20 of them.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states and tests a weekly long-short quartile portfolio sorted on return skewness, which needs only futures prices and can be run on 20 of its 24 commodities. It uses a different signal from the paper's main news-sentiment entry.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.714, annual return: 0.14002, annual vol: None
- Where: Table 3, Skewness (inverted) Q4-Q1 portfolio after transaction costs, 24 commodity futures, weekly rebalancing, sample 1998-2021. Before costs the Sharpe ratio is 0.746 and the return 14.636%.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2.1, Commodity Futures Data); our own choice: Restricting to the 20 markets in our data and using our front-contract roll.
- Rule 2: found in the paper (Section 2.1.2, Benchmark Factors); our own choice: Daily returns, a trailing 252-session window, the moment formula and the minimum history requirement.
- Rule 3: found in the paper (Section 3.1, Univariate Sorting)
- Rule 4: found in the paper (Section 3.1, Univariate Sorting); our own choice: Equal weights, 100% of NAV per side, floor rounding of the quartile size and the 8-market minimum.
- Rule 5: found in the paper (Section 3.1, Univariate Sorting)

## Notes from extraction to coding
Compute returns with pct_change(fill_method=None) on the back-adjusted closes and take the last 252 rows up to and including the decision date. Drop NaNs per market before the moments and require at least 200 valid returns. Require also that the market's first valid price is at least 252 sessions before the decision date. Use population moments (ddof=0) and skip a market with zero variance. Break ties in the ranking by the order of the instrument list so the result is deterministic. Each long gets +1/k and each short -1/k, so gross exposure is 2. Every weekly call returns the full target weight vector, with zeros for markets not selected. The paper's inversion means low skew = long; do not flip it.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review commodity-skew-weekly-chi-2025 --match yes` (or `--match no --note "..."`)
