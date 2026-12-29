# Statistical Arbitrage: Sector-Hedged Residual Reversal in S&P 500 Stocks (`stat-arb-elangovan-2026`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: Predictable but Not Tradeable: A Pre-Registered Test of Retail Trading Strategies on US Stocks, Futures and Options, 2016–2026 (Shanmugam Elangovan, 2026). https://doi.org/10.5281/zenodo.25451118
- Found by: openalex (`doi:10.5281/zenodo.25451118#statistical-arbitrage-on-us-stocks`); text used: full text (https://zenodo.org/records/25451119/files/Predictable_but_Not_Tradeable.pdf), read in memory, references and proofs removed (948 characters)
- One of several strategies in this paper: Statistical arbitrage on US stocks: A market-neutral multi-day strategy that buys stocks which have fallen unusually relative to their peers and shorts those which have risen unusually, on S&P 500 members with daily rebalancing. The paper's text does not give the detailed rule.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper reports a multi-day statistical arbitrage test on stocks but does not print its rule, which sits in a separate file (SWING_33) not included in the text. It can be tested on S&P 500 stocks by filling the rule with the standard Avellaneda-Lee residual reversal method plus the paper's $5 price filter, so confidence is low.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.79, annual return: None, annual vol: None
- Where: Section 5, 'Closest calls': development-period (2016-2023) Sharpe of the author's statistical arbitrage test, which turned negative in every holdout year (2024 to Nov 2026). The author's rule is not printed, so it may differ substantially from ours.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 5, Table 1); our own choice: The whole method: daily run on S&P 500 members and the 253-session eligibility rule. The paper only names the test and shows its results.
- Rule 2: our own choice: Sector ETF assignment by correlation.
- Rule 3: our own choice: 60-session regression and cumulative residual.
- Rule 4: our own choice: AR(1) fit and mean-reversion speed filter.
- Rule 5: our own choice: Score definition.
- Rule 6: our own choice: Exit thresholds and the absence of stops.
- Rule 7: found in the paper (Section 10, Limitations, 'Price filter'); our own choice: Entry thresholds, position limits, ranking by score and applying the $5 filter to new entries only. The paper states only the $5 price filter and that it used adjusted prices.
- Rule 8: our own choice: Position size, ETF hedge and gross cap.
- Rule 9: our own choice: Trade only on entry or exit days.

## What a second reading of the paper found
Sent back for correction before the code was written.

- Eligibility requires only 253 valid closes. The paper says its stock tests, including the swing tests, applied a 'price above $5' filter. Add it: open positions only in stocks whose close is above $5 (likely rarely binding for S&P 500 members). (the paper: ""price above $5" filter in the stock tests used split- and dividend-adjusted prices")

## Notes from extraction to coding
Use the last 253 closes to get 252 returns for the sector assignment, and the last 60 of those returns for the regression and beta. Vectorise the regressions across stocks. var(noise) is the mean squared AR residual with ddof=2. Skip stocks with zero residual variance. mbar is taken over all stocks passing the b filter, whether or not held or above $5. The $5 filter applies only to new entries: a held position is not closed because its price falls to $5 or below. Open positions are the non-zero stock weights currently held; the ETF weights are hedges only and are recomputed from those stocks. Apply exits first, then fill free places. A stock closed on a session is not reopened on the same session. A held stock whose weight has drifted keeps its sign and is reset to 2% only when some trade occurs. With no positions and no candidates on the first call, return no change or all zeros.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review stat-arb-elangovan-2026 --match yes` (or `--match no --note "..."`)
