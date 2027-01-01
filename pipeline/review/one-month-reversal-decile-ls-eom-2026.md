# Prior-Month Total-Return Reversal, S&P 500 Long-Short (`one-month-reversal-decile-ls-eom-2026`)

- Outcome: **published** on 2027-01-01 (AI-generated, unverified)
- Paper: Cross-Sectional Momentum and Idiosyncratic Momentum: Different Portfolios, Same Phenomenon (Cheoljun Eom, 2026). https://doi.org/10.2139/ssrn.7766358
- Found by: ssrn (`doi:10.2139/ssrn.7766358#short-term-reversal-r-1-1`); text used: full text (https://www.e-kjfs.org/upload/pdf/KJFS-2026-12-55-6-559.pdf), read in memory
- One of several strategies in this paper: Short-term reversal R(-1,-1): Each month-end, rank S&P 500 members by their previous-month return (total, or residual against SPY), buy the bottom decile and short the top decile in equal weights, and hold for one month.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's prior-month total-return (CMOM R(-1,-1)) decile sort shows a significant short-term reversal, and it needs only daily stock prices. We trade it on S&P 500 members as losers minus winners.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2.1, data screens (p. 568)); our own choice: Applying the non-zero condition to returns only, since volume is unavailable.
- Rule 2: found in the paper (Section 2.1, data screens (p. 568))
- Rule 3: found in the paper (Section 2.2, equation (1) discussion (p. 569))
- Rule 4: found in the paper (Section 2.2, equal weighting (p. 572); reversal result in Table 1 and introduction (p. 564)); our own choice: Trading losers minus winners, the reverse of the paper's H-L portfolio.
- Rule 5: found in the paper (Section 2.1 (p. 568))

## Notes from extraction to coding
Month-end closes are the last session of each calendar month. The formation window is the daily returns of the 12 calendar months ending on the decision date, so it needs the month-end close 12 months earlier as its base; skip a stock with any missing price in the window. For the volatility screen, drop the floor(0.05 * n) stocks with the highest standard deviation. Decile size is floor(n / 10) on each side, ranking the signal with ties broken by ticker name. Each side's weights sum to exactly 1 in absolute value, so gross exposure is 2; guard against floating-point excess over 2. If fewer than 20 stocks qualify, return zero weights.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review one-month-reversal-decile-ls-eom-2026 --match yes` (or `--match no --note "..."`)
