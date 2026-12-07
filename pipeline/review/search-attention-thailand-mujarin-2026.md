# Abnormal Google Search Attention and Later Underperformance in Thai Stocks (`search-attention-thailand-mujarin-2026`)

- Outcome: **not_replicable** on 2026-12-07 (AI-generated, unverified)
- Paper: Does Investor Attention Predict Trading or Returns? Evidence from Thailand (Suphanan Mujarin, Yosuke Kakinuma, 2026). https://doi.org/10.2139/ssrn.7685010
- Found by: ssrn (`doi:10.2139/ssrn.7685010`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: not_replicable. The signal is abnormal Google search volume for each stock, which no free daily price series provides, even approximately. The engine also has no volume data with which to build a substitute attention proxy.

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
      `python -m pipeline review search-attention-thailand-mujarin-2026 --match yes` (or `--match no --note "..."`)
