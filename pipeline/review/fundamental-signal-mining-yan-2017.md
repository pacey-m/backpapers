# Data-Mined Fundamental Signal Long-Short Portfolios (`fundamental-signal-mining-yan-2017`)

- Outcome: **not_replicable** on 2026-12-22 (AI-generated, unverified)
- Paper: Fundamental Analysis and the Cross-Section of Stock Returns: A Data-Mining Approach (Xuemin Sterling Yan, Lingling Zheng, 2017). https://doi.org/10.1093/rfs/hhx001
- Found by: openalex (`doi:10.1093/rfs/hhx001`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper's core signals are more than 18,000 ratios and changes built from financial-statement data, which free daily price series cannot supply even approximately. The return-based anomalies it also tests are only a side application and not its strategy.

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
      `python -m pipeline review fundamental-signal-mining-yan-2017 --match yes` (or `--match no --note "..."`)
