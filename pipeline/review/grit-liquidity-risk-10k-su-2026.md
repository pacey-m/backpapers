# GRIT Grounded Liquidity-Risk Factor from 10-K Disclosures (`grit-liquidity-risk-10k-su-2026`)

- Outcome: **not_replicable** on 2026-12-18 (AI-generated, unverified)
- Paper: From Text to Factor: Grounded Agentic RAG with Hallucination Controls for Corporate Disclosures and Cross-Sectional Returns (Peifeng Su, Mingge Li, 2026). https://doi.org/10.54254/2754-1169/2026.ld39647
- Found by: openalex (`doi:10.54254/2754-1169/2026.ld39647`); text used: abstract only (open-access PDF unreadable or too short)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The core signal is a liquidity-risk score that an agentic LLM pipeline extracts from the text of SEC 10-K filings. No free daily price series can approximate that, so the strategy cannot be tested with the engine.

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
      `python -m pipeline review grit-liquidity-risk-10k-su-2026 --match yes` (or `--match no --note "..."`)
