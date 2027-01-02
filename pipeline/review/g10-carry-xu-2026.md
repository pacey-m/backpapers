# Developed-Currency Carry Long-Short (G10) (`g10-carry-xu-2026`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Prospect Theory and Currency Returns: Empirical Evidence (Qi Lei Xu, Roman Kozhan, Mark Taylor, 2026). https://doi.org/10.1017/s0022109026103469
- Found by: openalex (`doi:10.1017/s0022109026103469#developed-currency-carry-portfolio`); text used: full text (https://www.cambridge.org/core/services/aop-cambridge-core/content/view/0325C341CB05C04D9AC46DB5E8F22156/S0022109026103469a.pdf/div-class-title-prospect-theory-and-currency-returns-empirical-evidence-div.pdf), read in memory, references and proofs removed (17,796 characters)
- One of several strategies in this paper: Developed-currency carry portfolio: The paper's carry benchmark: each month-end, sort the developed-economy currencies into five portfolios by forward discount (interest rate differential), go long the high-interest group and short the low-interest group, and hold for one month.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper forms a carry portfolio on developed-economy currencies (sorted on forward discount) as one of its benchmark strategies and plots its returns, and our currency data can build it. Its signal is the interest-rate difference, which is distinct from the prospect-theory entry already in the library.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section III.A, Data); our own choice: Restricting to the nine G10 currencies available to us (no Danish krone or pre-euro currencies).
- Rule 2: found in the paper (Figure 2 caption); our own choice: Using interest-rate data in place of forward quotes.
- Rule 3: found in the paper (Section IV.A, portfolio formation); our own choice: The paper states this for its portfolio sorts; the carry benchmark's own description is in the unavailable supplement.
- Rule 4: found in the paper (Figure 2, Graph B (carry trade portfolios)); our own choice: Two currencies in each extreme portfolio out of nine, and the alphabetical tie-break.
- Rule 5: our own choice: Equal weights with 100% of NAV on each side.

## Notes from extraction to coding
Work out each foreign currency's rate minus the USD rate from the engine's pair-level differential, and check the engine's sign convention first. If it is base minus quote, XXX_USD pairs (AUD, EUR, GBP, NZD) use it as is and USD_XXX pairs (CAD, CHF, JPY, NOK, SEK) use its negative. Weights for USD_XXX pairs are the negative of the currency position. Use the latest differential available on or before the decision date; no price history or warm-up is needed beyond that. If a currency has no differential on a date, leave it out of that month's ranking; if fewer than four are available, hold nothing. Sort with a stable order (differential, then currency code) so ties are deterministic.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review g10-carry-xu-2026 --match yes` (or `--match no --note "..."`)
