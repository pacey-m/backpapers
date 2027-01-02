# Currency Prospect-Theory Value Long-Short (G10) (`fx-prospect-theory-xu-2026`)

- Outcome: **failed** on 2027-01-02 (AI-generated, unverified)
- Paper: Prospect Theory and Currency Returns: Empirical Evidence (Qi Lei Xu, Roman Kozhan, Mark Taylor, 2026). https://doi.org/10.1017/s0022109026103469
- Found by: openalex (`doi:10.1017/s0022109026103469`); text used: full text (https://www.cambridge.org/core/services/aop-cambridge-core/content/view/0325C341CB05C04D9AC46DB5E8F22156/S0022109026103469a.pdf/div-class-title-prospect-theory-and-currency-returns-empirical-evidence-div.pdf), read in memory, references and proofs removed (17,806 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines a monthly long-short currency portfolio sorted on a prospect-theory value that needs only past spot exchange rates. Our G10 pairs cover nine of the ten developed currencies it trades after 1999.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.59, annual return: 0.0504, annual vol: None
- Where: Section IV.A text and Table 3, Panel A, column PTP: low-minus-high TK portfolio of currency excess returns, 15 developed-economy currencies, January 1990 to February 2018, before transaction costs (0.42% a month, monthly Sharpe 0.17, stated as 0.59 a year).

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section III.A, Data); our own choice: Restricting to the nine currencies available to us (no Danish krone or legacy euro-area currencies).
- Rule 2: found in the paper (Section III.B, Currency Prospect-Theory Value)
- Rule 3: found in the paper (Section III.B, equation (1) and parameter values)
- Rule 4: found in the paper (Section IV.A, portfolio construction); our own choice: Two currencies in each extreme portfolio out of nine.
- Rule 5: found in the paper (Section IV.A, Table 3 discussion); our own choice: Equal weighting within each side and 100% of NAV per side.
- Rule 6: found in the paper (Section IV.A, portfolio construction)

## Notes from extraction to coding
Request at least 61 calendar months of daily history (about 1,400 weekday sessions). Month-end values are the last non-missing price in each calendar month; the decision date supplies the current month's value. Invert USD_XXX prices before computing returns, then flip the weight sign for those pairs when returning targets. A zero return has v = 0 and can be counted with the gains; it does not change any other decision weight. w(0) = 0 and w(1) = 1 (use the formula safely at p = 0). Break exact TK ties by the order of the instrument list. If any currency lacks 61 month-ends, rank only those that have them and keep two per side, and stay in cash if fewer than five qualify (not expected with ECB data from 1999). The interest differential is not used in the signal.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review fx-prospect-theory-xu-2026 --match yes` (or `--match no --note "..."`)
