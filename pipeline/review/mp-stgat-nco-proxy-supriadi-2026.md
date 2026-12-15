# VIX-Gated Downside-Risk Allocator (Multi-Period ST-GAT-NCO Proxy) (`mp-stgat-nco-proxy-supriadi-2026`)

- Outcome: **published** on 2026-12-15 (AI-generated, unverified)
- Paper: Multi-Period Portfolio Optimization via Spatio-Temporal Graph Attention Networks for Tactical Wealth Accumulation (Supriadi, 2026). https://arxiv.org/abs/2612.19974
- Found by: arxiv (`arxiv:2612.19974`); text used: arXiv HTML (https://arxiv.org/html/2612.19974)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The neural encoder cannot be trained within the engine, but the allocator's core is a state-controlled downside-risk and momentum optimiser over liquid ETFs with a VIX stress gate. That can be tested with a deterministic proxy using only daily closes and ^VIX.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Build month-end price panels by taking the last session close of each calendar month. Skip decisions until 24 monthly returns plus 12 month-end VIX values exist (history from 2015 covers this before 2018). Drift the previous weights by the realised return since the last decision, then renormalise. Use sample std (ddof=1) for the VIX z-score; if std is 0, set z=0. Use the capped-simplex projection with box bounds [0,0.25], SHV lower bound 0.15 in crisis. Feasibility holds, since 12 x 0.25 = 3 >= 1. Do not give ^VIX any weight.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review mp-stgat-nco-proxy-supriadi-2026 --match yes` (or `--match no --note "..."`)
