# Det-MASO: Diversity-Regularized Multi-Agent Neural Factor Generation (`det-maso-factor-gen-wu-2026`)

- Outcome: **not_replicable** on 2026-12-07 (AI-generated, unverified)
- Paper: Det-MASO: Diversity-Regularized Multi-Agent Sequential Optimization for Factor Generation (Tiantian Wu, Peng Yang, 2026). https://arxiv.org/abs/2610.34936
- Found by: arxiv (`arxiv:2610.34936`); text used: arXiv PDF (https://arxiv.org/pdf/2610.34936), read in memory
- Model: claude-opus-5-5
- Decision: not_replicable. The paper's signal is the output of several jointly trained neural networks. They are fitted on about 11 years of data (2012-2022), use 34 stock features including volume, turnover and intraday OHLC structure, and are trained with Adam, early stopping and a learned attention scheduler. The engine supplies only about 500-700 sessions of adjusted closes, no volume and no externally trained models, so the core signal cannot be computed, even approximately.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: 1.58, annual return: 0.268, annual vol: None
- Where: Table 5, S&P 500 columns, row 'Det-MASO': top-decile long portfolio, tau=20, out-of-sample test period March 2024 to March 2026 (IC 0.072, MDD 8.2%).

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review det-maso-factor-gen-wu-2026 --match yes` (or `--match no --note "..."`)
