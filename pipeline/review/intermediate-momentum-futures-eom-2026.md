# Intermediate-Horizon Momentum on Futures (`intermediate-momentum-futures-eom-2026`)

- Outcome: **published** on 2027-01-01 (AI-generated, unverified)
- Paper: Cross-Sectional Momentum and Idiosyncratic Momentum: Different Portfolios, Same Phenomenon (Cheoljun Eom, 2026). https://doi.org/10.2139/ssrn.7766358
- Found by: ssrn (`doi:10.2139/ssrn.7766358#intermediate-horizon-momentum-on-futures`); text used: full text (https://www.e-kjfs.org/upload/pdf/KJFS-2026-12-55-6-559.pdf), read in memory
- One of several strategies in this paper: Intermediate-Horizon Momentum on Futures: The paper's months t-12 to t-7 total-return signal applied across futures (ES, NQ, ZN, ZB, CL, NG, GC, HG, ZC, ZS, ZW, LE, 6E, 6J, 6B, 6A). Each month, go long the strongest group and short the weakest, equally weighted.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines a total-return momentum portfolio formed on months t-12 to t-7 (buy winners, sell losers, hold one month), its strongest total-return momentum result. The rule needs only prices, so it can be applied unchanged to a cross-section of futures.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: our own choice: The whole list of futures; the paper uses Korean stocks.
- Rule 2: found in the paper (Section 2.2, equation (1), p. 569); our own choice: Leaving out a market with an incomplete window.
- Rule 3: found in the paper (Section 2.2, weighting methods, p. 572); our own choice: Rounding a tenth of 16 markets to 2; the paper's main table uses deciles.
- Rule 4: found in the paper (Section 2.2, p. 571)
- Rule 5: found in the paper (Section 2.1, p. 568)

## Notes from extraction to coding
Take month-end closes as the last available session of each calendar month in the history. With m0 the decision month-end and mk the month-end k months earlier, signal = price[m6] / price[m12] - 1 (the same as compounding daily returns on the back-adjusted series). At least 13 month-ends are needed. A market is ranked only if it has valid prices at both m12 and m6 and a current price. n_side = max(1, int(len(ranked)/10 + 0.5)). Break ties deterministically by ticker order. If fewer than 2 markets are ranked, hold nothing. Each leg sums to 1.0 in absolute value, so gross exposure is exactly 2.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review intermediate-momentum-futures-eom-2026 --match yes` (or `--match no --note "..."`)
