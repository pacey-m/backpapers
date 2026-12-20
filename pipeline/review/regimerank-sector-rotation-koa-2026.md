# RegimeRank: Regime-Aware Interpretable Sector Ranking (`regimerank-sector-rotation-koa-2026`)

- Outcome: **not_replicable** on 2026-12-20 (AI-generated, unverified)
- Paper: Regime-Aware Interpretable Ranking for Sector Rotation (Kelvin J. L. Koa, Ziling Liu, Xinyang Li, Shuowei Feng, Ruoyu Liang, Mathieu Giroux, Eugene Y. Wen, Xuan Yao, Ke-Wei Huang, Hugo Lamarre, 2026). https://arxiv.org/abs/2610.26456
- Found by: arxiv (`arxiv:2610.26456`); text used: arXiv HTML (https://arxiv.org/html/2610.26456)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The core signal is a deep-learning ranking model trained on 49 Bloomberg sector features (point-in-time fundamentals, volume-based indicators such as OBV) and 156 macro series, with combinatorial cross-validation. Free daily closing prices cannot supply this. The only price-only rule in the paper is a 12-month sector momentum benchmark, which the paper finds below chance and which is not its strategy.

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
      `python -m pipeline review regimerank-sector-rotation-koa-2026 --match yes` (or `--match no --note "..."`)
