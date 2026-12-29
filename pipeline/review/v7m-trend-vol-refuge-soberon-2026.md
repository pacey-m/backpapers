# Country Equity Volatility Target and Trend Filter with a Monthly Treasury Refuge (v7m) (`v7m-trend-vol-refuge-soberon-2026`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: Protecting an S&P 500 Investment in the Currency You Spend: Out-of-Sample Tests of Volatility, Trend and Local-Rate Rules across 31 Currencies (Guillermo Soberón, 2026). https://doi.org/10.5281/zenodo.25406056
- Found by: openalex (`doi:10.5281/zenodo.25406056#dollar-trend-and-volatility-rule-with-a-treasury-refuge-v7m`); text used: full text (https://zenodo.org/records/25406164/files/Soberon_2026_Protecting_SP500_in_the_currency_you_spend.pdf), read in memory, references and proofs removed (3,402 characters)
- One of several strategies in this paper: Dollar trend and volatility rule with a Treasury refuge (v7m): Monthly GARCH 15% volatility target (30-100%) with a 210-day trend filter on each of many country equity ETFs. The remainder goes to IEF when IEF is above its own 210-day average at the monthly review, otherwise to cash.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines v7m fully (monthly GARCH volatility target, 210-day trend filter, Treasury bond or T-bill refuge chosen at the monthly review) and tests it on 15 named country ETFs, all computable from daily closes. The main changes are a shorter GARCH window and our equal-weight combination of the 15 single-market tests.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.262, annual return: 0.0464, annual vol: None
- Where: v7m in the 15 untouched country ETFs, drift engine. Sharpe (excess of T-bills, median of the per-market values) from Table 3.2 and the Section 5 text on weight drift; CAGR (median across markets, 4.64%) from Table 5.3. These are medians of single-market results, not the Sharpe or return of an equal-weight portfolio.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 5, fresh out-of-sample test of the monthly bond signal); our own choice: Combining the 15 separately tested markets into equal sleeves of one portfolio
- Rule 2: found in the paper (Section 4.1, Monthly volatility targeting (v5))
- Rule 3: found in the paper (Appendix B, Volatility forecast); our own choice: Using fewer than 1,000 returns when the price window is shorter
- Rule 4: found in the paper (Appendix B, Target exposure and band)
- Rule 5: found in the paper (Appendix B, Target exposure and band)
- Rule 6: found in the paper (Appendix B, Target exposure and band)
- Rule 7: found in the paper (Section 5, The rule (the bond signal is read at the monthly review in v7m)); our own choice: BIL as the T-bill holding
- Rule 8: found in the paper (Section 3, Engines); our own choice: Resetting all sleeves together when any one target or the bond signal changes
- Rule 9: found in the paper (Section 3, Execution); our own choice: Fill at the next close, as the engine requires

## What a second reading of the paper found
Sent back for correction before the code was written.

- The rules leave money outside equities and IEF as idle cash earning nothing. The paper puts it in T-bills. T-bill ETFs are available, so hold each sleeve's non-equity part in BIL or SHV when IEF is below its 210-day average. (the paper: "above its own 210-day average, and to T-bills otherwise")

## Notes from extraction to coding
Review day: the current date's month differs from the month of the previous session in the history. Return 'no change' on all other days.

Returns are simple daily returns of adjusted closes, multiplied by 100 for the fit. Divide the square root of the summed variance by 100 afterwards.

GARCH with numpy only: estimate mu, omega, alpha and beta by Gaussian likelihood with omega > 0, alpha >= 0, beta >= 0 and alpha + beta < 1. Use a small deterministic Nelder-Mead with a fixed starting point (mu = sample mean, alpha = 0.05, beta = 0.90, omega = var * 0.05) and a fixed iteration limit. Initialise the variance recursion with the sample variance (or an exponentially weighted backcast, as arch does). The h-step forecasts are h1 = omega + alpha*e_T^2 + beta*s_T, then h_k = omega + (alpha + beta)*h_(k-1); sum k = 1..21.

Band state: to stay stateless, on each review day find the last 12 earlier review days inside the window, start at exposure 1.00 and apply the volatility, trend and band steps in order, then apply today's review. Each past review uses only data up to its own date. Cache fits by (ticker, date) to save time. Compare with a tolerance so that a difference of exactly 0.20 counts as a trade.

BIL is only a holding: it needs no signal and no GARCH fit. Weights of all 17 instruments sum to 1.

The previous review's targets and IEF signal for the no-change test come from the same replay. On the very first call, or when the portfolio holds nothing, set the full target weights even if nothing changed.

If an ETF has fewer than 250 returns or fewer than 210 closes at a review, put its whole sleeve in the refuge (IEF or BIL, as the signal says) (not expected from 2018). Forward-fill isolated missing closes.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review v7m-trend-vol-refuge-soberon-2026 --match yes` (or `--match no --note "..."`)
