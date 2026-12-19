# Intermediary Stress Timing of Credit and MBS Risk Premia (`intermediary-stress-credit-mbs-haddad-2021`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Do Intermediaries Matter for Aggregate Asset Prices? (Valentin Haddad, Tyler Muir, 2021). https://doi.org/10.1111/jofi.13086
- Found by: openalex (`doi:10.1111/jofi.13086`); text used: abstract only (open-access PDF: HTTP 403 for https://onlinelibrary.wiley.com/doi/pdfdirect/10.1111/jofi.13086)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract says low intermediary health predicts higher returns in asset classes with little household participation, such as credit and MBS. Intermediary capital data is not free, so I use the relative performance of financial stocks as a price proxy and trade credit and MBS against Treasuries.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use month-end adjusted closes. If fewer than 127 sessions of history exist, return zero weights. A proxy value of exactly 0 counts as not weak (all weights 0).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review intermediary-stress-credit-mbs-haddad-2021 --match yes` (or `--match no --note "..."`)
