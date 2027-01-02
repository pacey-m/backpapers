# One-Month Currency Momentum Winners-minus-Losers (G10) (`fx-momentum-g10-nucera-2024`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Currency Risk Premia Redux (Federico Nucera, Lucio Sarno, Gabriele Zinna, 2024). https://doi.org/10.1093/rfs/hhad049
- Found by: openalex (`doi:10.1093/rfs/hhad049#g10-short-term-currency-momentum`); text used: full text (https://www.wu.ac.at/fileadmin/wu/d/ri/isk/VSFX_2022/Paper/Session_V_2a_Sarno_Currency_Risk_Premia_Redux_0629.pdf), read in memory, references and proofs removed (11,191 characters)
- One of several strategies in this paper: G10 short-term currency momentum: Each month-end, sort the nine G10 currencies against the dollar into five portfolios on their past 1-month excess return; hold the top portfolio long and the bottom one short, equal-weighted, for one month.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The authors state and test a one-month currency momentum portfolio (top minus bottom quintile on last month's excess return, rebalanced monthly). It can be computed from our daily spot rates and interest differentials, on the G10 part of their currency universe.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.77, annual return: 0.0693, annual vol: 0.09
- Where: Internet Appendix Table A3, Short-Term Momentum panel, column CS (P5 minus P1): 49 currencies, November 1983 to December 2017, monthly, before trading costs.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 1, Introduction (data description)); our own choice: Restricting the universe to the nine G10 currencies, as the engine has no others.
- Rule 2: found in the paper (Internet Appendix Section II, item 2, Short-Term Momentum)
- Rule 3: found in the paper (Internet Appendix Section II, item 2, Short-Term Momentum); our own choice: Building the excess return from the spot change plus the rate difference divided by 12 instead of forward rates.
- Rule 4: found in the paper (Internet Appendix Section II, item 2, Short-Term Momentum); our own choice: Two currencies in each corner portfolio.
- Rule 5: found in the paper (Section 3.2, Test Assets)
- Rule 6: found in the paper (Internet Appendix Section II, item 2, Short-Term Momentum)

## Notes from extraction to coding
Month-end is the last weekday session of the calendar month. The first decision needs two month-ends (the current and previous one) and the rate difference on the previous one; before that, hold nothing. Check the unit of the engine's rate difference and convert it to an annual fraction before dividing by 12. Also check its sign convention (expected base minus quote) so that d is always foreign minus USD. Break ties by the order EUR, JPY, GBP, CHF, CAD, AUD, NZD, NOK, SEK. If a currency lacks a price or rate, leave it out of the ranking and keep two per leg; if fewer than five currencies are valid, hold nothing. Gross exposure is exactly 2.0, which is at the engine's limit, so avoid rounding that pushes it above.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review fx-momentum-g10-nucera-2024 --match yes` (or `--match no --note "..."`)
