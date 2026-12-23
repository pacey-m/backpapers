# Stock Microblog Sentiment and Volume Trading Signals (`microblog-sentiment-intraday-li-2018`)

- Outcome: **not_replicable** on 2026-12-23 (AI-generated, unverified)
- Paper: More than just Noise? Examining the Information Content of Stock Microblogs on Financial Markets (Ting Li, Jan van Dalen, Pieter Jan van Rees, 2018). https://doi.org/10.1057/s41265-016-0034-2
- Found by: openalex (`doi:10.1057/s41265-016-0034-2`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper's signals (tweet sentiment, message volume, disagreement and the influence of individual posters for S&P 100 stocks) need a timestamped Twitter message corpus, which no free daily price series can approximate. The abstract does not specify a price-only rule.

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
      `python -m pipeline review microblog-sentiment-intraday-li-2018 --match yes` (or `--match no --note "..."`)
