# Lottery Anomaly Among Capital-Loss Stocks (MAX Long-Short) (`lottery-loss-state-ls-an-2019`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: Lottery-Related Anomalies: The Role of Reference-Dependent Preferences (Li An, Huijun Wang, Wang Jian, Jianfeng Yu, 2019). https://doi.org/10.1287/mnsc.2018.3205
- Found by: openalex (`doi:10.1287/mnsc.2018.3205`); text used: full text (https://doi.org/10.24149/gwp259), read in memory, references and proofs removed (9,230 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The main lottery measure (last month's maximum daily return) comes straight from daily prices. The capital gains overhang can be approximated by replacing each stock's weekly turnover with a constant, which makes this a low-confidence test on S&P 500 stocks.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2, data description); our own choice: S&P 500 universe instead of all NYSE/AMEX/Nasdaq stocks
- Rule 2: found in the paper (Table 2 caption); our own choice: Treating a partial week at month-end as the last week
- Rule 3: found in the paper (Section 2.1.1); our own choice: Window of at most 139 weeks instead of 260, 80-week minimum, constant weekly turnover of 0.0162
- Rule 4: found in the paper (Appendix II, CGO definition)
- Rule 5: found in the paper (Section 2.1.2)
- Rule 6: found in the paper (Section 2.3)
- Rule 7: found in the paper (Section 2.3, discussion of Table 2); our own choice: Equal weighting (a robustness check in the paper); holding nothing if a leg is empty
- Rule 8: found in the paper (Table 2 caption)

## What a second reading of the paper found
Sent back for correction before the code was written.

- The rules cap the reference price at 100 weekly closes (about 500 sessions). The paper uses five years (260 weeks). About 700 sessions are available, so the forced truncation should be about 139 weeks (n = 1 to about 139), with the minimum-history requirement rescaled to match. (the paper: "we truncate the estimation of the reference price at five years")

## Notes from extraction to coding
At each decision date, resample each stock's daily closes to weekly last values (weeks ending Friday); the final, possibly partial, week is week t. P(t-1) is the previous week's close and is also the n=1 term of the reference price. Use up to the 139 weeks before week t from whatever history is passed in (at most about 700 sessions). The first week in the window may be partial, which is fine. Do not require the full 139 weeks or 700 sessions: the minimum is 80 non-missing weekly closes, so the declared warm-up or lookback must stay at or below about 500 sessions so the backtest starts in 2018. Skip missing weekly closes (do not forward-fill) and renormalise the weights over those present. Require P(t-1) to be present and the stock to have a close on the decision date. Compute daily returns without forward-filling; MAX uses returns dated within the decision month, including the first session's return against the previous month's last close. Assign quintiles from percentile ranks (method 'first' for ties). Make sure floating-point error does not push the sum of absolute weights above 2.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review lottery-loss-state-ls-an-2019 --match yes` (or `--match no --note "..."`)
