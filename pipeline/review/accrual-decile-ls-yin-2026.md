# Accrual Anomaly Decile Hedge Portfolio in China's A-Shares (`accrual-decile-ls-yin-2026`)

- Outcome: **not_replicable** on 2026-12-16 (AI-generated, unverified)
- Paper: Replication of the Accrual Factor Effect, Decomposition Tests, and Heterogeneity Analysis in China’s A-Share Market (Shihan Yin, 2026). https://doi.org/10.70267/fer.v3n8.160169
- Found by: openalex (`doi:10.70267/fer.v3n8.160169`); text used: open-access PDF (https://journals.zeuspress.org/index.php/FER/article/download/2106/1876), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The core signal is accruals (net income minus operating cash flow, scaled by total assets), which needs accounting data from financial statements, and the paper trades Chinese A-shares. No free daily price series can provide this signal.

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
      `python -m pipeline review accrual-decile-ls-yin-2026 --match yes` (or `--match no --note "..."`)
