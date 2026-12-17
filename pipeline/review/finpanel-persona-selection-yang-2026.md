# FinPanel: Task-Conditioned Persona Panel of LLM Traders (`finpanel-persona-selection-yang-2026`)

- Outcome: **not_replicable** on 2026-12-17 (AI-generated, unverified)
- Paper: Who Should Be on the Panel? Task-Conditioned Persona Selection for LLM Trading Agents (Boming Yang, Yuquan Wang, Jiaxian Guo, Yusuke Iwasawa, Yutaka Matsuo, 2026). https://arxiv.org/abs/2611.18150
- Found by: arxiv (`arxiv:2611.18150`); text used: arXiv HTML (https://arxiv.org/html/2611.18150)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper's strategy is an LLM multi-agent system. Its trading signal comes from a language model reading daily news, filings and indicators, and from LLM-generated trader personas and track records. No free daily price series can reproduce that.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: 0.6, annual return: 0.161, annual vol: None
- Where: Table 1, FinPanel row, 2025-FY, mean over the eight stocks (N=6, two-year record). The return is cumulative over the 2025 test year, not annualised.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review finpanel-persona-selection-yang-2026 --match yes` (or `--match no --note "..."`)
