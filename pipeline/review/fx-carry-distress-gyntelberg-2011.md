# G10 FX Carry: Long High-Rate, Short Low-Rate Currencies (`fx-carry-distress-gyntelberg-2011`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: FX strategies in periods of distress (Jacob Gyntelberg, Andreas Schrimpf, 2011). https://econpapers.repec.org/article/bisbisqtr/1112e.htm
- Found by: openalex (`title:fx strategies in periods of distress`); text used: full text (https://www.bis.org/publications/fx-strategies-periods-distress_1.pdf), read in memory, references and proofs removed (4,679 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines a monthly long-short carry portfolio in full (sort on interest differential, long the top quarter, short the bottom quarter, equal weights) and reports its returns. The signal can be computed exactly for the G10 part of its currency universe.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: 0.074, annual vol: 0.099
- Where: Table 1, p. 34, 'Carry trade' row: 25 currencies against the USD, long top 25% and short bottom 25%, equal weights, monthly, January 1985 to September 2011, adjusted for bid-ask spreads. The Sharpe ratio appears only as a bar in Graph 2, with no number.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 'Risk-return profiles for different strategies', p. 32); our own choice: Restricting the universe to the nine non-dollar G10 currencies.
- Rule 2: found in the paper (Section 'Risk-return profiles for different strategies', p. 32); our own choice: Dropping a currency with no value on the date.
- Rule 3: found in the paper (Section 'Risk-return profiles for different strategies', p. 33); our own choice: Rounding a quarter of nine to two; alphabetical tie-break.
- Rule 4: found in the paper (Section 'Risk-return profiles for different strategies', p. 33); our own choice: Each side sized at 100% of NAV.
- Rule 5: found in the paper (Section 'Risk-return profiles for different strategies', p. 33)

## Notes from extraction to coding
Check the sign convention of the engine's rate difference before ranking. The signal must be foreign rate minus USD rate for all nine currencies: if the engine gives base minus quote, use it as is for EUR_USD, GBP_USD, AUD_USD and NZD_USD, and negate it for the five USD_XXX pairs. Then map currency positions back to pair weights, negating again for USD_XXX pairs (long JPY = -0.5 on USD_JPY). The number per side is round(0.25 * number of currencies with a signal), which is 2 with all nine. If fewer than four currencies have a signal, hold nothing. Return explicit zero weights for unselected pairs. Gross exposure is exactly 2.0, the engine's limit, so avoid floating-point overshoot.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review fx-carry-distress-gyntelberg-2011 --match yes` (or `--match no --note "..."`)
