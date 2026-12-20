# Composite FX Style Portfolio (Carry, Momentum, Value) (`fx-composite-style-kroencke-2013`)

- Outcome: **failed** on 2026-12-19 (AI-generated, unverified)
- Paper: International Diversification Benefits with Foreign Exchange Investment Styles (Tim Alexander Kroencke, Felix Schindler, Andreas Schrimpf, 2013). https://doi.org/10.1093/rof/rft047
- Found by: openalex (`doi:10.1093/rof/rft047`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a composite of FX carry, momentum and value styles. These can be built from G10 currency pairs with their interest-rate differences, with a price-based proxy for value. Only the abstract was available, so details are filled with standard choices.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Compute currency-level scores first, then map to pair weights. For USD_XXX pairs, long XXX = short the pair. Interest difference per pair is given as base minus quote rate, so for USD_XXX the XXX-minus-USD carry is the negative of it. Skip months with insufficient history (need 500 weekdays for value). Dollar-neutral per style; no USD position needed.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: validation: validation did not finish within 900 s; weights() is too slow or never returns
- Attempt 2 failed: validation: validation did not finish within 900 s; weights() is too slow or never returns

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review fx-composite-style-kroencke-2013 --match yes` (or `--match no --note "..."`)
