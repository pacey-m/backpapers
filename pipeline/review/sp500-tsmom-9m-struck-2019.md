# 9-Month Long-Short Momentum on S&P 500 Futures (`sp500-tsmom-9m-struck-2019`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Time-Series Momentum: A Monte Carlo Approach (Clemens C. Struck, Enoch Cheng, 2019). https://doi.org/10.3905/jfds.2019.1.012
- Found by: openalex (`doi:10.3905/jfds.2019.1.012#s-p-500-9-month-long-short-time-series-momentum`); text used: full text (https://www.econstor.eu/bitstream/10419/198582/1/WP2019_06.pdf), read in memory, references and proofs removed (10,165 characters)
- One of several strategies in this paper: S&P 500 9-month long-short time-series momentum: At each month-end, go long the S&P 500 (ES=F) if its past 9-month cumulative return is positive and short it otherwise, with 100% notional and no volatility scaling, held for one month.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The authors define this S&P 500 9-month long-short rule and report its backtest, and it can be built on the E-mini S&P 500 future. It shares its signal family with the library's 12-month portfolio entry, but a single equity index should behave quite differently from a diversified cross-asset futures book.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: Table 3, S&P500, LS-TSM '9M Momentum' (no volatility adjustment): only monthly Sharpe ratios are given, 0.20 for 1985.1-2009.12, -0.02 for 2009.12-2018.12 and 0.15 for 1985.1-2018.12. No annualised figure is reported.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2.1, Data Description)
- Rule 2: found in the paper (Section 2.5, baseline Long-Short strategy)
- Rule 3: found in the paper (Footnote 3, Introduction)
- Rule 4: found in the paper (Footnote 3, Introduction)

## Notes from extraction to coding
Take the last session's close of each calendar month from the ES=F history up to the decision date. The signal is close[m] / close[m-9] - 1, which needs 10 month-end closes. With fewer than 10, hold no position. A return of exactly zero counts as short. Return the target weight (+1.0 or -1.0) at every month-end. Do not implement the formula in Section 2.5 literally (price ratio divided by its absolute value), because it is always +1. The Monte Carlo procedure in the paper is an evaluation method and is not part of the trading rule.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review sp500-tsmom-9m-struck-2019 --match yes` (or `--match no --note "..."`)
