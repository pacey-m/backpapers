# 2-12 Momentum Decile Spread (price-trend benchmark) (`cnn-chart-images-jiang-2023`)

- Outcome: **published** on 2027-01-01 (AI-generated, unverified)
- Paper: (Re‐)Imag(in)ing Price Trends (Jingwen Jiang, Bryan Kelly, Dacheng Xiu, 2023). https://doi.org/10.1111/jofi.13268
- Found by: openalex (`doi:10.1111/jofi.13268#2-12-momentum-decile-spread-mom`); text used: full text (https://economics.yale.edu/sites/default/files/2023-11/The%20Journal%20of%20Finance%20-%202023%20-%20JIANG%20-%20Re%25E2%2580%2590%20Imag%20in%20ing%20Price%20Trends_0.pdf), read in memory, references and proofs removed (9,707 characters)
- One of several strategies in this paper: 2-12 momentum decile spread (MOM): A benchmark the authors test in Table II: each month sort US stocks on their return from 12 to 2 months earlier, buy the top decile and short the bottom decile, equal-weighted and held for one month (20 days). It can be run on S&P 500 members.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper tests 2-12 momentum as its own benchmark portfolio: a monthly, equal-weighted decile spread on US stocks with reported returns and Sharpe ratio (Table II). It can be computed from prices alone, on S&P 500 members instead of all US stocks.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.25, annual return: 0.07, annual vol: None
- Where: Table II, top panel (p. 3212), column MOM/R20, row H-L: equal-weight decile spread with monthly holding period, all NYSE/AMEX/NASDAQ stocks, test sample 2001-2019, gross of costs.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section III.C, p. 3211); our own choice: Using S&P 500 members as the universe and month-end as the exact rebalancing day
- Rule 2: found in the paper (Introduction, p. 3195); our own choice: Exact month-end computation and the treatment of missing prices
- Rule 3: found in the paper (Table II caption, p. 3212); our own choice: Rounding of the decile size
- Rule 4: found in the paper (Section III.A, p. 3206)

## Notes from extraction to coding
Resample the daily closes to month-end values, using the last available close in each month. With the decision date in month t, signal = P(end of month t-1) / P(end of month t-12) - 1. Do not forward-fill prices of stocks that have stopped trading. Only stocks that are members on the decision date are ranked. Break ties deterministically, for example by ticker order. If fewer than 10 stocks are eligible, hold nothing. Gross exposure is exactly 2; guard against floating-point sums slightly above 2.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review cnn-chart-images-jiang-2023 --match yes` (or `--match no --note "..."`)
