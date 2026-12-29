# G10 Currency Carry Spread Portfolio (`carry-momentum-combo-g10-nucera-2021`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: Currency Risk Premia Redux (Federico Nucera, Lucio Sarno, Gabriele Zinna, 2024). https://doi.org/10.1093/rfs/hhad049
- Found by: openalex (`doi:10.1093/rfs/hhad049`); text used: full text (https://www.repository.cam.ac.uk/bitstreams/9a6c78e9-f99e-47c8-842a-9d2568e1857c/download), read in memory, references and proofs removed (8,624 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's tradable strategies are single-sort currency spread portfolios, and carry, which it treats as the dominant one, can be built from daily G10 prices and interest rates. Its three-factor pricing kernel is estimated on the full sample from 46 portfolios, many needing macro data, so it is not a real-time rule.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: 0.073, annual vol: None
- Where: Section 3.1, p. 17: carry high-minus-low portfolio, 49 currencies, November 1983 to December 2017, average excess return per year. The main text gives no Sharpe ratio for this portfolio.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Introduction, p. 4); our own choice: Restriction to the nine G10 currencies
- Rule 2: found in the paper (Section 2.1, p. 14); our own choice: Using interest rates in place of forward rates
- Rule 3: found in the paper (Section 2.2, p. 15); our own choice: Two currencies in each of P1 and P5
- Rule 4: found in the paper (Section 3.1, p. 17)
- Rule 5: found in the paper (Section 2.2, footnote 13, p. 15)

## Notes from extraction to coding
Check the engine's sign convention for the pair rate difference: the signal must be foreign rate minus US rate for every currency, so flip the sign for USD_JPY, USD_CHF, USD_CAD, USD_NOK and USD_SEK. Then flip the weight sign for those pairs too (long JPY = negative USD_JPY). Break ties by the order in the universe list. If a currency has no rate on the decision date, leave it out of the ranking. If fewer than four currencies are available, return zero weights. No warm-up is needed beyond a valid rate.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review carry-momentum-combo-g10-nucera-2021 --match yes` (or `--match no --note "..."`)
