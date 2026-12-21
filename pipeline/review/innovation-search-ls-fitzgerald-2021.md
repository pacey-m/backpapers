# Exploitation-minus-Exploration Innovation Search Long-Short (`innovation-search-ls-fitzgerald-2021`)

- Outcome: **not_replicable** on 2026-12-21 (AI-generated, unverified)
- Paper: Innovation Search Strategy and Predictable Returns (Tristan Fitzgerald, Benjamin Balsmeier, Lee Fleming, Gustavo Manso, 2021). https://doi.org/10.1287/mnsc.2019.3480
- Found by: openalex (`doi:10.1287/mnsc.2019.3480`); text used: abstract only (open-access PDF: HTTP 403 for https://escholarship.org/content/qt9km3g94d/qt9km3g94d.pdf)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper's signal classifies firms as exploitation- or exploration-focused using patent data (citations to the firm's own existing knowledge). No free daily price series can provide this, even approximately.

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
      `python -m pipeline review innovation-search-ls-fitzgerald-2021 --match yes` (or `--match no --note "..."`)
