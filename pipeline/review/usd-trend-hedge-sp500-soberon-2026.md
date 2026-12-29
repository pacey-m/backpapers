# Commodity Futures Volatility Target with a 210-Day Trend Floor (`usd-trend-hedge-sp500-soberon-2026`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: Protecting an S&P 500 Investment in the Currency You Spend: Out-of-Sample Tests of Volatility, Trend and Local-Rate Rules across 31 Currencies (Guillermo Soberón, 2026). https://doi.org/10.5281/zenodo.25406056
- Found by: openalex (`doi:10.5281/zenodo.25406056#trend-and-volatility-floor-rule-on-commodity-futures`); text used: full text (https://zenodo.org/records/25406164/files/Soberon_2026_Protecting_SP500_in_the_currency_you_spend.pdf), read in memory, references and proofs removed (3,402 characters)
- One of several strategies in this paper: Trend and volatility floor rule on commodity futures: The same monthly 210-day trend filter and 15% volatility target (30-100% exposure, 20-point band), applied separately and equally weighted to CL=F, NG=F, GC=F, SI=F, HG=F, ZC=F, ZS=F, ZW=F and LE=F.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines and tests a variant with a volatility target and a 210-day trend filter to a 30% floor, without the bond refuge, which needs only daily closes and can be applied unchanged to commodity futures. The paper itself tests only equity indices and equity ETFs, so this is our extension of the authors' rule to another market, with our choice of markets and equal slices.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: our own choice: Applying the rule to commodities, the nine futures and the equal 1/9 slices.
- Rule 2: found in the paper (Section 4.1); our own choice: Execution at the next close and the daily call with 'no change'.
- Rule 3: found in the paper (Appendix B, Volatility forecast); our own choice: Shorter sample limited by the history window and the minimum of 250 returns.
- Rule 4: found in the paper (Appendix B, Volatility forecast)
- Rule 5: found in the paper (Appendix B, Target exposure and band)
- Rule 6: found in the paper (Appendix B, Target exposure and band)
- Rule 7: found in the paper (Appendix B, Target exposure and band)
- Rule 8: found in the paper (Section 5, Single validation on 15 reserved markets); our own choice: The 1/9 scaling of each market and idle cash earning nothing.
- Rule 9: found in the paper (Appendix B, Portfolio returns); our own choice: Resetting all nine weights when any one changes.

## What a second reading of the paper found
Sent back for correction before the code was written.

- The entry presents a nine-commodity-futures portfolio as the paper's side strategy. The paper never tests commodities: its rules run on equity indices and equity ETFs, one market at a time, with Treasury/cash refuges. The entry should instead code the paper's computable main rule (e.g. v5/v7 on SPY), not a commodity portfolio.

## Notes from extraction to coding
Detect a review day as a date whose month differs from that of the previous date in the history index. The first review is the first such day the function is called on in the backtest.

Keep the previous target exposure per market as state, starting at 1.0. The 1.0 start means a first target within 0.20 of 1.0 leaves the exposure at 1.0. Use a small tolerance on the band (difference >= 0.20 - 1e-9).

At the first review, return the weights even if no exposure differs from 1.0, so that the positions are opened.

GARCH uses numpy and math only. Parameters are mu, omega, alpha and beta, with omega > 0, alpha >= 0, beta >= 0 and alpha + beta < 1. Maximise the Gaussian log-likelihood with a deterministic Nelder-Mead or a similar routine from fixed starting values (for example mu = sample mean, alpha = 0.05, beta = 0.90, omega = sample variance * 0.05). Initialise the variance recursion with the sample variance or a backcast, close to the arch package default.

The h-step forecast is s(1) = omega + alpha*e_T^2 + beta*s_T, then s(h) = omega + (alpha + beta)*s(h-1). Sum h = 1..21.

Drop missing closes per market before computing returns and the 210-close average. If a market has fewer than 250 returns, keep its previous exposure.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review usd-trend-hedge-sp500-soberon-2026 --match yes` (or `--match no --note "..."`)
