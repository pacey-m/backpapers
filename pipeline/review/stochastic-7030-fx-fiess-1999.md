# Stochastic 70/30 Overbought-Oversold Rule on the Euro and Yen (`stochastic-7030-fx-fiess-1999`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Technical Analysis in the Foreign Exchange Market: A Cointegration-Based Approach (Norbert M. Fiess, Ronald R. MacDonald, 1999). https://doi.org/10.17578/3-3-1
- Found by: openalex (`doi:10.17578/3-3-1#stochastic-70-30-overbought-oversold`); text used: full text (https://doi.org/10.17578/3-3-1), read in memory, references and proofs removed (5,036 characters)
- One of several strategies in this paper: Stochastic 70/30 overbought-oversold: Daily rule on EUR (for the mark) and JPY futures, quoted as foreign currency per dollar: %K = 100 x (close - 14-day lowest low) / (14-day highest high - 14-day lowest low). Go long the dollar when %K is below 30, short when above 70, and hold until the opposite signal.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states the 14-day Stochastic 70/30 rule and reports its return on both exchange rates, and CME euro and yen futures provide the daily high, low and close it needs. It is a contrarian stop-and-reverse signal, distinct from the main entry's model forecasts.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: No Sharpe ratio or combined-portfolio figure is reported. Table 7, Stochastics (70/30) column, gives annualised returns after transaction costs and net interest of 6.18% for USDDEM and 5.56% for USDJPY, each separately.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section VI, transaction costs paragraph); our own choice: Using euro and yen futures and inverting them to foreign currency per dollar.
- Rule 2: found in the paper (Section VI, footnote 15; formula in Section II, eq. (1)); our own choice: Giving no signal when the range is zero.
- Rule 3: found in the paper (Section VI, description of the Stochastics trading rules)
- Rule 4: found in the paper (Section VI, description of the Stochastics trading rules)
- Rule 5: found in the paper (Section VI, footnote 18); our own choice: Staying in cash before the first signal.
- Rule 6: found in the paper (Section VI, profitability calculation); our own choice: Equal 50% notional weight for each of the two markets.

## Notes from extraction to coding
Invert each day's bar before taking the rolling extremes: inv_high = 1/low, inv_low = 1/high, inv_close = 1/close. Do not use 100 minus the %K of the raw future, which differs slightly. The 14-session extremes and %K are ratios of prices, so the back-adjustment does not matter. Stay stateless: on each decision date compute %K over all available history and take the most recent day with %K < 30 (future weight -0.5) or %K > 70 (future weight +0.5), separately per market. A day needs 14 valid sessions of high, low and close; skip days with missing values or a zero range. If the settlement price falls slightly outside the day's high-low range, use %K as computed without clipping. Thresholds are strict (exactly 30 or 70 gives no signal).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review stochastic-7030-fx-fiess-1999 --match yes` (or `--match no --note "..."`)
