# Two-by-Two Currency Carry Trade (Liquidity Risk Study) (`carry-liquidity-stress-g10-mancini-2013`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: Liquidity in the Foreign Exchange Market: Measurement, Commonality, and Risk Premiums (Loriano Mancini, Angelo Ranaldo, Jan Wrampelmeyer, 2013). https://doi.org/10.1111/jofi.12053
- Found by: openalex (`doi:10.1111/jofi.12053`); text used: full text (https://infoscience.epfl.ch/bitstreams/bb64fd0d-8b3f-415d-a991-e20b033629ca/download), read in memory, references and proofs removed (9,057 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's tradable rule is its carry factor: long the two currencies with the largest interest-rate differential against the dollar and short the two with the smallest, which daily rates and interest rates can test. The liquidity measure needs intraday order flow, and the authors use it to explain returns, not to time the trade.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Table 5, monthly data (Section 5.1)); our own choice: Dropping DKK, which our data does not have
- Rule 2: found in the paper (Section 5.1, equation (12)); our own choice: Central-bank and money-market rates instead of LIBOR
- Rule 3: found in the paper (Section 5.2, risk factors)
- Rule 4: found in the paper (Section 5.2, risk factors); our own choice: Equal weights within each side and 100% of NAV per side
- Rule 5: found in the paper (Section 5.1, after equation (12)); our own choice: Forming the portfolio at month-end

## Notes from extraction to coding
Confirm the sign convention of the engine's rate difference. It should be turned into 'foreign rate minus US rate' for every currency: keep it for AUD_USD, EUR_USD, GBP_USD and NZD_USD (base minus quote), and negate it for USD_CAD, USD_CHF, USD_JPY and USD_SEK. Position in currency c is +0.5 or -0.5; the pair weight equals that position for XXX_USD pairs and its negative for USD_XXX pairs. Break ties by currency code in alphabetical order. If fewer than four currencies have a rate on the decision date, hold no position.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review carry-liquidity-stress-g10-mancini-2013 --match yes` (or `--match no --note "..."`)
