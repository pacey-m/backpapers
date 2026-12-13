# ESG Quintile Long-Short Portfolio on CSI 300 Constituents (`esg-quintile-ls-csi300-liao-2026`)

- Outcome: **not_replicable** on 2026-12-13 (AI-generated, unverified)
- Paper: Does ESG Add Incremental Information to Multi-Factor Portfolios in China's A-Share Market? Evidence from CSI 300 Constituents (Zihan Liao, 2026). https://doi.org/10.54254/2754-1169/2026.ab39118
- Found by: openalex (`doi:10.54254/2754-1169/2026.ab39118`); text used: open-access PDF (https://aemps.ewapub.com/article/view/39118.pdf), read in memory
- Model: claude-opus-5-5
- Decision: not_replicable. The strategy is a long-short sort on Huazheng ESG ratings of CSI 300 stocks. No free daily price series can supply those ratings, even approximately. The paper's performance tables are also illustrative placeholders, not computed results.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: Table 2 gives a Sharpe of 0.41 for the ESG Q5-Q1 portfolio, but the paper labels all its figures as illustrative expected values rather than actual results, so they are not recorded.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review esg-quintile-ls-csi300-liao-2026 --match yes` (or `--match no --note "..."`)
