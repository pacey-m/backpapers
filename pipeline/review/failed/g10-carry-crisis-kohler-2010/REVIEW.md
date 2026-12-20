# G10 Currency Carry Trade (interest differentials and crisis-time exchange rates) (`g10-carry-crisis-kohler-2010`)

- Outcome: **failed** on 2026-12-19 (AI-generated, unverified)
- Paper: Exchange Rates During Financial Crises (Marion Kohler, 2010). https://www.bis.org/publ/qtrpdf/r_qt1003f.htm
- Found by: openalex (`title:exchange rates during financial crises`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract says interest rate differentials explain crisis-time exchange rate moves through carry-trade activity. The tradable core is a G10 carry strategy, which the engine supports directly with pair-level interest differentials.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Build a currency-level rate vector from the pairs' interest differentials (sign flipped for USD-base pairs; USD=0). Weight per currency is +1/6 for top 3 and -1/6 for bottom 3. Map to pair weights: for EUR, GBP, AUD, NZD (USD-quote pairs) pair weight = currency weight; for JPY, CHF, CAD, NOK, SEK (USD-base pairs) pair weight = minus currency weight. USD's own weight is ignored, so net USD exposure absorbs the remainder.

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
      `python -m pipeline review g10-carry-crisis-kohler-2010 --match yes` (or `--match no --note "..."`)
