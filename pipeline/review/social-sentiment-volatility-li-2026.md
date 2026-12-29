# Weibo Earnings Optimism and Short-Horizon Chinese Stock Returns (`social-sentiment-volatility-li-2026`)

- Outcome: **not_replicable** on 2026-12-29 (AI-generated, unverified)
- Paper: Models of Securities Market and Behavioral Investment (Yanjin Li, 2026). https://doi.org/10.54097/etffe242
- Found by: openalex (`doi:10.54097/etffe242`); text used: full text (https://emcg.hbemdata.net/index.php/ojs/article/download/25/27), read in memory, references and proofs removed (1,130 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The signal is the monthly change in an earnings-optimism index built by classifying Sina Weibo posts, and the stock-level test also needs company earnings data. Neither can be derived from daily prices.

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
      `python -m pipeline review social-sentiment-volatility-li-2026 --match yes` (or `--match no --note "..."`)
