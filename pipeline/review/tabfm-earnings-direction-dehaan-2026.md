# Tabular Foundation Model Earnings-Change Prediction (`tabfm-earnings-direction-dehaan-2026`)

- Outcome: **not_replicable** on 2026-12-18 (AI-generated, unverified)
- Paper: Tabular Foundation Models in Financial Predictions (Ed deHaan, Allen H. Huang, 2026). https://arxiv.org/abs/2611.13550
- Found by: arxiv (`arxiv:2611.13550`); text used: arXiv PDF (https://arxiv.org/pdf/2611.13550), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper evaluates a tabular foundation model (TabFM) that predicts firms' next-year earnings changes from 130 financial-statement items, scored by AUC. It describes no trading strategy and needs accounting data and a GPU-run pretrained model, neither of which free daily price series can supply.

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
      `python -m pipeline review tabfm-earnings-direction-dehaan-2026 --match yes` (or `--match no --note "..."`)
