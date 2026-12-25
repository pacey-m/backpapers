# G10 Carry Trade with Liquidity-Stress Proxy Filter (`carry-liquidity-stress-g10-mancini-2013`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Liquidity in the Foreign Exchange Market: Measurement, Commonality, and Risk Premiums (Loriano Mancini, Angelo Ranaldo, Jan Wrampelmeyer, 2013). https://doi.org/10.1111/jofi.12053
- Found by: openalex (`doi:10.1111/jofi.12053`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract says carry-trade returns carry a priced liquidity risk. No full text or intraday liquidity measure is available, so I implement a G10 carry trade that is cut when a daily-data FX illiquidity proxy spikes. Details are our assumptions.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Interest differential sign: assume the engine's pair differential is base rate minus quote rate (the carry earned by being long the pair). Currency rate vs USD for the base currency = diff; for a USD_xxx pair, the currency is the quote, so its rate-minus-USD = -diff. Skip the filter and hold the carry portfolio if fewer than 270 weekdays of history are available. Drop the first-decision case gracefully.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review carry-liquidity-stress-g10-mancini-2013 --match yes` (or `--match no --note "..."`)
