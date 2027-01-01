# Commodity Futures Triple Screen: Momentum, Term Structure and Idiosyncratic Volatility (`triple-screen-fuertes-2015`)

- Outcome: **failed** on 2027-01-01 (AI-generated, unverified)
- Paper: Commodity Strategies Based on Momentum, Term Structure, and Idiosyncratic Volatility (Ana-María Fuertes, Joëlle Miffre, Adrián Fernández-Pérez, 2015). https://doi.org/10.1002/fut.21656
- Found by: openalex (`doi:10.1002/fut.21656`); text used: full text (https://openaccess.city.ac.uk/id/eprint/6418/1/JFM_SSRN_13Jan2014.pdf), read in memory, references and proofs removed (6,816 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines its triple-screen long-short rule completely, and it can be computed on 21 of its 27 commodity futures from settlement prices and roll yields. The one material change is the volatility benchmark: the S&P-GSCI is replaced by the equal-weighted commodity factor that the authors also test.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.6873, annual return: 0.0739, annual vol: 0.1079
- Where: Table 4, long-short portfolios, 'Average' column: simple average of the statistics of the R = 1, 3, 6 and 12 month triple-screen strategies (27 commodities, S&P-GSCI volatility benchmark, Feb 1985 to Aug 2011, excess returns, gross of costs). It is not the Sharpe ratio of the combined four-portfolio strategy.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 4.1, triple-screen design); our own choice: Universe limited to the 21 available futures; engine's roll rule.
- Rule 2: found in the paper (Section 4.1, discussion of Figure 1); our own choice: Exact month-end anchoring of the window.
- Rule 3: found in the paper (Section 3.2)
- Rule 4: found in the paper (Section 3.2); our own choice: Engine's annualised roll yield instead of the raw log difference.
- Rule 5: found in the paper (Table 2 caption and Section 3.1); our own choice: Equal-weighted commodity factor (authors' Model B) replaces the S&P-GSCI.
- Rule 6: found in the paper (Section 4.1)
- Rule 7: found in the paper (Section 4.1); our own choice: Rounding of the quintile size and tie-breaking.
- Rule 8: found in the paper (Section 2, footnote 4, and Section 3.2)
- Rule 9: found in the paper (Section 4.1, discussion of Figure 1)

## Notes from extraction to coding
Month-end closes are the last session of each calendar month. Momentum = product of (1 + daily return) over the sessions after the month-end R months back, through the decision date, minus 1; use returns, not back-adjusted price levels. The regression window and roll-yield average use the same sessions. Average roll yield needs the daily roll-yield history up to the decision date, handled the same way as in any multi-month average roll-yield strategy; ignore missing days. A future is eligible for a given R only if it has at least 80% of the window's returns and roll-yield readings and a return history reaching back to the window start. N and the ranks are computed over eligible futures only. The market factor is the daily cross-sectional mean of available returns, including the future being regressed. For one-month windows (about 21 observations) the OLS with intercept is still used. Rank ties within one signal can take average ranks. If N < 10 for some R, that sub-portfolio is flat. Average the four sub-portfolios' weight vectors; positions that offset net out.

## Validation
- Code attempts: 1 (passed on the first try: no)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review triple-screen-fuertes-2015 --match yes` (or `--match no --note "..."`)
