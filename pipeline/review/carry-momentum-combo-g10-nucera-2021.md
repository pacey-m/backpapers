# G10 Currency Carry: High-Minus-Low Interest Rate Sort (`carry-momentum-combo-g10-nucera-2021`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: Currency Risk Premia Redux (Federico Nucera, Lucio Sarno, Gabriele Zinna, 2024). https://doi.org/10.1093/rfs/hhad049
- Found by: openalex (`doi:10.1093/rfs/hhad049`); text used: full text (https://www.repository.cam.ac.uk/bitstreams/9a6c78e9-f99e-47c8-842a-9d2568e1857c/download), read in memory, references and proofs removed (8,624 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper does not combine carry and momentum ranks; its main pricing result is a full-sample latent-factor model that the authors say is not tradable in real time. Its tradable, fully described sorts include carry, which the paper singles out as the dominant strategy, and this can be tested on G10 currencies.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: 0.073, annual vol: None
- Where: Section 3.1, p. 17: average excess return of the carry high-minus-low portfolio, 49-currency universe, 1983-2017. The main text gives no Sharpe ratio for this raw portfolio (summary statistics are in Internet Appendix Table A3). The 0.854 in Table 4, Panel D belongs to a denoised carry factor, not to this portfolio.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Introduction, p. 4); our own choice: Restriction to the G10 currencies
- Rule 2: found in the paper (Section 2.1, p. 14); our own choice: Money-market rate differential instead of the forward premium
- Rule 3: found in the paper (Section 2.2, p. 15); our own choice: Two currencies in each extreme group
- Rule 4: found in the paper (Section 3.1, p. 17); our own choice: Leg size of 100% of NAV
- Rule 5: found in the paper (Introduction, p. 4); our own choice: Absence of filters and stops follows from the plain sort

## Notes from extraction to coding
Use the engine's per-pair annual interest-rate difference on the decision date and express every value as foreign rate minus USD rate. Check the engine's sign convention: for USD_JPY, USD_CHF, USD_CAD, USD_NOK and USD_SEK the base currency is the dollar, so the foreign-minus-USD differential is the negative of a base-minus-quote value, and a long position in the foreign currency is a negative weight on the pair. EUR_USD, GBP_USD, AUD_USD and NZD_USD need no flip. Break ties by currency code in alphabetical order. No price history is needed for the signal. If fewer than five currencies have a rate available, hold nothing.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review carry-momentum-combo-g10-nucera-2021 --match yes` (or `--match no --note "..."`)
