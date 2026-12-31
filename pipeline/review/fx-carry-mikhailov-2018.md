# Three-Month Currency Momentum with a CRRA-Fitted Portfolio Coefficient (`fx-carry-mikhailov-2018`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: THE YIELD OF THE CARRY TRADE STRATEGY (A. Yu. Mikhailov, 2018). https://doi.org/10.26794/2587-5671-2018-22-3-52-63
- Found by: openalex (`doi:10.26794/2587-5671-2018-22-3-52-63#g10-3-month-currency-momentum-portfolio`); text used: full text (https://cyberleninka.ru/article/n/dohodnost-strategii-carry-trade/pdf), read in memory
- One of several strategies in this paper: G10 3-month currency momentum portfolio: The paper's momentum-only portfolio: each month, weight EUR, JPY, GBP, CHF, AUD and NZD against the dollar by their cross-sectionally standardised 3-month spot appreciation, with the coefficient fitted by CRRA utility.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper has a momentum-only currency portfolio (the MOM row of its optimal-portfolio table), built from 3-month spot appreciation with a CRRA-utility coefficient. It can be tested on the G10 currencies among the paper's countries with daily forex data.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: 0.0801, annual vol: 0.1423
- Where: Results table (optimal carry trade portfolio indicators), p. 58, row MOM: average 8.01 and standard deviation 14.23. The table does not state units or annualisation; they are read here as annual percentages. No Sharpe ratio is reported.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (English abstract, p. 53); our own choice: Dropping BRL, CNY and RUB, which are not available.
- Rule 2: NOT found in the paper
- Rule 3: NOT found in the paper
- Rule 4: found in the paper (Methods, text before equation (2), p. 54); our own choice: The explicit x_i/N weight form, read from the garbled equation (2).
- Rule 5: found in the paper (English abstract, p. 53); our own choice: gamma = 4, rolling window, minimum of 24 observations, no costs or risk-free rate in the fit.
- Rule 6: our own choice: Monthly rebalancing, one-month holding and the gross cap of 2.

## Notes from extraction to coding
- Month-end series: take the last session of each calendar month in the history passed in; the decision date is the current month-end.
- Fit pairs (x(s), r(s+1)) use only months with s+1 <= t. s needs three earlier month-ends.
- With one scalar theta, define z_s = sum_i x_i(s) * r_i(s+1) / N. The objective mean((1+theta*z_s)^(-3) / (-3)) is concave in theta. Solve by bisection on the derivative mean(z_s * (1+theta*z_s)^(-4)) over the interval where all 1+theta*z_s > 0, clipped to [-100, 100] (numeric choice). If all z_s have the same sign, the bound applies and the gross cap then limits exposure.
- Apply the gross cap of 2 only after computing w_i from the fitted theta; do not constrain theta in the fit.
- If fewer than 24 observations are available, or the cross-sectional standard deviation is zero, hold no positions.
- Interest-rate difference: check the sign convention of the engine's value (base minus quote) and flip it for USD_JPY and USD_CHF so it is foreign minus USD. Use the historical value at s if the engine exposes it, otherwise the current value.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review fx-carry-mikhailov-2018 --match yes` (or `--match no --note "..."`)
