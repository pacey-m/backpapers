# Corporate Bond Relative Value with Tree-Based Similar Bonds (`bond-ml-relative-value-imagawa-2026`)

- Outcome: **not_replicable** on 2026-12-15 (AI-generated, unverified)
- Paper: Corporate Bond Valuation with Machine Learning: Model Choice and Investment Performance (Kaname Imagawa, 2026). https://arxiv.org/abs/2612.21541
- Found by: arxiv (`arxiv:2612.21541`); text used: arXiv HTML (https://arxiv.org/html/2612.21541)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The strategy ranks individual USD investment-grade corporate bonds by cheapness, using bond-level option-adjusted spreads, characteristics and credit returns from ICE BofA data. No free daily price series carries this, and ETF proxies cannot reproduce a within-cell bond-level quintile sort.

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
      `python -m pipeline review bond-ml-relative-value-imagawa-2026 --match yes` (or `--match no --note "..."`)
