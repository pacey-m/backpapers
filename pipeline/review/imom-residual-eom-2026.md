# Intermediate-Horizon Momentum, Months 12 to 7 (S&P 500 Long-Short) (`imom-residual-eom-2026`)

- Outcome: **published** on 2027-01-01 (AI-generated, unverified)
- Paper: Cross-Sectional Momentum and Idiosyncratic Momentum: Different Portfolios, Same Phenomenon (Cheoljun Eom, 2026). https://doi.org/10.2139/ssrn.7766358
- Found by: ssrn (`doi:10.2139/ssrn.7766358#intermediate-horizon-momentum-months-12-to-7-s-p-500`); text used: full text (https://www.e-kjfs.org/upload/pdf/KJFS-2026-12-55-6-559.pdf), read in memory
- One of several strategies in this paper: Intermediate-Horizon Momentum, Months 12 to 7 (S&P 500): Each month-end, rank S&P 500 stocks on their total return over months t-12 to t-7, buy the top tenth and short the bottom tenth with equal weights, and hold for one month.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines total-return momentum over months t-12 to t-7 (CMOM R(-12,-7)) as an equal-weighted decile winners-minus-losers portfolio held for one month. Daily closes are enough to compute it on S&P 500 members.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2.1, p. 568 (sample screens)); our own choice: Volume part of the screen and the company-data screens are left out; S&P 500 universe.
- Rule 2: found in the paper (Section 2.1, p. 568 (sample screens))
- Rule 3: found in the paper (Section 2.2, equation (1), p. 569)
- Rule 4: found in the paper (Section 3.1, p. 572)
- Rule 5: found in the paper (Section 2.2, p. 571)
- Rule 6: found in the paper (Section 3.1, p. 572)

## Notes from extraction to coding
Determine month-ends from the price index: the last session of each calendar month. With month-end positions m[0] = decision date and m[k] = k month-ends earlier, signal = P(m[6]) / P(m[12]) - 1. Volatility uses the daily returns after m[12] up to m[0]. The previous-month validity screen uses the returns after m[1] up to m[0]. Do not forward-fill missing prices. Apply the volatility exclusion first: drop the floor(0.05 * N) stocks with the highest volatility. Then each decile has floor(N_remaining / 10) stocks. Break ties deterministically by ticker. If fewer than 13 month-ends are available or a decile would be empty, hold nothing.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review imom-residual-eom-2026 --match yes` (or `--match no --note "..."`)
