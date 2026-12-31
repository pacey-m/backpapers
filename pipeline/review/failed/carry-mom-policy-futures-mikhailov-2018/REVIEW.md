# Parametric Carry and Momentum Policy on Futures (`carry-mom-policy-futures-mikhailov-2018`)

- Outcome: **failed** on 2026-12-31 (AI-generated, unverified)
- Paper: THE YIELD OF THE CARRY TRADE STRATEGY (A. Yu. Mikhailov, 2018). https://doi.org/10.26794/2587-5671-2018-22-3-52-63
- Found by: openalex (`doi:10.26794/2587-5671-2018-22-3-52-63#parametric-carry-and-momentum-policy-on-futures`); text used: full text (https://cyberleninka.ru/article/n/dohodnost-strategii-carry-trade/pdf), read in memory
- One of several strategies in this paper: Parametric carry and momentum policy on futures: The same rule on non-currency futures (ES=F, NQ=F, ZN=F, ZB=F, CL=F, NG=F, GC=F, HG=F, ZC=F, ZS=F): monthly long-short weights from standardised roll yield, its sign and 3-month return, with coefficients fitted by CRRA utility.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper sets out a parametric portfolio policy that maximises CRRA utility over three characteristics (sign of the forward discount, standardised forward discount and 3-month momentum). Roll yield and futures returns supply the same three inputs, so the authors' rule can be applied to non-currency futures.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: our own choice: Choice of the ten futures markets and monthly rebalancing; the paper uses currencies.
- Rule 2: found in the paper (Methods, list of variables, p. 58); our own choice: Roll yield in place of the forward discount; 0 when exactly zero.
- Rule 3: NOT found in the paper
- Rule 4: NOT found in the paper
- Rule 5: found in the paper (Methods, equation (2) and text, p. 54)
- Rule 6: found in the paper (English abstract, p. 53; equation (1), p. 54); our own choice: gamma = 4; costs and risk-free rate left out of the objective.
- Rule 7: NOT found in the paper
- Rule 8: our own choice: Gross exposure cap of 2 and monthly holding period.

## Notes from extraction to coding
Month t signals are paired with each market's close-to-close return from month-end t to month-end t+1. Only pairs where t+1 is on or before the decision date may be used.

The estimation needs the roll yield at past month-ends. Read it for past dates (up to the decision date) if the interface allows. If it only exposes the current value, store the value at each call and fit on the stored months; the 12-month minimum then delays the first positions.

Maximise with damped Newton steps in numpy, starting from theta = 0. Backtrack so that 1 + r stays positive in every sample month and utility does not fall. The problem is concave. Add a tiny ridge (1e-8) to the Hessian if it is singular, and stop when the step norm is below 1e-8 or after 100 iterations.

Use the sample standard deviation (ddof=1) for the cross-sectional standardisation. If it is zero, set that signal to 0. Markets with missing data get weight 0 and are excluded from N.

## Validation
- Code attempts: 1 (passed on the first try: no)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review carry-mom-policy-futures-mikhailov-2018 --match yes` (or `--match no --note "..."`)
