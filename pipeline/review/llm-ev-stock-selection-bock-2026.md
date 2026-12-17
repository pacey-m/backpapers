# LLM Stock Predictions with an Expected-Value Trade Selection Layer (`llm-ev-stock-selection-bock-2026`)

- Outcome: **not_replicable** on 2026-12-17 (AI-generated, unverified)
- Paper: This machine picks stocks (Joel R Bock, 2026). https://doi.org/10.2139/ssrn.7682274
- Found by: ssrn (`doi:10.2139/ssrn.7682274`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The core signal comes from large language models reading news text and fundamentals for S&P 500 companies, and no free daily price series can supply that. Only the abstract was available, and it gives no price-only rule that could stand in for the paper's approach.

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
      `python -m pipeline review llm-ev-stock-selection-bock-2026 --match yes` (or `--match no --note "..."`)
