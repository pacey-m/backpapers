# Own-Momentum Regression on Futures (LinReg) (`linreg-momentum-pu-2023`)

- Outcome: **failed** on 2027-01-02 (AI-generated, unverified)
- Paper: Network Momentum across Asset Classes (Xingyue Pu, Stephen Roberts, Xiaowen Dong, Stefan Zohren, 2023). https://arxiv.org/abs/2308.11294
- Found by: arxiv (`arxiv:2308.11294#individual-momentum-regression-linreg`); text used: full text (https://arxiv.org/html/2308.11294), read in memory, references and proofs removed (6,973 characters)
- One of several strategies in this paper: Individual momentum regression (LinReg): Daily long/short by the sign of a pooled OLS forecast of each future's next-day volatility-scaled return from its own eight momentum features, refitted every 5 years, with inverse-volatility sizing to 15% per market.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines and backtests LinReg, a long/short futures strategy built from each market's own price features, which differs in signal from the network momentum entry. The second reader's objection does not hold: the engine's futures settlements start in 2012 (2015 is the start of the Yahoo prices), so the ten-year first training window of 2012-2021 is available and the rule stays.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.943, annual return: 0.041, annual vol: 0.043
- Where: Table 1, Panel A (raw signals, per-market volatility scaling only), LinReg row, out-of-sample 2000-2022, 64 futures. With the extra portfolio-level rescaling to 15% (Panel B), the paper reports a Sharpe ratio of 1.128.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2.1 and Table A.5); our own choice: The subset of 37 CME markets and the full-window requirement for a market to take part.
- Rule 2: found in the paper (Section 2.2); our own choice: Building the price index by compounding returns.
- Rule 3: found in the paper (Section 2.2, first bullet)
- Rule 4: found in the paper (Section 2.2, second bullet, Eqs. (1)-(3))
- Rule 5: found in the paper (Section 2.2, last paragraph)
- Rule 6: found in the paper (Section 4.1, Eq. (11); Sections 3.2 and 5.4)
- Rule 7: found in the paper (Section 4.1, Optimisation Details); our own choice: Training span 2012-2021 and refit dates of 2022 and every 5 years after, set by the 2012 futures data start.
- Rule 8: found in the paper (Section 3.2, Eq. (9)); our own choice: Zero position when the forecast is exactly zero.
- Rule 9: found in the paper (Section 3.2, Eq. (9)); our own choice: Annualising with 252 sessions.
- Rule 10: our own choice: The gross exposure cap of 2 and leaving out the portfolio-level rescaling.

## What a second reading of the paper found
Sent back for correction before the code was written.

- Rules assume futures data from 2012 and train through 2021. Available prices start in 2015, leaving only seven training years, not ten as stated. A full ten-year window would leave under three backtest years, so shorten minimally: train 2015–2023, trade from 2024, refit five years later, and list this deviation. (the paper: "the first backtest period comprised of 1990-1999 for training, followed by 2000-2004")

## Notes from extraction to coding
The first fit needs the futures history from 2012, not from 2015. Ask for the whole history (expanding window) and check that it reaches back to 2012; if it starts later, flag it instead of silently fitting on a shorter window. Set the required history so the backtest starts in January 2022 (10 years from the 2012 data start, about 2,520 sessions); do not trade before that.

The model for a decision date in year Y uses cutoff = 31 December of (2021 + 5*floor((Y-2022)/5)). A training row dated t is included only if the next session's date is on or before the cutoff. Fit with numpy.linalg.lstsq and cache by cutoff year. The result must not depend on call order.

Volatility: returns.ewm(span=60).std(), with min_periods=60. MACD averages: price.ewm(alpha=1/J, adjust=False).mean(). Then q = (m_S - m_L) / price.rolling(63).std(), and y = q / q.rolling(252).std().

Winsorisation: ewm(halflife=252).mean() and .std() of each feature series, then clip to mean +/- 5*std. Where the std is still NaN, leave the value unclipped.

Compute everything per market on its own non-missing sessions. Drop rows with any NaN or infinite feature. Markets with shorter histories (for example RTY=F) join both training and trading when their features become available. N counts only markets with a valid signal and volatility on the decision date. Apply the gross cap of 2 after sizing. Do not use raw back-adjusted price levels; build the price index from returns.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: data_coverage: RTY=F is priced only from 2017-06-02: with lookback 2520 the backtest could start only after today, leaving 0.0 years (at least config.MIN_BACKTEST_YEARS = 3 needed)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review linreg-momentum-pu-2023 --match yes` (or `--match no --note "..."`)
