# Fashion Trending-Event Signals as Black-Litterman Views (`fashion-trend-bl-views-dong-2026`)

- Outcome: **not_replicable** on 2026-12-17 (AI-generated, unverified)
- Paper: The Impact of Fashion-Related Trending Events on Investment Strategies: An Empirical Analysis Based on Event Study Methodology and the Black-Litterman Model (Yijun Dong, 2026). https://seriesofconference.com/index.php/SCJ/article/view/584
- Found by: openalex (`title:the impact of fashion related trending events on investment strategies an empirical analysis based on event study methodology and the black litterman model`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The core signal (FHI-I event intensity and FHI-S sentiment direction for fashion trending events) comes from social-media and text data, which free daily prices cannot supply. Only the abstract is available, and it gives no price-based rule to approximate.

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
      `python -m pipeline review fashion-trend-bl-views-dong-2026 --match yes` (or `--match no --note "..."`)
