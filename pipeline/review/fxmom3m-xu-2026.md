# Developed-Currency 3-Month Momentum Long-Short (G10) (`fxmom3m-xu-2026`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Prospect Theory and Currency Returns: Empirical Evidence (Qi Lei Xu, Roman Kozhan, Mark Taylor, 2026). https://doi.org/10.1017/s0022109026103469
- Found by: openalex (`doi:10.1017/s0022109026103469#developed-currency-3-month-momentum`); text used: full text (https://www.cambridge.org/core/services/aop-cambridge-core/content/view/0325C341CB05C04D9AC46DB5E8F22156/S0022109026103469a.pdf/div-class-title-prospect-theory-and-currency-returns-empirical-evidence-div.pdf), read in memory, references and proofs removed (17,796 characters)
- One of several strategies in this paper: Developed-currency 3-month momentum: The paper's momentum benchmark: each month-end, sort the developed-economy currencies by cumulative spot return over the past 3 months, go long the top group and short the bottom group, and hold for one month.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines a 3-month currency momentum signal, forms a momentum portfolio from it and plots its cumulative return next to its main strategy. It can be built on G10 currency pairs, and its signal differs from the prospect-theory and carry entries.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section III.A, Data); our own choice: Restricted to the nine non-dollar G10 currencies available to the engine.
- Rule 2: found in the paper (Section III.C, Currency Excess Returns and Control Variables); our own choice: Including the month just ending, where the printed lag indices are ambiguous.
- Rule 3: found in the paper (Section IV.A, portfolio construction); our own choice: Applying the five-portfolio sort to momentum, with two currencies in each extreme group.
- Rule 4: found in the paper (Section IV.A, discussion of Figure 3); our own choice: Equal weights, 100% of NAV per side, winners long and losers short as in standard momentum.
- Rule 5: found in the paper (Section IV.A, portfolio construction)

## Notes from extraction to coding
Build month-end prices from the history passed in: the last available observation of each calendar month up to and including the decision date. Four month-end values are needed; if there are fewer, hold nothing. Invert the USD_XXX prices before computing returns. The signal is the arithmetic sum of the three monthly simple returns, not the compounded return. A currency with a missing value is left out of the ranking that month. Break exact ties by the order of the universe list. Gross exposure is exactly 2.0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review fxmom3m-xu-2026 --match yes` (or `--match no --note "..."`)
