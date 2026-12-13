# Characteristic-Explained Social-Media Sentiment Across Chinese Investor Platforms (`char-sentiment-guba-xueqiu-hu-2026`)

- Outcome: **not_replicable** on 2026-12-13 (AI-generated, unverified)
- Paper: Structural Attention and Sentiment (Minyi Hu, Yan Liu, Zheyuan Yang, Wu Zhu, 2026). https://arxiv.org/abs/2612.09376
- Found by: arxiv (`arxiv:2612.09376`); text used: arXiv HTML (https://arxiv.org/html/2612.09376), cut to the first 200,000 of 207,711 characters
- Model: claude-opus-5-5
- Decision: not_replicable. The paper's tradable signals (characteristic-explained and residual sentiment from Chinese investor social media, sorted into long-short quintiles of A-shares) need post-level sentiment data from Guba and Xueqiu, 415 accounting and market characteristics, and Chinese A-share returns. None of these is available from free daily price series.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: Table A.7, column 6: the Xueqiu-minus-Guba characteristic-explained sentiment portfolio has a six-factor alpha of 0.921% per 30 trading days (t=4.27). No Sharpe ratio is reported.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review char-sentiment-guba-xueqiu-hu-2026 --match yes` (or `--match no --note "..."`)
