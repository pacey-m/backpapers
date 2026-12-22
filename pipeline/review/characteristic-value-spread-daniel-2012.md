# Book-to-Market Characteristic Spread: Small Value minus Small Growth (`characteristic-value-spread-daniel-2012`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Testing Factor-Model Explanations of Market Anomalies (Kent Daniel, 2012). https://doi.org/10.1561/104.00000003
- Found by: openalex (`doi:10.1561/104.00000003`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. From the abstract only, the paper concerns the size and book-to-market characteristic premia. The closest implementable test is a dollar-neutral ETF spread of small value against small growth. Betas, accounting data and the paper's loading-sorted portfolios cannot be built from free daily prices.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Rebalance monthly to exactly +0.5/-0.5 weights. Warm-up needs no lookback.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review characteristic-value-spread-daniel-2012 --match yes` (or `--match no --note "..."`)
