# Reward-to-Risk Timing Across Cryptocurrencies (`crypto-rrtiming-tavares-2020`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: It’s all in the timing again: simple active portfolio strategies that outperform naïve diversification in the cryptocurrency market (Ricardo de Souza Tavares, João F. Caldeira, Gerson de Souza Raimundo Júnior, 2020). https://doi.org/10.1080/13504851.2020.1859446
- Found by: openalex (`doi:10.1080/13504851.2020.1859446`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper applies volatility-timing and reward-to-risk-timing weights to cryptocurrencies, and both need only daily prices. Only the abstract is available, so the estimation window, rebalancing frequency and coin list are our assumptions.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the 24/7 crypto calendar, so 30 returns means 30 calendar days. Do not forward-fill missing prices to make a coin eligible; a coin with any missing close in the 31-day window is excluded for that month. Compute returns only from the window itself. The first decision can be 2017-12-31, since most coins have data from 2017-11-09. Always return a weight for every instrument (0 where not held), so earlier positions are closed.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review crypto-rrtiming-tavares-2020 --match yes` (or `--match no --note "..."`)
