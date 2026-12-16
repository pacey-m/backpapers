# News Sentiment Long-Short in Commodity Futures (`news-sentiment-commodity-ls-chi-2026`)

- Outcome: **not_replicable** on 2026-12-16 (AI-generated, unverified)
- Paper: News Sentiment and Commodity Futures Investing (Yeguang Chi, Lina El-Jahel, Thanh Vu, 2026). https://doi.org/10.2139/ssrn.7827262
- Found by: ssrn (`doi:10.2139/ssrn.7827262`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The sorting signal is a commodity-specific media news sentiment score, which needs a text or news-analytics feed. No free daily price series can approximate it, so the strategy is listed for reference only. Only the abstract was available.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: 0.083, annual vol: None
- Where: Abstract only: about 8.3% average annualized return after transaction costs for the weekly rebalanced long-short portfolio sorted by news sentiment.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review news-sentiment-commodity-ls-chi-2026 --match yes` (or `--match no --note "..."`)
