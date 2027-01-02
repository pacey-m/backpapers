# Commodity Futures Triple Screen: Momentum, Term Structure and Idiosyncratic Volatility (`commodity-triple-screen-fuertes-2015-2`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Commodity Strategies Based on Momentum, Term Structure, and Idiosyncratic Volatility (Ana-María Fuertes, Joëlle Miffre, Adrián Fernández-Pérez, 2015). https://doi.org/10.1002/fut.21656
- Found by: openalex (`doi:10.1002/fut.21656`); text used: full text (https://openaccess.city.ac.uk/id/eprint/6418/1/JFM_SSRN_13Jan2014.pdf), read in memory, references and proofs removed (6,816 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines and tests a monthly long-short triple screen on commodity futures (momentum, roll yield, idiosyncratic volatility). All three signals can be computed from our CME futures, with 21 of its 27 markets and a rebuilt stand-in for the S&P-GSCI.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.6873, annual return: 0.0739, annual vol: 0.1079
- Where: Table 4, Long-Short Portfolios, 'Average' column (Panels A to C): triple-screen excess returns, February 1985 to August 2011, gross of costs. Each figure is the average over the separate R = 1, 3, 6 and 12 month portfolios, not the statistic of their combination.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2, Data, p. 5); our own choice: 21 of the 27 markets, the engine's front contract, and the data eligibility condition
- Rule 2: found in the paper (Section 3.2, p. 9); our own choice: compounding of returns and no skipped month
- Rule 3: found in the paper (Section 3.2, p. 9); our own choice: daily averaging and the annualised roll yield
- Rule 4: found in the paper (Section 3.1, p. 8); our own choice: the fixed-weight futures basket standing in for the S&P-GSCI
- Rule 5: found in the paper (Section 3.2, p. 9)
- Rule 6: found in the paper (Section 4.1, p. 13)
- Rule 7: found in the paper (Section 4.1, p. 13); our own choice: rounding of the quintile size and tie handling
- Rule 8: found in the paper (Section 4.1, p. 13)

## Notes from extraction to coding
Compute everything from daily returns, never from back-adjusted price levels. Use the decision date's month-end history to find the window start: the last session of the month R months before the decision month. Returns in the window are those dated after that session.

Eligibility: require a price at or before the window start and at least 80% of the window's sessions with both a return and a roll yield (our numeric choice). Average the roll yield and run the regression on the available days only. Do not forward-fill missing returns as zeros.

Signal ranks: use average ranks for exact ties within a single signal. For total-score ties at a cut-off, give each tied market the fraction (remaining places / number tied) of a full 0.5/n weight. Apply this to the top and bottom cuts separately and net the weights if a market appears in both.

If fewer than 10 markets are eligible for a given R (our choice), that sleeve is flat. The final weight is still the sum of the sleeve weights divided by 4. Markets with no weight get 0. The factor weights are relative and are renormalised each day over the markets that have a return.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review commodity-triple-screen-fuertes-2015-2 --match yes` (or `--match no --note "..."`)
