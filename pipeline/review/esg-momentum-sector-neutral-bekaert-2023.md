# Sector-Neutral ESG Momentum Portfolio (`esg-momentum-sector-neutral-bekaert-2023`)

- Outcome: **not_replicable** on 2026-12-23 (AI-generated, unverified)
- Paper: Sustainable investment – Exploring the linkage between alpha, ESG, and SDGs (Geert Bekaert, Richard Rothenberg, Miquel Noguer, 2023). https://doi.org/10.1002/sd.2628
- Found by: openalex (`doi:10.1002/sd.2628`); text used: abstract only (open-access PDF: HTTP 403 for https://onlinelibrary.wiley.com/doi/pdfdirect/10.1002/sd.2628)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The core signal is the change in MSCI ESG ratings (ESG momentum), plus SDG footprint scores built from structured and unstructured data. None of this is available from free daily prices, and no price-based series approximates it.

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
      `python -m pipeline review esg-momentum-sector-neutral-bekaert-2023 --match yes` (or `--match no --note "..."`)
