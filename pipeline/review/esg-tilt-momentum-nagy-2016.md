# ESG Tilt and ESG Momentum Strategies (`esg-tilt-momentum-nagy-2016`)

- Outcome: **not_replicable** on 2026-12-23 (AI-generated, unverified)
- Paper: Can ESG Add Alpha? An Analysis of ESG Tilt and Momentum Strategies (Zoltán Nagy, Altaf Kassam, Linda-Eling Lee, 2016). https://doi.org/10.3905/joi.2016.25.2.113
- Found by: openalex (`doi:10.3905/joi.2016.25.2.113`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The supplied abstract describes an unrelated medical case report, so the decision rests on the title and metadata: an ESG tilt and ESG momentum paper (MSCI authors). Its signals use proprietary MSCI ESG ratings and their changes, which no free daily price series can supply.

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
      `python -m pipeline review esg-tilt-momentum-nagy-2016 --match yes` (or `--match no --note "..."`)
