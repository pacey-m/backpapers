# Fashion Trending-Event Signals as Black-Litterman Views (`fashion-trend-bl-views-dong-2026`)

- Outcome: **not_replicable** on 2026-12-29 (AI-generated, unverified)
- Paper: The Impact of Fashion-Related Trending Events on Investment Strategies: An Empirical Analysis Based on Event Study Methodology and the Black-Litterman Model (Yijun Dong, 2026). https://seriesofconference.com/index.php/SCJ/article/view/584
- Found by: openalex (`title:the impact of fashion related trending events on investment strategies an empirical analysis based on event study methodology and the black litterman model`); text used: full text (https://seriesofconference.com/index.php/SCJ/article/download/584/584), read in memory, references and proofs removed (1,682 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The signal is built from Google Trends search interest, news article counts and social-media sentiment around hand-picked fashion brand events, none of which daily prices can supply. The paper also states that it lacks the inputs for a historical backtest.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review fashion-trend-bl-views-dong-2026 --match yes` (or `--match no --note "..."`)
