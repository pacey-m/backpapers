# Currency Prospect-Theory Value Long-Short (G10) (`fx-prospect-theory-xu-2026`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Prospect Theory and Currency Returns: Empirical Evidence (Qi Lei Xu, Roman Kozhan, Mark Taylor, 2026). https://doi.org/10.1017/s0022109026103469
- Found by: openalex (`doi:10.1017/s0022109026103469`); text used: full text (https://www.cambridge.org/core/services/aop-cambridge-core/content/view/0325C341CB05C04D9AC46DB5E8F22156/S0022109026103469a.pdf/div-class-title-prospect-theory-and-currency-returns-empirical-evidence-div.pdf), read in memory, references and proofs removed (17,796 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states and tests a monthly long-short currency portfolio sorted on a prospect-theory value computed only from past spot exchange rate returns. It can be built on nine of the ten currencies the authors' sample holds after 1999.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.59, annual return: 0.0504, annual vol: None
- Where: Section IV.A text and Table 3, Panel A, PTP column (currency excess returns): 0.42% per month (5.04% a year), Sharpe ratio 0.17 monthly, 0.59 annualised. Low-minus-high TK quintile portfolio of the 15 developed-economy currencies, January 1990 to February 2018, before transaction costs.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section III.A, Data); our own choice: Nine of the currencies only; the Danish krone is not available.
- Rule 2: found in the paper (Section III.A, Data)
- Rule 3: found in the paper (Section III.B, p. 11)
- Rule 4: found in the paper (Section III.B, parameter values)
- Rule 5: found in the paper (Section III.B, equation (1))
- Rule 6: found in the paper (Section IV.A, portfolio construction); our own choice: Two currencies in each extreme portfolio when sorting nine currencies.
- Rule 7: found in the paper (Section IV.A, Table 3 discussion); our own choice: Equal weights within each side and 100% of NAV per side.
- Rule 8: found in the paper (Section IV.A, portfolio construction)

## Notes from extraction to coding
Request at least about 1,450 weekdays of history so that 61 month-end prices are always available; the ECB data start in 1999, so the full backtest is possible. The month-end of the decision date is the decision date's own close. Invert USD_xxx prices before computing returns; do not just negate the returns. Returns are decimal fractions. A return of exactly zero counts as non-negative (its value is zero). For ties in TK, break them by the order of the instrument list. If fewer than 5 currencies can be ranked, hold nothing. The pair weight for USD_xxx is the negative of the foreign-currency weight, so a long foreign currency in P1 means a negative weight in USD_JPY and similar pairs. Gross exposure is exactly 2.0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review fx-prospect-theory-xu-2026 --match yes` (or `--match no --note "..."`)
