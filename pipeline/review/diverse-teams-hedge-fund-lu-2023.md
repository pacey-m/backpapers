# Allocating to Diverse Hedge Fund Teams (`diverse-teams-hedge-fund-lu-2023`)

- Outcome: **not_replicable** on 2026-12-23 (AI-generated, unverified)
- Paper: Diverse Hedge Funds (Yan Lu, Narayan Y. Naik, Melvyn Teo, 2023). https://doi.org/10.1093/rfs/hhad064
- Found by: openalex (`doi:10.1093/rfs/hhad064`); text used: abstract only (open-access PDF: HTTP 403 for https://academic.oup.com/rfs/advance-article-pdf/doi/10.1093/rfs/hhad064/51102701/hhad064.pdf)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper's implied strategy is to allocate to hedge fund teams ranked by diversity. That ranking needs manager biographies and hedge fund databases, which no free daily price series can approximate. The abstract describes a performance study, not a price-based rule.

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
      `python -m pipeline review diverse-teams-hedge-fund-lu-2023 --match yes` (or `--match no --note "..."`)
