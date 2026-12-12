# Hybrid Quantum Temporal CNN Cross-Sectional Stock Ranking (Daily Long-Short) (`qtcnn-xs-ranking-chen-2026`)

- Outcome: **not_replicable** on 2026-12-12 (AI-generated, unverified)
- Paper: Trained, Frozen, or Absent: Identifying What a Quantum Layer Contributes to Cross-Sectional Equity Ranking (Chi-Sheng Chen, Xinyu Zhang, En-Jui Kuo, Rong Fu, Qiuzhe Xie, Fan Zhang, 2026). https://arxiv.org/abs/2611.10801
- Found by: arxiv (`arxiv:2611.10801`); text used: arXiv HTML (https://arxiv.org/html/2611.10801)
- Model: claude-opus-5-5
- Decision: not_replicable. The paper does describe a tradable daily long-short book built from model scores. That score comes from a hybrid quantum-classical neural network trained by PyTorch-style gradient descent on 60,000 sequences per fold, using volume and dollar-volume features. The engine can only run numpy/pandas code on prices, so it can neither train this model nor supply the volume inputs.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: -0.088, annual return: None, annual vol: None
- Where: Table 4: QTCNN with trained circuit, pooled 500-day walk-forward track (2019-06-18 to 2021-08-05), five-seed ensemble, gross of costs, TSE panel.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review qtcnn-xs-ranking-chen-2026 --match yes` (or `--match no --note "..."`)
