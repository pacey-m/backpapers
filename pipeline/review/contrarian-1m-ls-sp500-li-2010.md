# Beta-Adjusted One-Month Contrarian Spread (China A-share Study, on S&P 500 Stocks) (`contrarian-1m-ls-sp500-li-2010`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: Momentum and seasonality in Chinese stock markets (Bin Li, Judy Qiu, Yanhui Wu, 2010). https://research-repository.uwa.edu.au/en/publications/3a26e17a-6bbf-4b9d-a99a-02a6ed228a5c
- Found by: openalex (`title:momentum and seasonality in chinese stock markets`); text used: full text (https://research-repository.griffith.edu.au/server/api/core/bitstreams/7117cc47-2bf6-41e6-bf50-f42b67fb4097/content), read in memory, references and proofs removed (2,980 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper sorts stocks into deciles on past monthly returns, raw and beta-adjusted, which needs only prices. We run its 1-month formation, 1-month holding contrarian spread on risk-adjusted returns, where the authors find it significant, on point-in-time S&P 500 stocks in place of Chinese A shares.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: 0.12, annual vol: None
- Where: Abstract and Section 4.1: contrarian strategies earn about 12% a year, the figure quoted for the 1-1 raw-return spread (Table 1, Panel A, K=1). The specification closest to our rules is Table 2, Panel A, K=1 (risk-adjusted), which reports a spread of 1.15% a month, not annualised in the paper. Gross of costs, Chinese A shares 1994-2007. No Sharpe ratio is reported.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2, p. 26); our own choice: S&P 500 members and SPY replace Chinese A shares and indices; minimum of 22 monthly returns
- Rule 2: found in the paper (Section 3.1, p. 27); our own choice: shorter window from available history; window ends with the month just ended
- Rule 3: found in the paper (Section 3.1, p. 27); our own choice: J = 1 chosen from the paper's grid
- Rule 4: found in the paper (Section 3.1, p. 26, step (2)); our own choice: rounding the decile size down
- Rule 5: found in the paper (Table 2 notes, p. 31); our own choice: equal notional on each leg before scaling
- Rule 6: found in the paper (Section 3.1, p. 27); our own choice: implementing the adjusted holding return with an SPY hedge and scaling to gross 2
- Rule 7: found in the paper (Section 3.1, p. 26); our own choice: K = 1 chosen from the grid, so no overlap arises

## What a second reading of the paper found
Sent back for correction before the code was written.

- Rules rank on raw returns, but the significant contrarian profits come from CAPM risk-adjusted returns (Table 2). The 48-month/36-observation requirement needs only slight shortening: estimate beta on the roughly 32 monthly returns available, rank on stock return minus beta times market (S&P 500) return, without subtracting alpha. (the paper: "we subtract the product of beta with market return from stock return")

## Notes from extraction to coding
Month-end closes are the last session of each calendar month within the supplied history; the decision date is the current month-end. Do not forward-fill across missing data: a monthly return exists only if both month-end closes exist. SPY is only the market measure and hedge; never rank it. Stock price history starts in 2016, so the first decisions have about 23 monthly returns. Drop stocks with an undefined beta. Break ties by ticker name. If fewer than 20 stocks are eligible, return all-zero weights. Make sure floating-point rounding does not push the sum of absolute weights above 2 (for example multiply k by 0.9999).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review contrarian-1m-ls-sp500-li-2010 --match yes` (or `--match no --note "..."`)
