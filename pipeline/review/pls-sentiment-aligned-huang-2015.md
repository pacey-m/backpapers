# Aligned Investor Sentiment Index for Market Timing (`pls-sentiment-aligned-huang-2015`)

- Outcome: **not_replicable** on 2026-12-22 (AI-generated, unverified)
- Paper: Investor Sentiment Aligned: A Powerful Predictor of Stock Returns (Dashan Huang, Fuwei Jiang, Jun Tu, Guofu Zhou, 2015). https://doi.org/10.1093/rfs/hhu080
- Found by: openalex (`doi:10.1093/rfs/hhu080`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper's core signal is a PLS-aligned index built from six sentiment proxies (closed-end fund discount, share turnover, IPO count, IPO first-day returns, equity share in new issues, dividend premium). None of these can be built from free daily price series. Only the abstract was available.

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
      `python -m pipeline review pls-sentiment-aligned-huang-2015 --match yes` (or `--match no --note "..."`)
