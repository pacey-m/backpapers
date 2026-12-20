# Customer-to-Supplier Industry Lead-Lag (Sector ETFs) (`customer-supplier-leadlag-shahrur-2010`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: Return Predictability along the Supply Chain: The International Evidence (Husayn Shahrur, Ying L. Becker, Didier Rosenfeld, 2010). https://doi.org/10.2469/faj.v66.n3.8
- Found by: openalex (`doi:10.2469/faj.v66.n3.8`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract gives a clear lead-lag signal: customer-industry returns predict supplier-industry returns. It can be approximated with US sector ETFs and a hand-set customer-supplier map, tested long-short.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Only the four suppliers get nonzero weights. XLY, XLV, XLF and XLU are signal-only, with weight 0. Skip a month if any needed price is missing.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review customer-supplier-leadlag-shahrur-2010 --match yes` (or `--match no --note "..."`)
