# G10 Currency Value via 2.5-Year Reversal (`fx-ltr-value-g10-asness-2015`)

- Outcome: **failed** on 2026-12-20 (AI-generated, unverified)
- Paper: Fact, Fiction, and Value Investing (Clifford S. Asness, Andrea Frazzini, Ronen Israel, Tobias J. Moskowitz, 2015). https://doi.org/10.3905/jpm.2015.42.1.034
- Found by: openalex (`doi:10.3905/jpm.2015.42.1.034#g10-fx-long-term-reversal-value`); text used: abstract only (no open full text)
- One of several strategies in this paper: G10 FX long-term reversal value: Monthly, long the G10 currency pairs with the weakest past ~2.5-year return and short the strongest, equal weights, as a price-only proxy for currency value.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's currency value strategy can be proxied with a price-only long-term reversal rule on G10 pairs (long the weakest 2.5-year performers, short the strongest), which is testable with the forex engine and is distinct from the main entry.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Need at least 630 weekdays of history at the first decision (the engine supplies up to ~700 sessions). Currency return sign flips for USD_X pairs. Weights per pair: +/-1/6 per selected currency, mapped to pair direction. If two currencies tie, break by instrument order.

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
      `python -m pipeline review fx-ltr-value-g10-asness-2015 --match yes` (or `--match no --note "..."`)
