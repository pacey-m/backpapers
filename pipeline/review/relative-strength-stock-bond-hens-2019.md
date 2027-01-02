# Stock-Bond Switching by One-Month Relative Strength (`relative-strength-stock-bond-hens-2019`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Escaping the Backtesting Illusion (Thorsten Hens, Klaus Reiner Schenk–Hoppé, Mathis-Hendrik Woesthoff, 2019). https://doi.org/10.3905/jpm.2019.1.123
- Found by: openalex (`doi:10.3905/jpm.2019.1.123#relative-strength-stock-bond-timing`); text used: full text (https://pure.manchester.ac.uk/ws/files/132181147/Impact_survival_test_JPM_2019_07_10.pdf), read in memory, references and proofs removed (2,867 characters)
- One of several strategies in this paper: Relative strength stock-bond timing: Monthly, compute s = r / (i(t-1) + |r|), where r is the last monthly change of the S&P 500 price (monthly average of daily closes) and i the monthly 10-year yield. Hold lambda = arctan(5s)/pi + 1/2 in the S&P 500 and the rest in 10-year Treasuries.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The authors define and backtest this monthly momentum rule between the S&P 500 and 10-year bonds, and its signal can be rebuilt from daily index and yield data. It uses a different signal family from the dividend yield entry already in the library.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 1.575, annual return: 0.1847, annual vol: None
- Where: Exhibit 2, relative strength (momentum), a = 5, with transaction costs, full sample 1871.01-2018.12. The return is an average annual log return; the Sharpe ratio is annualised from monthly returns over the risk-free rate.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Data section); our own choice: Deciding on the last session of the month.
- Rule 2: found in the paper (Data section); our own choice: Building the monthly price as the average of daily ^GSPC closes; the paper only says it uses Shiller's monthly data.
- Rule 3: found in the paper (Data section); our own choice: Using ^TNX for GS10 and dividing the annual yield by 12.
- Rule 4: found in the paper (Strategies section, signal definitions); our own choice: Setting s to 0 when the denominator is zero.
- Rule 5: found in the paper (Strategies section and Backtest section)
- Rule 6: found in the paper (Strategies section); our own choice: Using SPY and IEF as the traded instruments; the expected share of months below one half is our estimate.

## Notes from extraction to coding
Group the daily closes up to and including the decision date by calendar month, ignoring NaNs. On the decision date the current month is complete, so q(t) is its full average. Need month t and month t-1 for both ^GSPC and ^TNX; if either is missing, return no position change (or all zeros on the very first call). Do not forward-fill a whole missing month. Yahoo ^TNX is normally quoted in percent (for example 4.25); if the monthly average is above 20, it is on the old times-ten scale, so divide by 10 first. Floor i at 0. Use numpy arctan. Weights: SPY = lambda, IEF = 1 - lambda, ^GSPC = 0, ^TNX = 0. Rebalance to these targets every month even if lambda barely changes.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review relative-strength-stock-bond-hens-2019 --match yes` (or `--match no --note "..."`)
