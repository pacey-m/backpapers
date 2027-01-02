# Stock-to-Bitcoin Cross-Quantilogram Signal (`techcrypto-bouri-2025`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Tech titans and crypto giants: Mutual returns predictability and trading strategy implications (Elie I. Bouri, Amin Sokhanvar, Harald Kinateder, Serhan Çiftçioğlu, 2025). https://doi.org/10.1016/j.intfin.2024.102109
- Found by: openalex (`doi:10.1016/j.intfin.2024.102109`); text used: full text (https://opus4.kobv.de/opus4-uni-passau/files/1925/bouri_etal_tech_titans_crypto_giants.pdf), read in memory, references and proofs removed (9,373 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The authors state and test a daily long/short rule that trades Bitcoin on signals from the S&P 500 and report its performance. The signal can be computed from free daily data, but several parts that matter are left undefined and Bitcoin must be traded through GBTC, so it is a loose copy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: No annualised figures are given. Table 3, Panel B, column 'S&P500 to BTC' (1 January 2023 to 8 February 2024) reports a non-annualised Sharpe ratio of 0.1461, apparently on daily returns, a standard deviation of 0.0272 and a total return of 1.8431. The Panel A benchmark Sharpe ratio is 0.1337.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 4.4, trading strategy); our own choice: GBTC as the Bitcoin stand-in
- Rule 2: found in the paper (Section 4.4, trading strategy); our own choice: 252 sessions and tercile bands
- Rule 3: found in the paper (Fig. 6 caption); our own choice: lag 1, quantile pairs, block length and the one-sided reading of the band
- Rule 4: found in the paper (Section 4.4, transaction cost bullet); our own choice: how the expected return is estimated
- Rule 5: found in the paper (Section 4.4, buy signal); our own choice: tercile definition of the quantile states
- Rule 6: found in the paper (Section 4.4, sell signal); our own choice: tercile definition of the quantile states
- Rule 7: found in the paper (Section 4.4, buy signal exit); our own choice: holding until the first opposite-sign day, and same-day reversal
- Rule 8: found in the paper (Section 4.4, stop-loss and take-profit bullets); our own choice: close-based checks and no same-day re-entry

## Notes from extraction to coding
Universe: GBTC and ^GSPC, both on NYSE sessions. Need 253 closes of each (252 returns) before the first decision; before that stay in cash. Align the two series on common dates before computing returns.

Cross-quantilogram: for pairs i=1..251, x = stock return on day s and y = GBTC return on day s+1. Compute q_x = quantile(x, 0.5) and q_y = quantile(y, alpha) on the pairs. Set a = (y < q_y) - alpha and b = (x < q_x) - 0.5. Then rho = sum(a*b) / sqrt(sum(a^2) * sum(b^2)).

Stationary bootstrap: resample the pairs jointly with circular blocks, starting a new block with probability 1/6, and re-estimate the quantiles in each replicate. Use np.random.default_rng with a fixed seed. The index matrix (1000 x 251) can be generated once and reused. Run the bootstrap only when the other entry conditions already hold, to save time.

Tercile bands for today's returns use all 252 returns including today. If no past pair matches the state for the expected return, do not trade.

State: return 'no change' while a position is held with no exit or reversal, so that shorts are not rebalanced daily. Use the engine's entry date and entry price. The ^GSPC exit check applies from the first decision date after the signal date, which is the fill session. The stop and target cannot trigger on the fill session itself, since the close equals the entry price.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review techcrypto-bouri-2025 --match yes` (or `--match no --note "..."`)
