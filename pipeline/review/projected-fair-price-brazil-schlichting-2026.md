# Projected Fair Price (Graham Fair Value, Compound Capitalization) in Brazil (`projected-fair-price-brazil-schlichting-2026`)

- Outcome: **not_replicable** on 2026-12-23 (AI-generated, unverified)
- Paper: Projected Fair Price: A Compound-capitalization Reinterpretation of Graham's Fair Value for the Brazilian Stock Market (Eduardo Cesar Schlichting, 2026). https://doi.org/10.2139/ssrn.7814298
- Found by: ssrn (`doi:10.2139/ssrn.7814298`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The Projected Fair Price needs five years of earnings per share and book value per share for Brazilian companies, plus effective Selic rates. Free daily price series cannot supply any of these, so the core signal cannot be approximated.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review projected-fair-price-brazil-schlichting-2026 --match yes` (or `--match no --note "..."`)
