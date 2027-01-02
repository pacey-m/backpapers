# Twelve-Month Currency Momentum Winners-minus-Losers (G10) (`fx-momentum-12m-nucera-2024`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Currency Risk Premia Redux (Federico Nucera, Lucio Sarno, Gabriele Zinna, 2024). https://doi.org/10.1093/rfs/hhad049
- Found by: openalex (`doi:10.1093/rfs/hhad049#g10-long-term-currency-momentum`); text used: full text (https://www.wu.ac.at/fileadmin/wu/d/ri/isk/VSFX_2022/Paper/Session_V_2a_Sarno_Currency_Risk_Premia_Redux_0629.pdf), read in memory, references and proofs removed (11,191 characters)
- One of several strategies in this paper: G10 long-term currency momentum: Each month-end, sort the nine G10 currencies against the dollar into five portfolios on their past 12-month excess return; hold the top portfolio long and the bottom one short, equal-weighted, for one month.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines and reports a 12-month currency momentum winners-minus-losers portfolio that can be built from daily G10 rates and interest differentials. It differs enough from the entries already listed: the paper reports a correlation of about 0.25 with one-month momentum and 0.04 with carry.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.47, annual return: 0.0424, annual vol: 0.0895
- Where: Internet Appendix Table A3, Long-Term Momentum panel, CS (high-minus-low) column: 49 currencies, monthly, 11/1983-12/2017, before trading costs.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 1, Introduction (data description)); our own choice: Restricting the universe to the nine non-dollar G10 currencies
- Rule 2: found in the paper (Internet Appendix, Section II, item 3 (Long-Term Momentum))
- Rule 3: found in the paper (Section 3.1, Eq. (14)); our own choice: Approximating the forward premium with the previous month-end interest-rate difference divided by 12
- Rule 4: found in the paper (Internet Appendix, Section II, item 3 (Long-Term Momentum)); our own choice: Compounding the monthly returns; holding cash when history is too short
- Rule 5: found in the paper (Internet Appendix, Section II, item 3 (Long-Term Momentum)); our own choice: Group sizes of 2, 2, 1, 2, 2 for nine currencies
- Rule 6: found in the paper (Section 3.2, Test Assets)

## Notes from extraction to coding
Month-end close = last available session of each calendar month; the decision date's own close is the latest month-end. Build a USD-per-foreign-unit series for every currency (1/price for the USD_XXX pairs). The foreign-minus-US rate is the pair's difference for XXX_USD pairs and its negative for USD_XXX pairs; check the engine's sign convention (a long position in a pair earns base minus quote). Use the rate as of the month-end that starts each month, divided by 12, as a decimal fraction. Target weight in a USD_XXX pair is the negative of the currency weight. Break ties by the order EUR, GBP, AUD, NZD, JPY, CHF, CAD, NOK, SEK (our choice). If a currency lacks a price or rate for the window, leave it out of that month's sort and still take two long and two short; with fewer than five currencies hold cash.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review fx-momentum-12m-nucera-2024 --match yes` (or `--match no --note "..."`)
