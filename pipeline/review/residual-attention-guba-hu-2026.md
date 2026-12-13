# Unexplained Guba Posting Activity Reversal in Chinese A-Shares (`residual-attention-guba-hu-2026`)

- Outcome: **not_replicable** on 2026-12-13 (AI-generated, unverified)
- Paper: Structural Attention and Sentiment (Minyi Hu, Yan Liu, Zheyuan Yang, Wu Zhu, 2026). https://arxiv.org/abs/2612.09376
- Found by: arxiv (`arxiv:2612.09376#residual-social-media-attention-guba`); text used: arXiv HTML (https://arxiv.org/html/2612.09376), cut to the first 200,000 of 207,711 characters
- One of several strategies in this paper: Residual social-media attention (Guba): Short Chinese A-shares with high Guba posting activity that is unexplained by firm characteristics and firm fixed effects, and buy those with low unexplained activity, rebalanced daily. This also needs Guba post counts and the 415 characteristics, so it is not replicable either.
- Model: claude-opus-5-5
- Decision: not_replicable. The signal is the part of daily Guba post counts that firm characteristics and firm fixed effects do not explain. It needs proprietary Guba post data and 415 point-in-time firm characteristics for Chinese A-shares, and no free daily price series provides or approximates either. It differs from the main entry, which uses characteristic-explained sentiment across two platforms, because it uses abnormal posting intensity on one platform.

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
      `python -m pipeline review residual-attention-guba-hu-2026 --match yes` (or `--match no --note "..."`)
