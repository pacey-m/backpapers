# S&P 500 Protection in the Spending Currency: Volatility Target and Trend Filter with a Local-Rate Refuge (`usd-trend-hedge-sp500-soberon-2026`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: Protecting an S&P 500 Investment in the Currency You Spend: Out-of-Sample Tests of Volatility, Trend and Local-Rate Rules across 31 Currencies (Guillermo Soberón, 2026). https://doi.org/10.5281/zenodo.25406056
- Found by: openalex (`doi:10.5281/zenodo.25406056`); text used: full text (https://zenodo.org/records/25406164/files/Soberon_2026_Protecting_SP500_in_the_currency_you_spend.pdf), read in memory, references and proofs removed (3,402 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's main contribution is a volatility-target and trend rule on the S&P 500 measured in the investor's spending currency, with local cash as the refuge. It can be rebuilt with E-mini S&P 500 and currency futures, so the earlier euro-hedge description is replaced.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 1.05, annual return: 0.132, annual vol: None
- Where: Section 6 table 'Strategy, measured in pesos', row B (signals on SPY in pesos, CETES refuge), Nov 2007 to Dec 2026, p. 25 area. This is a raw Sharpe ratio and CAGR on total peso returns including CETES interest, for the peso only, so it is not comparable with our excess-return average over eight currencies.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 6, 'Twelve more major currencies'); our own choice: Equal 1/8 slices across home currencies and the choice of the eight with CME futures.
- Rule 2: found in the paper (Appendix B, 'Exchange rates'); our own choice: Futures returns and the roll-yield approximation of the spot exchange move.
- Rule 3: found in the paper (Section 4.1, Monthly volatility targeting (v5)); our own choice: Window capped at the available history (about 700 sessions).
- Rule 4: found in the paper (Appendix B, 'Target exposure and band')
- Rule 5: found in the paper (Section 5, 'The rule')
- Rule 6: found in the paper (Appendix B, 'Target exposure and band')
- Rule 7: found in the paper (Appendix B, 'Target exposure and band')
- Rule 8: found in the paper (Section 6, opening paragraph); our own choice: Expressing the position as long ES and short currency futures, and equal slices.
- Rule 9: found in the paper (Section 3, 'Engines')

## Notes from extraction to coding
- Use rebalance D. A session is a review day when its month differs from the month of the previous row in the price window. The first decision is the first review day available.
- Per-slice state is the last target exposure e_c. The weight set for currency future c is -e_c/8, so e_c can be recovered as -8 x the last target weight of that future. Use the last target, not a drifted weight. If no position or state exists, e_c = 1.00.
- Apply the band with a tolerance (abs(new - current) >= 0.20 - 1e-9).
- Use simple daily returns from the back-adjusted prices and drop rows where either series is missing. The roll yield y is in annualised fraction units, positive = backwardation, which for a currency future means the foreign rate is above the US rate. If y is missing, use 0.
- GARCH(1,1): fit on returns x 100 and estimate mu, omega, alpha and beta with omega > 0, alpha >= 0, beta >= 0 and alpha + beta < 1. Initialise the variance at the sample variance. Use a deterministic numpy Nelder-Mead or coarse-to-fine search. The h-step forecast is h_{t+1} = omega + alpha*e_t^2 + beta*h_t, then h_{t+k} = omega + (alpha+beta)*h_{t+k-1}. Convert back by dividing sqrt(sum) by 100 and multiplying by sqrt(252/21).
- The 210-session average needs 210 index values. If fewer are available, leave the trend filter off.
- Gross exposure is at most 2 (all slices at 1.00). Scale down only if rounding pushes it above 2.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review usd-trend-hedge-sp500-soberon-2026 --match yes` (or `--match no --note "..."`)
