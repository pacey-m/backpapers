# Optimal Currency Carry Portfolio (Rate Spread, Carry Sign and 3-Month Momentum) (`fx-carry-mikhailov-2018`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: THE YIELD OF THE CARRY TRADE STRATEGY (A. Yu. Mikhailov, 2018). https://doi.org/10.26794/2587-5671-2018-22-3-52-63
- Found by: openalex (`doi:10.26794/2587-5671-2018-22-3-52-63`); text used: full text (https://cyberleninka.ru/article/n/dohodnost-strategii-carry-trade/pdf), read in memory
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's main portfolio sets currency weights from three signals (rate differential, its sign and 3-month momentum) with coefficients fitted to maximise CRRA utility, and all three can be built from daily G10 rates. Brazil, China and Russia are not in our data, and several estimation details are unstated.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: 0.443, annual vol: 0.3289
- Where: Table on p. 58, row 'FD, MOM, SIGN' (mean 44.30, standard deviation 32.89). The table does not state units or that the figures are annualised; we read them as annual percentages. The text on p. 59 separately mentions 10% for the optimal portfolio over 2013-2018. No Sharpe ratio is reported. The sample includes BRL, CNY and RUB.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (English abstract, p. 53); our own choice: Dropping Brazil, China and Russia because they are not in the data
- Rule 2: our own choice: Monthly month-end rebalancing
- Rule 3: found in the paper (Methods, variables list, p. 58); our own choice: Value 0 when the differential is exactly zero
- Rule 4: found in the paper (Methods, variables list, p. 58); our own choice: Interest differential as the forward discount; sample standard deviation
- Rule 5: NOT found in the paper
- Rule 6: NOT found in the paper
- Rule 7: found in the paper (English abstract, p. 53, and Methods, equation 1, p. 54); our own choice: Risk aversion 4, rolling window, minimum 12 months, past differential fallback, no cost or risk-free term
- Rule 8: our own choice: Gross exposure cap of 2 and the mapping to market-convention pairs

## Notes from extraction to coding
Month-end prices are the last session of each calendar month in the window. The decision date is the latest month-end. A past month s needs month-ends s-3 and s+1 inside the window.

Maximise the concave objective with damped Newton iterations in numpy, starting at a=b=c=0. Backtrack whenever any 1+r_p <= 0 or the objective does not improve. Add a very small ridge (for example 1e-8) to the Hessian, or use a pseudo-inverse, in case signals are collinear. Stop after at most 100 iterations. Bound each coefficient to [-100, 100] as a numerical safeguard.

If the cross-sectional standard deviation of FD or MOM is zero, set that signal to 0 for that date. If fewer than 12 estimation months are available, hold nothing.

For past interest differentials, use actual history if the engine interface exposes it. Do not rely on state stored between calls. Otherwise use the decision date's differentials, as rule 7 says. Check the sign convention of the pair differential: d must be foreign minus US.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review fx-carry-mikhailov-2018 --match yes` (or `--match no --note "..."`)
