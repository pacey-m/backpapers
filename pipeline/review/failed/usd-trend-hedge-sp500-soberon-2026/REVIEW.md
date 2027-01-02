# S&P 500 Protection in the Spending Currency: Volatility Target and Trend Filter with a Local-Cash Refuge (`usd-trend-hedge-sp500-soberon-2026`)

- Outcome: **failed** on 2027-01-02 (AI-generated, unverified)
- Paper: Protecting an S&P 500 Investment in the Currency You Spend: Out-of-Sample Tests of Volatility, Trend and Local-Rate Rules across 31 Currencies (Guillermo Soberón, 2026). https://doi.org/10.5281/zenodo.25406056
- Found by: openalex (`doi:10.5281/zenodo.25406056`); text used: full text (https://zenodo.org/records/25406164/files/Soberon_2026_Protecting_SP500_in_the_currency_you_spend.pdf), read in memory, references and proofs removed (3,402 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The author's main rule (volatility target plus 210-day trend filter on the S&P 500 measured in the investor's own currency, with local cash as refuge) can be rebuilt for 8 of the 31 home currencies using the E-mini S&P 500 and CME currency futures, including the headline Mexican peso case.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 1.05, annual return: 0.132, annual vol: None
- Where: Section 6, peso table, row B (v7mxn): SPY signals in pesos with CETES refuge, Nov 2007 to Dec 2026, drift engine. Mexican peso only. The Sharpe is the raw total-return ratio and the return includes CETES interest, so neither is directly comparable with our eight-currency excess-return version.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 6, Twelve more major currencies); our own choice: Equal 1/8 sleeves, the restriction to eight currencies and the use of futures are ours.
- Rule 2: found in the paper (Appendix B, Exchange rates); our own choice: Rebuilding the series from futures returns and roll yields, the 1.8% dividend yield and the limits on the rate.
- Rule 3: found in the paper (Appendix B, Volatility forecast)
- Rule 4: found in the paper (Appendix B, Target exposure and band)
- Rule 5: found in the paper (Section 5, The rule; applied in local currency in Section 6)
- Rule 6: found in the paper (Appendix B, Target exposure and band)
- Rule 7: found in the paper (Section 6, opening paragraph); our own choice: Expressing the home-currency position as long ES and short the currency future, in equal sleeves.
- Rule 8: found in the paper (Appendix B, Portfolio returns); our own choice: Resetting all sleeves when any one changes; filling at the next close.

## Notes from extraction to coding
Rebalance D, but act only on the first NYSE session of a calendar month.

Band state: do not rely on positions. Recompute the sequence of E for each sleeve deterministically by walking all monthly review days from the first one with at least 1,000 local-index returns, starting at E = 1.00, using all history so far. Cache GARCH forecasts by (currency, review date).

Do not send weights until all eight sleeves have 1,000 returns. Request history from the start of the futures data (2012). If less history is available, the backtest starts later; do not shorten the 1,000-return window.

Compute returns as ratios of the back-adjusted prices, never from price levels.

Roll yield: annualised, positive = backwardation. For currency futures it is about r_X - r_USD; for ES it is about the dividend yield minus r_USD. Use the value from the previous day for day t. Forward-fill missing values; if none exists yet, use i_X = 0.

GARCH: demean with a fitted constant mu and estimate mu, omega, alpha, beta by Gaussian likelihood, with omega > 0, alpha >= 0, beta >= 0 and alpha + beta < 1. Initialise the variance as the arch package does (exponentially weighted backcast with decay 0.94 over the first 75 squared residuals). A deterministic Nelder-Mead from a fixed start (alpha 0.08, beta 0.90, omega = var * 0.02) is sufficient. Forecast h1 = omega + alpha*e_T^2 + beta*h_T, then h_k = omega + (alpha + beta)*h_(k-1) for k = 2..21.

Band comparison: use abs(T - E) >= 0.20 - 1e-9.

The first review that produces weights must send them even if every E is still 1.00. Gross exposure is 2 * mean(E), at most 2.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review usd-trend-hedge-sp500-soberon-2026 --match yes` (or `--match no --note "..."`)
