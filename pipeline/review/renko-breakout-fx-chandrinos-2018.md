# Channel Breakout on Modified Renko Bars for Currency Pairs (`renko-breakout-fx-chandrinos-2018`)

- Outcome: **not_replicable** on 2027-01-02 (AI-generated, unverified)
- Paper: Construction of currency portfolios by means of an optimized investment strategy (Spyros K. Chandrinos, Nikos D. Lagaros, 2018). https://doi.org/10.1016/j.orp.2018.01.001
- Found by: openalex (`doi:10.1016/j.orp.2018.01.001`); text used: full text (https://www.econstor.eu/bitstream/10419/246337/1/1047015501.pdf), read in memory, references and proofs removed (4,114 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The paper states and tests a channel-breakout strategy on Modified Renko Bars built from hourly currency highs, lows and closes, with bricks of only a few pips. Our currency data is one reference rate per day, so the signal cannot be computed, and a daily-close breakout would be a different strategy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 1.14, annual return: 0.2396, annual vol: 0.2042
- Where: Table 11, column KCP2 (Kelly-weighted portfolio of five pairs), 2010-2016: Sharpe ratio, geometric return and standard deviation of annual returns; risk-free rate 2.5%, no transaction costs.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review renko-breakout-fx-chandrinos-2018 --match yes` (or `--match no --note "..."`)
