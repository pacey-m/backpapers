# S&P 500 Volatility Target and 210-Day Trend Filter with a Treasury Refuge (v7us) (`vol-trend-refuge-soberon-2026`)

- Outcome: **published** on 2027-01-01 (AI-generated, unverified)
- Paper: Protecting an S&P 500 Investment in the Currency You Spend: Out-of-Sample Tests of Volatility, Trend and Local-Rate Rules across 31 Currencies (Guillermo Soberón, 2026). https://doi.org/10.5281/zenodo.25406056
- Found by: openalex (`doi:10.5281/zenodo.25406056`); text used: full text (https://zenodo.org/records/25406164/files/Soberon_2026_Protecting_SP500_in_the_currency_you_spend.pdf), read in memory, references and proofs removed (3,402 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states its dollar rule (v7us: monthly volatility target, 210-day trend filter, daily-checked Treasury refuge) in full, as protection for an S&P 500 investment, and it can be computed from SPY, IEF and BIL. The second reader is right that the authors never pool markets into one portfolio, since other markets are separate tests, so the entry trades SPY alone.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: 0.0872, annual vol: None
- Where: Appendix B, 'Synthetic bond against IEF': v7us on SPY with IEF as the bond, weights that drift, from June 2003 (maximum drawdown -19.6%). The paper gives no Sharpe ratio for v7us on SPY; its v7us Sharpe ratios are medians across other markets.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Abstract)
- Rule 2: found in the paper (Section 4.1, v5)
- Rule 3: found in the paper (Appendix B, Volatility forecast); our own choice: The window is shortened from 1,000 returns to what the engine supplies.
- Rule 4: found in the paper (Appendix B, Target exposure and band)
- Rule 5: found in the paper (Section 5, The rule)
- Rule 6: found in the paper (Appendix B, Target exposure and band)
- Rule 7: found in the paper (Section 5, The rule); our own choice: BIL is used to hold the T-bills.
- Rule 8: found in the paper (Section 5, The rule)
- Rule 9: found in the paper (Appendix B, Portfolio returns)

## What a second reading of the paper found
Sent back for correction before the code was written.

- The rules pool 46 country and index ETFs into equal slices. The paper never forms this portfolio: v7us protects one S&P 500 investment (SPY), and other markets are separate out-of-sample tests reported as medians. Trade SPY alone, sized by its own volatility and trend, with the remainder in IEF or BIL. (the paper: "can a rule-based overlay make an equity index lose less in bad periods")

## Notes from extraction to coding
- Review day: a date whose month differs from that of the previous session in the data.
- Keep the current target exposure as state on the strategy object, starting at 1.00. On the very first call, if that day is not a review day, first apply a review using data up to the most recent first session of a month, then the bond signal of the current day. Always return weights on the first call.
- GARCH must be written with numpy and math only: a deterministic optimiser (for example Nelder-Mead with fixed start values) over mu, omega>0, alpha>=0, beta>=0, alpha+beta<1. Initialise the variance recursion with the backcast of the residuals, as the arch package does by default.
- 21-step forecast: h1 = omega + alpha*e_T^2 + beta*h_T; h_k = omega + (alpha+beta)*h_(k-1) for k from 2 to 21.
- Apply the 0.20 test with a small tolerance (>= 0.20 - 1e-9).
- Trend test: only a close strictly below the average cuts to 0.30. IEF needs a close strictly above its average to be held.
- If BIL or IEF data are missing on a date, leave that money uninvested.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review vol-trend-refuge-soberon-2026 --match yes` (or `--match no --note "..."`)
