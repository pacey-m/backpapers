# Gross Profitability Decile Long-Short on S&P 500 Stocks (`gross-profitability-ls-chu-2020`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: The Causal Effect of Limits to Arbitrage on Asset Pricing Anomalies (Yongqiang Chu, David A. Hirshleifer, Liang Ma, 2020). https://doi.org/10.1111/jofi.12947
- Found by: openalex (`doi:10.1111/jofi.12947#gross-profitability-decile-long-short`); text used: full text (https://www.nber.org/papers/w24144.pdf), read in memory, references and proofs removed (6,944 characters)
- One of several strategies in this paper: Gross profitability decile long-short: Monthly, buy the S&P 500 decile with the highest (revenue minus cost of goods sold) over assets and short the lowest, using annual accounts from July of the following year and gross-return weights.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines and tests a gross profitability decile long-short, and company accounts for S&P 500 members are enough to compute it. It uses its own accounting signal with a slow annual update, so it differs from the momentum entry and from the combined portfolios.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2, end); our own choice: S&P 500 members replace the paper's NYSE/AMEX sample; not excluding financials follows from the paper stating no exclusion
- Rule 2: found in the paper (Section 3.3); our own choice: Taking the later of two fiscal year ends in one calendar year
- Rule 3: found in the paper (Section 3.2, Anomaly 2); our own choice: Fallback to reported gross profit and dropping stocks with missing or non-positive assets
- Rule 4: found in the paper (Section 3.3); our own choice: Dropping stocks that lack either month-end price
- Rule 5: found in the paper (Section 3.3); our own choice: Decile size rounding, tie breaking and holding cash if a decile is empty
- Rule 6: found in the paper (Section 3.3)
- Rule 7: found in the paper (Section 4.2, equation (1)); our own choice: Trading at the next session's close

## Notes from extraction to coding
Pick the fiscal year by the calendar year of its period end: decision month >= 6 gives Y-1, otherwise Y-2. Never fall back to another fiscal year when the required one is absent; drop the stock. Use only annual records, not quarterly ones, and take revenue, cogs, gross_profit and assets from the same period end. Use revenue - cogs when both exist, even if gross_profit is also reported. A zero or negative numerator is valid and stays in the ranking. The previous month-end is the last session of the prior calendar month in the price index. Rank only stocks that have both a valid signal and a valid R, then compute N. Sort deterministically (signal, then ticker). The first decision only needs one prior month-end price, so the backtest can run from the start of 2018.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review gross-profitability-ls-chu-2020 --match yes` (or `--match no --note "..."`)
