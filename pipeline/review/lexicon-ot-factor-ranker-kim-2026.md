# LEXICON: Language-Grounded Anchor Factor Model for Stock Ranking (`lexicon-ot-factor-ranker-kim-2026`)

- Outcome: **not_replicable** on 2026-12-16 (AI-generated, unverified)
- Paper: LEXICON: Making Factors Talk with Language-Grounded Anchors in Stock Return Prediction (Namhyoung Kim, Jiwon Park, Yosep Na, Jae Wook Song, 2026). https://arxiv.org/abs/2612.23417
- Found by: arxiv (`arxiv:2612.23417`); text used: arXiv HTML (https://arxiv.org/html/2612.23417)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The signal comes from a deep neural model (DLinear + Transformer + optimal transport + mixture of experts) trained on 2009-2019 Alpha158 features, including volume features, using five seeds. The engine allows only about 700 sessions of price history, no volume, and no externally trained models, so the score cannot be reproduced even approximately.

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
      `python -m pipeline review lexicon-ot-factor-ranker-kim-2026 --match yes` (or `--match no --note "..."`)
