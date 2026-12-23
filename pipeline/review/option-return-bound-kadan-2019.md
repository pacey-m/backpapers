# Option-Implied Lower Bound on Expected Stock Returns (`option-return-bound-kadan-2019`)

- Outcome: **not_replicable** on 2026-12-23 (AI-generated, unverified)
- Paper: A Bound on Expected Stock Returns (Ohad Kadan, Xiaoxiao Tang, 2019). https://doi.org/10.1093/rfs/hhz075
- Found by: openalex (`doi:10.1093/rfs/hhz075`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper's signal is a lower bound on expected stock returns computed from prices of options (across strikes) on each stock. No free daily price series can provide that; the other abstract-level findings (beta, book-to-market, size, momentum) are only descriptive correlates of the bound.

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
      `python -m pipeline review option-return-bound-kadan-2019 --match yes` (or `--match no --note "..."`)
