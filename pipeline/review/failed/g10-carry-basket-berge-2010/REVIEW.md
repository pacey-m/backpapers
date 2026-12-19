# G10 Currency Carry Basket (Berge-Jorda-Taylor) (`g10-carry-basket-berge-2010`)

- Outcome: **failed** on 2026-12-19 (AI-generated, unverified)
- Paper: Currency Carry Trades (Travis J. Berge, Òscar Jordà, Alan M. Taylor, 2010). https://doi.org/10.1086/658309
- Found by: openalex (`doi:10.1086/658309`); text used: abstract only (open-access PDF: HTTP 403 for https://doi.org/10.3386/w16491)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper analyses G10 currency carry trades (long high-yield, short low-yield currencies), which the forex engine supports directly with interest-rate differences. Only the abstract is available, so details are assumed.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Interest rate of currency X relative to USD: for X_USD pairs the pair's rate difference (base minus quote) equals X minus USD; for USD_X pairs the difference equals USD minus X, so negate. USD rate = 0. If USD is in the long or short set, give it weight 1/3 implicitly by simply not trading it; the other legs stay at 1/3 each (net USD exposure results).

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
      `python -m pipeline review g10-carry-basket-berge-2010 --match yes` (or `--match no --note "..."`)
