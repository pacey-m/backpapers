# Prior-Assisted LLM Cascade for News-Driven Crypto/Equity Ticks (`llm-cascade-news-gating-guan-2026`)

- Outcome: **not_replicable** on 2026-12-17 (AI-generated, unverified)
- Paper: Prior-Assisted Handoff, Cognitive Anchoring, and Dynamic Governance in Hybrid Probabilistic–Generative Cascades (Jieren Guan, 2026). https://doi.org/10.2139/ssrn.7743358
- Found by: ssrn (`doi:10.2139/ssrn.7743358`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The only trading element is a sandbox in which LLM backbones read live news on 30-minute Alpaca ticks, and a proprietary prior engine and quantile/cooldown/token-bucket gatekeeper decide what to escalate. No free daily price series can reproduce that signal, and the abstract gives no price-only rule.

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
      `python -m pipeline review llm-cascade-news-gating-guan-2026 --match yes` (or `--match no --note "..."`)
