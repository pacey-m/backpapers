# Capacity Overhang Long-Short (Stochastic Frontier) (`capacity-overhang-ls-aretz-2018`)

- Outcome: **not_replicable** on 2026-12-22 (AI-generated, unverified)
- Paper: Real Options Models of the Firm, Capacity Overhang, and the Cross Section of Stock Returns (Kevin Aretz, Peter F. Pope, 2018). https://doi.org/10.1111/jofi.12617
- Found by: openalex (`doi:10.1111/jofi.12617`); text used: abstract only (open-access PDF: HTTP 403 for https://onlinelibrary.wiley.com/doi/pdfdirect/10.1111/jofi.12617)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The capacity overhang signal comes from a stochastic frontier model fitted to firm accounting data (installed capacity, investment, sales and similar items), which daily prices cannot supply. Only the abstract was available, and it describes a cross-sectional stock return anomaly.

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
      `python -m pipeline review capacity-overhang-ls-aretz-2018 --match yes` (or `--match no --note "..."`)
