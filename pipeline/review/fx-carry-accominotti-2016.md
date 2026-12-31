# Interwar Currency Carry Trade: Two High-Rate minus Two Low-Rate Currencies (`fx-carry-accominotti-2016`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: If You're So Smart: John Maynard Keynes and Currency Speculation in the Interwar Years (Olivier Accominotti, David Chambers, 2016). https://doi.org/10.1017/s0022050716000589
- Found by: openalex (`doi:10.1017/s0022050716000589`); text used: full text (https://eprints.lse.ac.uk/64722/1/Accominotti_If%20you%20are%20so%20smart.pdf), read in memory, references and proofs removed (11,322 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's carry trade only needs a monthly ranking of currencies by interest-rate differential, which our daily currency data and rates support. The currency set must be today's G10 instead of the interwar currencies.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.38, annual return: 0.0665, annual vol: 0.1759
- Where: Table 3, Panel A (1920:01-1939:07), CARRY after transaction costs, nine interwar currencies; the return is a mean annualised log excess return. Before costs the Sharpe ratio is 0.57. The text also cites 0.56 for the same carry rule on G10 currencies over 1985-2012, taken from another work by the authors.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 'Profitability of Technical Currency Strategies, 1920-1939'); our own choice: The G10 currencies replace the paper's nine interwar currencies
- Rule 2: found in the paper (Section 'Profitability of Technical Currency Strategies', ranking criterion (i)); our own choice: Interest-rate differences against the US dollar stand in for forward discounts against sterling
- Rule 3: found in the paper (Section 'Profitability of Technical Currency Strategies')
- Rule 4: found in the paper (Appendix, 'High minus Low Strategies'); our own choice: Expressed as pairs against the US dollar
- Rule 5: found in the paper (Appendix, 'High minus Low Strategies')

## Notes from extraction to coding
Build a value per currency: for XXX_USD pairs use the pair's interest-rate difference as given (XXX minus USD). For USD_XXX pairs negate it. USD = 0. Confirm the sign convention of the engine's rate difference (base minus quote). Sort in descending order with a stable tie-break in the order USD, EUR, JPY, GBP, CHF, CAD, AUD, NZD, NOK, SEK. Take the first two as long and the last two as short. Convert currency weights to pair weights (+w for XXX_USD, -w for USD_XXX) and drop the USD entry. Gross pair exposure is 2.0, or 1.5 when USD is in either group. Return a zero weight for every unselected pair. If a currency has no rate on the decision date, leave it out of the ranking. If fewer than four currencies are available, hold nothing. No lookback is needed, so trade from the first month-end.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review fx-carry-accominotti-2016 --match yes` (or `--match no --note "..."`)
