# Prior-Month Idiosyncratic Momentum (Three-Factor Residuals), S&P 500 Long-Short (`imom-residual-eom-2026`)

- Outcome: **published** on 2027-01-01 (AI-generated, unverified)
- Paper: Cross-Sectional Momentum and Idiosyncratic Momentum: Different Portfolios, Same Phenomenon (Cheoljun Eom, 2026). https://doi.org/10.2139/ssrn.7766358
- Found by: ssrn (`doi:10.2139/ssrn.7766358`); text used: full text (https://www.e-kjfs.org/upload/pdf/KJFS-2026-12-55-6-559.pdf), read in memory
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The second reader is right: for idiosyncratic momentum the authors single out the prior-month window R(-1,-1) as their strongest and central result, so it replaces the 12-2 window. It needs only daily stock returns and three factor returns proxied by ETF spreads, so it can be tested on S&P 500 members.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2.1, p. 568); our own choice: S&P 500 universe in place of Korean stocks
- Rule 2: found in the paper (Section 2.1, p. 568); our own choice: Volume part of the screen is omitted
- Rule 3: found in the paper (Section 2.1, p. 568)
- Rule 4: found in the paper (Section 2.2, p. 569; window emphasised in Sections 3.1.1 and 3.2.3)
- Rule 5: found in the paper (Footnote 9, p. 570 (estimation window); Section 2.2 (three-factor model)); our own choice: ETF proxies for the three factors
- Rule 6: found in the paper (Footnote 9, p. 570)
- Rule 7: found in the paper (Section 2.2, p. 572)

## What a second reading of the paper found
Sent back for correction before the code was written.

- Rules form on months t-12 to t-2 and skip t-1. The authors' strongest, highlighted IMOM result is R(-1,-1): EW decile 2.14% monthly, FF5 alpha 1.38%, versus an insignificant 0.38% alpha for R(-12,-2). Regress and compound residuals over month t-1 only, without skipping it. (the paper: "IMOM의 H-L 무비용 포트폴리오는 기간조합 R(-1,-1)에서 가장 강한 유의적인 양(+)의")

## Notes from extraction to coding
Use simple daily returns, and do not forward-fill missing prices into artificial zero returns. The formation window is the calendar month of the decision date, including that date. The first return of the month is measured from the last close of the previous month. Regress each stock on the days in the window where both its return and the factor returns exist (rows of [1, MKT, SMB, HML], numpy lstsq), and require at least 10 such days (our numeric choice). Keep the intercept in the fitted value exactly as stated. Do not drop it or estimate on a longer window, even though the residuals then sum to zero: the compounded product is intended. The volatility screen removes stocks above the 95th percentile of the eligible cross-section. Leg size is floor(N/10), where N is the number of stocks left after the screens. Exclude SPY, IWM, IWD and IWF from the ranked columns and give them zero weight. If history does not cover months t-12 to t-1, or no stock qualifies, return all zeros.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review imom-residual-eom-2026 --match yes` (or `--match no --note "..."`)
