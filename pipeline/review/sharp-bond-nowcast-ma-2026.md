# SHARP Multi-Agent LLM Corporate Bond Yield Nowcasting (`sharp-bond-nowcast-ma-2026`)

- Outcome: **not_replicable** on 2026-12-24 (AI-generated, unverified)
- Paper: SHARP: Structured Hierarchical Agentic Reasoning for Corporate Bond Pricing (Ni Ma, Chen-Tse Tsai, Yeu-Chern Harn, Chirag Gupta, Prabhanjan Kambadur, Ioana Baldini, David Rosenberg, Camilo Ortiz, 2026). https://arxiv.org/abs/2612.37911
- Found by: arxiv (`arxiv:2612.37911`); text used: arXiv HTML (https://arxiv.org/html/2612.37911)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper is a bond-pricing nowcasting method that uses LLM agents on TRACE trade-level corporate bond data. It proposes no trading strategy, and its inputs (TRACE trades, bond-level characteristics) are not available as free daily price series.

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
      `python -m pipeline review sharp-bond-nowcast-ma-2026 --match yes` (or `--match no --note "..."`)
