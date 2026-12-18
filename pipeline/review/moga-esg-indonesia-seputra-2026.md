# ESG-Aware Multi-Objective Genetic Algorithm Portfolio for Indonesian Stocks (`moga-esg-indonesia-seputra-2026`)

- Outcome: **not_replicable** on 2026-12-18 (AI-generated, unverified)
- Paper: Optimizing Sustainable Trading Ecosystems in Indonesia: Incorporating ESG Criteria into Genetic Algorithm Objective Functions (Yulius Eka Agung Seputra, Yulius Eka Agung Seputra Yulius Eka Agung Seputra, 2026). https://doi.org/10.6084/m9.figshare.35180947
- Found by: openalex (`doi:10.6084/m9.figshare.35180947`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The core of the paper is a multi-objective genetic algorithm that maximises stock-level ESG scores alongside return and risk for Indonesian equities. ESG scores are not available from free daily price series, and no price-only proxy would test the paper's idea. Only the abstract was available.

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
      `python -m pipeline review moga-esg-indonesia-seputra-2026 --match yes` (or `--match no --note "..."`)
